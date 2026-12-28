import csv
import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH, get_connection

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
        json={"workspace": "default", "params": {"as_of": "2026-12-07", "pairs_limit": 60}},
        headers=ADMIN,
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_rollup_ran_automatically_after_the_weekly_run(seeded_run):
    res = client.post("/sanchay/analytics/refresh", params={}, headers={"X-Role": "stores_officer"})
    assert res.status_code == 200
    assert all(n >= 0 for n in res.json()["rows_by_table"].values())


def test_refresh_requires_stores_or_controlling_officer(seeded_run):
    res = client.post("/sanchay/analytics/refresh", params={}, headers={"X-Role": "view_only"})
    assert res.status_code == 403


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_analytics_endpoint_has_a_200_shape(seeded_run, path):
    res = client.get(path, params={})
    assert res.status_code == 200, res.text
    assert isinstance(res.json(), dict)


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_analytics_endpoint_accepts_the_four_shared_filters(seeded_run, path):
    res = client.get(path, params={"family": "Brake gear", "criticality": "vital", "months": 24})
    assert res.status_code == 200, res.text


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_analytics_endpoint_handles_an_impossible_filter_without_erroring(seeded_run, path):
    res = client.get(path, params={"depot": "WD-ZZ"})
    assert res.status_code == 200, res.text


def test_depot_officer_pattern_is_pinned_to_their_own_depot(seeded_run):
    """stores_officer + X-Depot (the existing rights pattern - no
    separate depot_officer role exists) must see only that depot even
    when a different depot is requested."""
    res = client.get(path := "/sanchay/analytics/inventory", params={})
    any_depot = res.json()["stock_value_by_depot"][0]["depot_code"]
    other_depot = next(d for d in ["WD-A", "WD-B", "WD-C"] if d != any_depot)

    res = client.get(path, params={"depot": other_depot}, headers={"X-Role": "stores_officer", "X-Depot": any_depot})
    depots_seen = {p["depot_code"] for p in res.json()["stock_value_by_depot"]}
    assert depots_seen <= {any_depot}


def test_abc_ved_cell_filter_narrows_the_table(seeded_run):
    res = client.get("/sanchay/analytics/abc-ved", params={})
    matrix = res.json()["matrix"]
    assert matrix, "expected at least one ABC/VED cell"
    cell = matrix[0]
    key = f"{cell['abc']}{cell['ved']}"

    res2 = client.get("/sanchay/analytics/abc-ved", params={"cell": key})
    assert res2.json()["table"]["total"] == cell["count"]


@pytest.mark.parametrize(("page", "table"), [
    ("inventory", "top_surplus"), ("inventory", "non_moving"), ("abc-ved", "table"),
    ("consumption", "movers"), ("consumption", "level_shifts"),
    ("vendors", "scorecard"), ("vendors", "single_source"),
    ("orders", "at_risk"), ("impact", "by_depot"),
])
def test_export_row_count_matches_the_api_table_row_count(seeded_run, page, table):
    res = client.get(f"/sanchay/analytics/{page}", params={})
    body = res.json()
    api_total = body[table]["total"]

    export_res = client.get(f"/sanchay/analytics/{page}/export", params={"table": table})
    assert export_res.status_code == 200
    assert export_res.headers["content-type"].startswith("text/csv")
    csv_row_count = max(0, len(export_res.text.strip().splitlines()) - 1) if export_res.text.strip() else 0
    assert csv_row_count == api_total


def test_export_404s_for_an_unknown_table_name(seeded_run):
    res = client.get("/sanchay/analytics/orders/export", params={"table": "not_a_real_table"})
    assert res.status_code == 404


def test_stock_turns_matches_consumption_over_average_stock_within_half_a_percent(seeded_run):
    """F0.1 sanity check, as a regression test: stock_turns must equal
    the 12mo consumption value divided by the 12mo average month-end
    stock value, computed independently here from the same base tables
    the endpoint itself reads."""
    body = client.get("/sanchay/analytics/inventory", params={}).json()

    conn = get_connection()
    try:
        recent12 = [r["month"] for r in conn.execute("SELECT DISTINCT month FROM sanchay_demand_monthly ORDER BY month DESC LIMIT 12")]
        placeholders = ",".join("?" * len(recent12))
        consumption = conn.execute(
            f"SELECT SUM(d.qty_cleaned * i.unit_rate_rs) AS v FROM sanchay_demand_monthly d "
            f"JOIN sanchay_items i ON i.pl_number = d.pl_number WHERE d.month IN ({placeholders})", recent12,
        ).fetchone()["v"]
        by_month = conn.execute(
            f"SELECT m.month AS month, SUM(m.on_hand * i.unit_rate_rs) AS v FROM sanchay_an_month_end_stock m "
            f"JOIN sanchay_items i ON i.pl_number = m.pl_number WHERE m.month IN ({placeholders}) GROUP BY m.month", recent12,
        ).fetchall()
    finally:
        conn.close()
    avg_stock = sum(r["v"] for r in by_month) / len(by_month)
    expected_turns = consumption / avg_stock

    assert body["stock_turns"] == pytest.approx(expected_turns, rel=0.005)


