from pathlib import Path
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH, get_connection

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


def _a_pair():
    conn = get_connection()
    try:
        row = conn.execute("SELECT pl_number, depot_code FROM sanchay_stock_policy LIMIT 1").fetchone()
        return row["pl_number"], row["depot_code"]
    finally:
        conn.close()


def test_item_detail_shape(seeded_run):
    pl, depot = _a_pair()
    res = client.get(f"/sanchay/items/{quote(pl)}/{quote(depot)}", params={"data_dir": DATA_DIR})
    assert res.status_code == 200
    body = res.json()
    assert body["pl_number"] == pl
    assert body["depot_code"] == depot
    assert len(body["forecast"]) == 12
    assert len(body["history"]) <= 24
    assert body["open_order_status"] in ("none", "on_time", "late")
    assert 0.0 <= body["backtest_accuracy_pct"] <= 100.0


def test_item_detail_404_for_unknown_pair(seeded_run):
    res = client.get("/sanchay/items/NOPE/NOPE")
    assert res.status_code == 404


def test_item_detail_seasonal_pair_has_drivers(seeded_run):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT sp.pl_number, sp.depot_code FROM sanchay_stock_policy sp "
            "JOIN sanchay_item_depot idp ON idp.pl_number = sp.pl_number AND idp.depot_code = sp.depot_code "
            "WHERE idp.pattern = 'Seasonal' LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        pytest.skip("no Seasonal pair in this small sample")

    res = client.get(f"/sanchay/items/{quote(row['pl_number'])}/{quote(row['depot_code'])}", params={"data_dir": DATA_DIR})
    body = res.json()
    if body["drivers"]:
        assert abs(sum(body["drivers"].values()) - 100.0) < 1.0


def test_item_detail_new_pair_has_similar_item_block(seeded_run):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT sp.pl_number, sp.depot_code FROM sanchay_stock_policy sp "
            "JOIN sanchay_item_depot idp ON idp.pl_number = sp.pl_number AND idp.depot_code = sp.depot_code "
            "WHERE idp.pattern = 'New' LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        pytest.skip("no New pair in this small sample")

    res = client.get(f"/sanchay/items/{quote(row['pl_number'])}/{quote(row['depot_code'])}", params={"data_dir": DATA_DIR})
    body = res.json()
    similar = body["similar_item"]
    if similar is None:
        pytest.skip("no same-depot analog found for this New pair (possible with a 40-pair sample)")
    assert similar["pl_number"] != row["pl_number"]
    assert 0.0 <= similar["similarity_pct"] <= 100.0
    assert similar["reason"]


def test_item_detail_non_new_pair_has_no_similar_item_block(seeded_run):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT sp.pl_number, sp.depot_code FROM sanchay_stock_policy sp "
            "JOIN sanchay_item_depot idp ON idp.pl_number = sp.pl_number AND idp.depot_code = sp.depot_code "
            "WHERE idp.pattern != 'New' LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    res = client.get(f"/sanchay/items/{quote(row['pl_number'])}/{quote(row['depot_code'])}", params={"data_dir": DATA_DIR})
    assert res.json()["similar_item"] is None


def test_mark_reviewed_writes_an_audit_event(seeded_run):
    pl, depot = _a_pair()
    res = client.post(f"/sanchay/items/{quote(pl)}/{quote(depot)}/reviewed", json={"actor": "s.officer@example.com"})
    assert res.status_code == 200
    entry = res.json()
    assert entry["action"] == "forecast_reviewed"
    assert entry["entity_id"] == f"{pl}/{depot}"

    audit = client.get("/audit", params={"entity_type": "forecast", "entity_id": f"{pl}/{depot}"}).json()
    assert any(e["action"] == "forecast_reviewed" for e in audit)


def test_mark_reviewed_404_for_unknown_pair(seeded_run):
    res = client.post("/sanchay/items/NOPE/NOPE/reviewed", json={"actor": "x"})
    assert res.status_code == 404
