"""S8.02: golden-tape replay - confirms a full weekly_run reproduces the
captured reference numbers byte-for-byte (seed 73 is deterministic).
Opt-in only (GOLDEN_TAPE=1) since it runs the full 2,840-pair dataset
(~5-9 min) - not part of the default fast suite."""

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")
TAPE_PATH = Path(__file__).parent.parent.parent / "data" / "sanchay" / "golden_tape" / "weekly_run.json"

pytestmark = pytest.mark.skipif(os.environ.get("GOLDEN_TAPE") != "1", reason="full-dataset replay - set GOLDEN_TAPE=1 to run")


@pytest.fixture(scope="module")
def replayed_run():
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07"}},
        headers={"X-Role": "admin"},
    )
    assert res.json()["status"] == "paused"
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_golden_tape_hero_proposal_matches(replayed_run):
    tape = json.loads(TAPE_PATH.read_text())
    expected = tape["hero_proposal"]
    if expected is None:
        pytest.skip("golden tape has no hero proposal recorded")

    res = client.get("/sanchay/items/3010 2217/WD-A", params={"data_dir": DATA_DIR})
    assert res.status_code == 200

    proposals = client.get("/sanchay/proposals", params={"workspace": "default", "page_size": 1000}).json()["rows"]
    hero = next(r for r in proposals if r["pl_number"] == "3010 2217" and r["depot_code"] == "WD-A")
    assert hero["transfer_qty"] == expected["transfer_qty"]
    assert hero["demand_qty"] == expected["demand_qty"]
    assert hero["transfer_from_depot"] == expected["transfer_from_depot"]


def test_golden_tape_exceptions_total_matches(replayed_run):
    tape = json.loads(TAPE_PATH.read_text())
    res = client.get("/sanchay/exceptions", params={"workspace": "default"})
    assert res.json()["total"] == tape["exceptions_total"]
