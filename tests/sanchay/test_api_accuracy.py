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


def test_accuracy_has_series_and_both_methods(seeded_run):
    res = client.get("/sanchay/accuracy", params={"weeks": 12})
    assert res.status_code == 200
    body = res.json()
    assert body["pairs_scored"] > 0
    assert 0.0 <= body["sanchay_accuracy_pct"] <= 100.0
    assert 0.0 <= body["aac_accuracy_pct"] <= 100.0
    assert len(body["series"]) > 0
    for point in body["series"]:
        assert 0.0 <= point["sanchay_accuracy_pct"] <= 100.0


def test_accuracy_largest_misses_are_sorted_descending(seeded_run):
    res = client.get("/sanchay/accuracy")
    misses = res.json()["largest_misses"]
    errs = [m["abs_error_pct"] for m in misses]
    assert errs == sorted(errs, reverse=True)


def test_accuracy_by_pattern_covers_present_patterns(seeded_run):
    res = client.get("/sanchay/accuracy")
    patterns = {p["pattern"] for p in res.json()["by_pattern"]}
    assert patterns
    assert patterns <= {"Steady", "Seasonal", "Lumpy", "New"}