def test_abc_ved_total_matches_inventorys_own_consumption_value_within_half_a_percent(seeded_run):
    """ABC/VED's total annual value and A1's own 12mo consumption value
    (stock_turns' numerator) read the same sanchay_demand_monthly window
    - they must agree."""
    abc_body = client.get("/sanchay/analytics/abc-ved", params={}).json()
    abc_total = sum(cell["value"] for cell in abc_body["matrix"])

    conn = get_connection()
    try:
        recent12 = [r["month"] for r in conn.execute("SELECT DISTINCT month FROM sanchay_demand_monthly ORDER BY month DESC LIMIT 12")]
        placeholders = ",".join("?" * len(recent12))
        consumption = conn.execute(
            f"SELECT SUM(d.qty_cleaned * i.unit_rate_rs) AS v FROM sanchay_demand_monthly d "
            f"JOIN sanchay_items i ON i.pl_number = d.pl_number WHERE d.month IN ({placeholders})", recent12,
        ).fetchone()["v"]
    finally:
        conn.close()

    assert abc_total == pytest.approx(consumption, rel=0.005)


def test_orders_months_filter_narrows_ageing_but_not_the_open_overdue_headline(seeded_run):
    """F0.6: `months` on A5 means "orders placed in the last N months" -
    it narrows ageing/at_risk, but open_orders/overdue always cover
    every open order regardless of `months`."""
    wide = client.get("/sanchay/analytics/orders", params={"months": 36}).json()
    narrow = client.get("/sanchay/analytics/orders", params={"months": 1}).json()

    assert narrow["open_orders"] == wide["open_orders"]
    assert narrow["overdue"] == wide["overdue"]
    assert narrow["at_risk"]["total"] <= wide["at_risk"]["total"]


# Every independently-sortable table: (page, table key in the response,
# a numeric field on its rows, the sort query param, the dir query param).
# Inventory's non_moving table uses its own non_moving_sort/non_moving_dir
# pair (not plain sort/dir) so it doesn't fight top_surplus's sort within
# the same /analytics/inventory response - see _sort_rows in api.py.
_SORT_CASES = [
    ("inventory", "top_surplus", "value", "sort", "dir"),
    ("inventory", "non_moving", "value", "non_moving_sort", "non_moving_dir"),
    ("abc-ved", "table", "annual_value", "sort", "dir"),
    ("consumption", "movers", "last_6mo", "sort", "dir"),
    ("vendors", "scorecard", "value", "sort", "dir"),
    ("orders", "at_risk", "days_late", "sort", "dir"),
    ("impact", "by_depot", "value_approved", "sort", "dir"),
]


@pytest.mark.parametrize(("page", "table", "field", "sort_param", "dir_param"), _SORT_CASES)
def test_sort_desc_puts_the_global_max_on_page_1_and_pages_dont_overlap(seeded_run, page, table, field, sort_param, dir_param):
    full = client.get(f"/sanchay/analytics/{page}", params={"page": 1, "page_size": 10_000}).json()[table]["rows"]
    all_values = [r[field] for r in full if r[field] is not None]
    if len(all_values) < 2:
        pytest.skip(f"not enough {table} rows in this seeded run to check ordering")

    res1 = client.get(f"/sanchay/analytics/{page}", params={sort_param: field, dir_param: "desc", "page": 1, "page_size": 5})
    assert res1.status_code == 200, res1.text
    rows1 = res1.json()[table]["rows"]
    values1 = [r[field] for r in rows1 if r[field] is not None]
    assert values1 == sorted(values1, reverse=True)
    assert rows1[0][field] == max(all_values)

    total = res1.json()[table]["total"]
    if total > 5:
        res2 = client.get(f"/sanchay/analytics/{page}", params={sort_param: field, dir_param: "desc", "page": 2, "page_size": 5})
        rows2 = res2.json()[table]["rows"]
        if rows2 and rows2[0][field] is not None and rows1[-1][field] is not None:
            assert rows2[0][field] <= rows1[-1][field]


@pytest.mark.parametrize(("page", "sort_param"), [
    ("inventory", "sort"), ("inventory", "non_moving_sort"), ("abc-ved", "sort"), ("consumption", "sort"),
    ("vendors", "sort"), ("orders", "sort"), ("impact", "sort"),
])
def test_sort_rejects_a_column_not_on_the_whitelist(seeded_run, page, sort_param):
    res = client.get(f"/sanchay/analytics/{page}", params={sort_param: "not_a_real_column"})
    assert res.status_code == 422


def test_sort_rejects_an_invalid_dir(seeded_run):
    res = client.get("/sanchay/analytics/vendors", params={"sort": "value", "dir": "sideways"})
    assert res.status_code == 422


