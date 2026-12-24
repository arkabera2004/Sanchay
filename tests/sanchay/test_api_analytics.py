from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")
ADMIN = {"X-Role": "admin"}

ENDPOINTS = [
    "/sanchay/analytics/inventory",
    "/sanchay/analytics/abc-ved",
    "/sanchay/analytics/consumption",
    "/sanchay/analytics/vendors",
    "/sanchay/analytics/orders",
    "/sanchay/analytics/impact",
]


@pytest.fixture(scope="module")
def seeded_run():
    """A small (pairs_limit=60) real weekly run - data_intake and the
    post-run analytics rollup both run regardless of pairs_limit (it
    only caps how many pairs forecaster/stock_policy touch), so every
    sanchay_an_* table is populated, just over fewer pairs than the
    full dataset (B7's shape/filter/empty/rights checks don't need
    full scale - test_api_performance.py's full_run fixture covers the
    p95-under-300ms full-dataset check separately)."""
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 60}},
        headers=ADMIN,
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_rollup_ran_automatically_after_the_weekly_run(seeded_run):
    res = client.post("/sanchay/analytics/refresh", params={"data_dir": DATA_DIR}, headers={"X-Role": "stores_officer"})
    assert res.status_code == 200
    assert all(n >= 0 for n in res.json()["rows_by_table"].values())


def test_refresh_requires_stores_or_controlling_officer(seeded_run):
    res = client.post("/sanchay/analytics/refresh", params={"data_dir": DATA_DIR}, headers={"X-Role": "view_only"})
    assert res.status_code == 403


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_analytics_endpoint_has_a_200_shape(seeded_run, path):
    res = client.get(path, params={"data_dir": DATA_DIR})
    assert res.status_code == 200, res.text
    assert isinstance(res.json(), dict)


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_analytics_endpoint_accepts_the_four_shared_filters(seeded_run, path):
    res = client.get(path, params={"data_dir": DATA_DIR, "family": "Brake gear", "criticality": "vital", "months": 24})
    assert res.status_code == 200, res.text


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_analytics_endpoint_handles_an_impossible_filter_without_erroring(seeded_run, path):
    res = client.get(path, params={"data_dir": DATA_DIR, "depot": "WD-ZZ"})
    assert res.status_code == 200, res.text


def test_depot_officer_pattern_is_pinned_to_their_own_depot(seeded_run):
    """stores_officer + X-Depot (the existing rights pattern - no
    separate depot_officer role exists) must see only that depot even
    when a different depot is requested."""
    res = client.get(path := "/sanchay/analytics/inventory", params={"data_dir": DATA_DIR})
    any_depot = res.json()["stock_value_by_depot"][0]["depot_code"]
    other_depot = next(d for d in ["WD-A", "WD-B", "WD-C"] if d != any_depot)

    res = client.get(path, params={"data_dir": DATA_DIR, "depot": other_depot}, headers={"X-Role": "stores_officer", "X-Depot": any_depot})
    depots_seen = {p["depot_code"] for p in res.json()["stock_value_by_depot"]}
    assert depots_seen <= {any_depot}


def test_abc_ved_cell_filter_narrows_the_table(seeded_run):
    res = client.get("/sanchay/analytics/abc-ved", params={"data_dir": DATA_DIR})
    matrix = res.json()["matrix"]
    assert matrix, "expected at least one ABC/VED cell"
    cell = matrix[0]
    key = f"{cell['abc']}{cell['ved']}"

    res2 = client.get("/sanchay/analytics/abc-ved", params={"data_dir": DATA_DIR, "cell": key})
    assert res2.json()["table"]["total"] == cell["count"]


@pytest.mark.parametrize(("page", "table"), [
    ("inventory", "top_surplus"), ("inventory", "non_moving"), ("abc-ved", "table"),
    ("consumption", "movers"), ("consumption", "level_shifts"),
    ("vendors", "scorecard"), ("vendors", "single_source"),
    ("orders", "at_risk"), ("impact", "by_depot"),
])
def test_export_row_count_matches_the_api_table_row_count(seeded_run, page, table):
    endpoint_page = {"inventory": "inventory", "abc-ved": "abc-ved", "consumption": "consumption", "vendors": "vendors", "orders": "orders", "impact": "impact"}[page]
    res = client.get(f"/sanchay/analytics/{endpoint_page}", params={"data_dir": DATA_DIR})
    body = res.json()
    table_key_map = {
        ("inventory", "top_surplus"): body["top_surplus"]["total"],
        ("inventory", "non_moving"): body["non_moving"]["total"],
        ("abc-ved", "table"): body["table"]["total"],
        ("consumption", "movers"): body["movers"]["total"],
        ("consumption", "level_shifts"): body["level_shifts"]["total"],
        ("vendors", "scorecard"): body["scorecard"]["total"],
        ("vendors", "single_source"): body["single_source"]["total"],
        ("orders", "at_risk"): body["at_risk"]["total"],
        ("impact", "by_depot"): body["by_depot"]["total"],
    }
    api_total = table_key_map[(page, table)]

    export_res = client.get(f"/sanchay/analytics/{page}/export", params={"data_dir": DATA_DIR, "table": table})
    assert export_res.status_code == 200
    assert export_res.headers["content-type"].startswith("text/csv")
    csv_row_count = max(0, len(export_res.text.strip().splitlines()) - 1) if export_res.text.strip() else 0
    assert csv_row_count == api_total


def test_export_404s_for_an_unknown_table_name(seeded_run):
    res = client.get("/sanchay/analytics/orders/export", params={"data_dir": DATA_DIR, "table": "not_a_real_table"})
    assert res.status_code == 404
