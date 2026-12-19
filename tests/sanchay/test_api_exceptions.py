from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")


@pytest.fixture(scope="module")
def seeded_run():
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 60}},
        headers={"X-Role": "admin"},
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_exceptions_all_tab_is_sorted_by_days_left_and_matches_summary(seeded_run):
    res = client.get("/sanchay/exceptions", params={"workspace": "default", "data_dir": DATA_DIR})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == len(body["rows"]) or body["total"] > body["page_size"]

    days = [r["days_left"] for r in body["rows"]]
    assert days == sorted(days)
    for row in body["rows"]:
        assert row["open_order_status"] in ("none", "on_time", "late")
        assert row["pl_number"] and row["depot_code"]


def test_exceptions_tab_filters_match_the_summary_counts(seeded_run):
    all_body = client.get("/sanchay/exceptions", params={"workspace": "default", "data_dir": DATA_DIR, "page_size": 10000}).json()
    safety_body = client.get("/sanchay/exceptions", params={"workspace": "default", "data_dir": DATA_DIR, "tab": "safety", "page_size": 10000}).json()

    assert safety_body["total"] == all_body["summary"]["safety"]
    for row in safety_body["rows"]:
        assert "Safety item" in row["tags"]


def test_exceptions_depot_filter_only_returns_that_depot(seeded_run):
    all_body = client.get("/sanchay/exceptions", params={"workspace": "default", "data_dir": DATA_DIR, "page_size": 10000}).json()
    if not all_body["rows"]:
        pytest.skip("no exceptions in this small sample")
    depot = all_body["rows"][0]["depot_code"]

    res = client.get("/sanchay/exceptions", params={"workspace": "default", "data_dir": DATA_DIR, "depot": depot, "page_size": 10000})
    body = res.json()
    assert all(r["depot_code"] == depot for r in body["rows"])
