from pathlib import Path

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


def test_ask_answers_with_figures_and_sources(seeded_run):
    pl, depot = _a_pair()
    res = client.post("/sanchay/ask", json={"question": "Why are we short?", "pl_number": pl, "depot_code": depot})
    assert res.status_code == 200
    body = res.json()
    assert body["answer"]
    assert body["used_llm"] is False
    assert body["figures"]["on_hand"] >= 0
    assert len(body["sources"]) >= 1
    assert len(body["follow_ups"]) == 3


def test_ask_404_without_source_records(seeded_run):
    res = client.post("/sanchay/ask", json={"question": "why?", "pl_number": "NOPE", "depot_code": "NOPE"})
    assert res.status_code == 404