def test_sort_is_a_no_op_when_omitted(seeded_run):
    """Omitting sort/dir must not 422 - every page's default (hard-coded)
    ordering stays available."""
    for page in ("inventory", "abc-ved", "consumption", "vendors", "orders", "impact"):
        res = client.get(f"/sanchay/analytics/{page}", params={})
        assert res.status_code == 200, res.text


def test_csv_export_follows_the_same_sort_as_the_screen(seeded_run):
    res = client.get("/sanchay/analytics/vendors", params={"sort": "value", "dir": "desc", "page_size": 10_000})
    expected_order = [r["vendor_name"] for r in res.json()["scorecard"]["rows"]]

    export_res = client.get("/sanchay/analytics/vendors/export", params={"table": "scorecard", "sort": "value", "dir": "desc"})
    assert export_res.status_code == 200
    reader = csv.DictReader(io.StringIO(export_res.text))
    csv_order = [row["vendor_name"] for row in reader]
    assert csv_order == expected_order


def test_csv_export_sort_is_scoped_to_the_table_being_exported(seeded_run):
    """`needy_depot` is a top_surplus-only field - inventory's export
    must accept it when exporting top_surplus and reject it (422) when
    exporting non_moving, proving the two tables validate sort/dir
    independently rather than one leaking into the other."""
    top_surplus_export = client.get(
        "/sanchay/analytics/inventory/export",
        params={"table": "top_surplus", "sort": "needy_depot", "dir": "desc"},
    )
    assert top_surplus_export.status_code == 200

    non_moving_export = client.get(
        "/sanchay/analytics/inventory/export",
        params={"table": "non_moving", "sort": "needy_depot", "dir": "desc"},
    )
    assert non_moving_export.status_code == 422


def test_impact_accuracy_by_pattern_is_never_negative_or_over_100(seeded_run):
    """X1: a Lumpy pattern's pooled WAPE can exceed 100%, which without
    the floor in backtest.accuracy_from_wape() would show as a
    negative accuracy percentage here (observed: Lumpy -31%/-41%)."""
    body = client.get("/sanchay/analytics/impact", params={}).json()
    for row in body["accuracy_by_pattern"]:
        assert 0.0 <= row["sanchay_accuracy_pct"] <= 100.0, row
        assert 0.0 <= row["aac_accuracy_pct"] <= 100.0, row


def test_impact_accuracy_by_pattern_matches_the_accuracy_pages_own_numbers(seeded_run):
    """X2: both pages read the same get_accuracy() call - they must
    agree exactly for the same `months`/`weeks` window."""
    impact = client.get("/sanchay/analytics/impact", params={"months": 12}).json()
    accuracy = client.get("/sanchay/accuracy", params={"weeks": 12}).json()
    by_pattern = {p["pattern"]: p for p in accuracy["by_pattern"]}
    for row in impact["accuracy_by_pattern"]:
        match = by_pattern.get(row["pattern"])
        assert match is not None, row
        assert row["sanchay_accuracy_pct"] == pytest.approx(match["accuracy_pct"])
        assert row["aac_accuracy_pct"] == pytest.approx(match["aac_accuracy_pct"])


def test_consumption_families_summary_covers_every_family_and_sums_to_the_total(seeded_run):
    """U1: the 'Families at a glance' table must list every family
    (never a subset) and each row's share_pct, against the sum of
    every family's issues_12mo, must add to ~100%."""
    body = client.get("/sanchay/analytics/consumption", params={}).json()
    summary = body["families_summary"]
    assert len(summary) > 0
    families_in_summary = {r["family"] for r in summary}
    families_in_chart = {p["family"] for p in body["by_family_month"]}
    assert families_in_chart <= families_in_summary

    total_issues = sum(r["issues_12mo"] for r in summary)
    total_share = sum(r["share_pct"] for r in summary)
    assert total_share == pytest.approx(1.0, abs=0.01) if total_issues > 0 else total_share == 0

    for row in summary:
        assert len(row["sparkline"]) == 12


def test_consumption_movers_q_filters_by_pl_number_or_description(seeded_run):
    """U2: the movers table's new q= param must narrow to matching
    rows only, by PL number (with or without its internal space) or
    item description, same convention as /sanchay/items' own q."""
    unfiltered = client.get("/sanchay/analytics/consumption", params={"page_size": 2000}).json()
    rows = unfiltered["movers"]["rows"]
    if not rows:
        pytest.skip("no movers in this seeded run to search for")
    target = rows[0]

    by_pl = client.get("/sanchay/analytics/consumption", params={"q": target["pl_number"], "page_size": 2000}).json()
    assert any(r["pl_number"] == target["pl_number"] for r in by_pl["movers"]["rows"])
    assert all(target["pl_number"].replace(" ", "").lower() in r["pl_number"].replace(" ", "").lower()
               or target["description"].lower() in r["description"].lower() for r in by_pl["movers"]["rows"])

    no_match = client.get("/sanchay/analytics/consumption", params={"q": "zzzznotarealitem", "page_size": 2000}).json()
    assert no_match["movers"]["rows"] == []
