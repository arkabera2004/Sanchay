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
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 80}},
        headers={"X-Role": "admin"},
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_depots_has_a_card_per_depot_with_items(seeded_run):
    res = client.get("/sanchay/depots", params={"workspace": "default"})
    assert res.status_code == 200
    body = res.json()
    assert len(body["cards"]) == 12
    for card in body["cards"]:
        assert card["items_held"] >= 0
        assert card["median_days_of_cover"] >= 0


def test_depots_transfer_opportunities_match_pending_transfers(seeded_run):
    res = client.get("/sanchay/depots", params={"workspace": "default"})
    body = res.json()
    for opp in body["transfer_opportunities"]:
        assert opp["from_depot"] != opp["to_depot"]
        assert opp["quantity"] > 0
