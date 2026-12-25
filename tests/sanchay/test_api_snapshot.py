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
    res = client.get("/sanchay/snapshot")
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
    res = client.get("/sanchay/snapshot")
    assert res.status_code == 200
    assert res.json()["as_of"] == "2026-12-07"


def test_snapshot_reports_source_freshness_and_staleness_when_tracked(fresh_db, monkeypatch):
    """imms_stale's own extract_status.json has imms 2 days behind
    udm/ireps - against an explicit as_of of 2026-12-07, imms is
    48h old (> the 26h threshold) and the other two are 0h old.
    F0.3: data_dir is server config only now, not a query param, so
    this test (which needs a different, staleness-crafted data
    directory) points the server at VARIANT_DIR by patching the
    module's own DEFAULT_DATA_DIR, the same way a real deployment
    would via its actual config - never through the request."""
    monkeypatch.setattr("wayam_sanchay.api.DEFAULT_DATA_DIR", VARIANT_DIR)
    res = client.get("/sanchay/snapshot", params={"as_of": "2026-12-07"})
    assert res.status_code == 200
    sources = {s["key"]: s for s in res.json()["sources"]}
    assert sources.keys() == {"imms", "udm", "ireps"}
    assert sources["imms"]["display_name"] == "iMMS"
    assert sources["imms"]["stale"] is True
    assert sources["imms"]["rows"] == 1200000
    assert sources["udm"]["stale"] is False
    assert sources["ireps"]["stale"] is False
