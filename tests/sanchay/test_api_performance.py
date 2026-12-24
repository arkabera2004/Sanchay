import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH, get_connection

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")
ADMIN = {"X-Role": "admin"}
MAX_MS = 300


@pytest.fixture(scope="session")
def full_run():
    """One full, no-pairs_limit weekly_run - Board 3 S6.20's own
    "full data" requirement. Session-scoped: every test in this file
    shares the one run."""
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07"}},
        headers=ADMIN,
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def _a_pending_proposal_id() -> int:
    conn = get_connection()
    try:
        row = conn.execute("SELECT id FROM sanchay_proposal WHERE status = 'pending' LIMIT 1").fetchone()
        return row["id"]
    finally:
        conn.close()


def _an_item_pair() -> tuple[str, str]:
    conn = get_connection()
    try:
        row = conn.execute("SELECT pl_number, depot_code FROM sanchay_stock_policy LIMIT 1").fetchone()
        return row["pl_number"], row["depot_code"]
    finally:
        conn.close()


def _timed_get(path: str, **kwargs) -> float:
    start = time.monotonic()
    res = client.get(path, **kwargs)
    elapsed_ms = (time.monotonic() - start) * 1000
    assert res.status_code == 200, (path, res.text)
    return elapsed_ms


def test_every_view_endpoint_answers_under_300ms(full_run):
    pl, depot = _an_item_pair()
    proposal_id = _a_pending_proposal_id()

    timings = {
        "/sanchay/snapshot": _timed_get("/sanchay/snapshot", params={"data_dir": DATA_DIR}),
        "/sanchay/home": _timed_get("/sanchay/home", params={"data_dir": DATA_DIR}),
        "/sanchay/exceptions": _timed_get("/sanchay/exceptions", params={"workspace": "default", "data_dir": DATA_DIR}),
        "/sanchay/items": _timed_get("/sanchay/items", params={"workspace": "default", "data_dir": DATA_DIR}),
        f"/sanchay/items/{pl}/{depot}": _timed_get(f"/sanchay/items/{pl}/{depot}", params={"data_dir": DATA_DIR}),
        "/sanchay/proposals": _timed_get("/sanchay/proposals", params={"workspace": "default"}),
        f"/sanchay/proposals/{proposal_id}": _timed_get(f"/sanchay/proposals/{proposal_id}"),
        "/sanchay/depots": _timed_get("/sanchay/depots", params={"workspace": "default"}),
        "/sanchay/accuracy": _timed_get("/sanchay/accuracy"),
        "/sanchay/policy": _timed_get("/sanchay/policy", params={"data_dir": DATA_DIR}),
        "/sanchay/sources": _timed_get("/sanchay/sources", params={"data_dir": DATA_DIR}),
        "/sanchay/analytics/inventory": _timed_get("/sanchay/analytics/inventory", params={"data_dir": DATA_DIR}),
        "/sanchay/analytics/abc-ved": _timed_get("/sanchay/analytics/abc-ved", params={"data_dir": DATA_DIR}),
        "/sanchay/analytics/consumption": _timed_get("/sanchay/analytics/consumption", params={"data_dir": DATA_DIR}),
        "/sanchay/analytics/vendors": _timed_get("/sanchay/analytics/vendors", params={"data_dir": DATA_DIR}),
        "/sanchay/analytics/orders": _timed_get("/sanchay/analytics/orders", params={"data_dir": DATA_DIR}),
        "/sanchay/analytics/impact": _timed_get("/sanchay/analytics/impact", params={"data_dir": DATA_DIR}),
    }

    for path, ms in timings.items():
        assert ms < MAX_MS, f"{path} took {ms:.1f}ms (> {MAX_MS}ms)"
