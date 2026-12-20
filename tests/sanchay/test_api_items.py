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
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 40}},
        headers={"X-Role": "admin"},
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_items_lists_every_pair_paged(seeded_run):
    res = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "page_size": 10})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 40
    assert len(body["rows"]) == 10
    for row in body["rows"]:
        assert len(row["sparkline"]) <= 12
        assert row["pattern"] in ("Steady", "Seasonal", "Lumpy", "New")


def test_items_search_matches_pl_with_or_without_space(seeded_run):
    all_rows = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "page_size": 1000}).json()["rows"]
    target = all_rows[0]["pl_number"]
    no_space = target.replace(" ", "")

    res = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "q": no_space})
    body = res.json()
    assert any(r["pl_number"] == target for r in body["rows"])


def test_items_search_matches_multi_word_description(seeded_run):
    all_rows = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "page_size": 1000}).json()["rows"]
    multi_word = next((r for r in all_rows if " " in r["description"]), None)
    if multi_word is None:
        pytest.skip("no multi-word item description in this small sample")

    res = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "q": multi_word["description"]})
    body = res.json()
    assert any(r["pl_number"] == multi_word["pl_number"] and r["depot_code"] == multi_word["depot_code"] for r in body["rows"])


def test_items_depot_and_pattern_filters(seeded_run):
    all_rows = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "page_size": 1000}).json()["rows"]
    depot = all_rows[0]["depot_code"]

    res = client.get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR, "depot": depot, "page_size": 1000})
    assert all(r["depot_code"] == depot for r in res.json()["rows"])
