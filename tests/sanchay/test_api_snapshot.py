from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")
VARIANT_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay" / "variants" / "imms_stale")


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_snapshot_before_any_run_falls_back_to_as_of_json(fresh_db):
    res = client.get("/sanchay/snapshot", params={"data_dir": DATA_DIR})
    assert res.status_code == 200
    body = res.json()
    assert body["as_of"] == "2026-12-07"
    assert body["sources"] == []


def test_snapshot_after_a_run_uses_the_runs_own_as_of(fresh_db):
    client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 5}},
        headers={"X-Role": "admin"},
    )
    res = client.get("/sanchay/snapshot", params={"data_dir": DATA_DIR})
    assert res.status_code == 200
    assert res.json()["as_of"] == "2026-12-07"


def test_snapshot_reports_source_freshness_and_staleness_when_tracked(fresh_db):
    """imms_stale's own extract_status.json has imms 2 days behind
    udm/ireps - against an explicit as_of of 2026-12-07, imms is
    48h old (> the 26h threshold) and the other two are 0h old."""
    res = client.get("/sanchay/snapshot", params={"data_dir": VARIANT_DIR, "as_of": "2026-12-07"})
    assert res.status_code == 200
    sources = {s["name"]: s for s in res.json()["sources"]}
    assert sources.keys() == {"imms", "udm", "ireps"}
    assert sources["imms"]["stale"] is True
    assert sources["imms"]["rows"] == 1200000
    assert sources["udm"]["stale"] is False
    assert sources["ireps"]["stale"] is False
