from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")


@pytest.fixture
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


def test_home_shape_and_counts_are_internally_consistent(seeded_run):
    res = client.get("/sanchay/home", params={"data_dir": DATA_DIR})
    assert res.status_code == 200
    body = res.json()

    assert body["week_of"] == "2026-12-07"
    assert 0.0 <= body["sanchay_accuracy_pct_12w"] <= 100.0
    assert 0.0 <= body["aac_accuracy_pct_12w"] <= 100.0
    assert body["items_checked"] == 60
    assert body["depots_checked"] > 0
    assert body["items_at_risk"] >= 0
    assert body["decisions_needed"] == body["items_at_risk"]
    assert body["median_days_of_cover"] >= 0
    assert body["proposals_waiting"] >= 0
    assert body["proposals_waiting_demands"] + 0 >= 0
    assert body["decide_first_more_count"] == max(0, body["items_at_risk"] - len(body["decide_first"]))

    # decide_first is ranked by days left ascending
    days = [row["days_left"] for row in body["decide_first"]]
    assert days == sorted(days)

    for row in body["decide_first"]:
        assert row["pl_number"] and row["depot_code"]
        assert isinstance(row["tags"], list)

    changed = body["what_changed_this_week"]
    for key in ("aac_moved_count", "lead_time_grew_vendor_count", "donor_depot_count", "low_confidence_count"):
        assert changed[key] >= 0

    total_by_depot = sum(row["count"] for row in body["exceptions_by_depot"])
    assert total_by_depot == body["items_at_risk"]


def test_home_before_any_run_is_still_a_valid_empty_response():
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.get("/sanchay/home")
    assert res.status_code == 200
    body = res.json()
    assert body["sanchay_accuracy_pct_12w"] == 0.0
    assert body["aac_accuracy_pct_12w"] == 0.0
    assert body["items_checked"] == 0
    assert body["items_at_risk"] == 0
    assert body["decide_first"] == []
    assert body["exceptions_by_depot"] == []
    if DB_PATH.exists():
        DB_PATH.unlink()
