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
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 80}},
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def _a_pending_proposal_id() -> int | None:
    conn = get_connection()
    try:
        row = conn.execute("SELECT id FROM sanchay_proposal WHERE status = 'pending' LIMIT 1").fetchone()
        return row["id"] if row else None
    finally:
        conn.close()


def test_proposals_list_and_filter_by_status(seeded_run):
    res = client.get("/sanchay/proposals", params={"workspace": "default"})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] >= 0
    for row in body["rows"]:
        assert row["status"] in ("pending", "approve", "change", "reject")

    pending = client.get("/sanchay/proposals", params={"workspace": "default", "status": "pending"}).json()
    assert all(r["status"] == "pending" for r in pending["rows"])


def test_proposal_detail_has_options_reasons_and_rights(seeded_run):
    pid = _a_pending_proposal_id()
    if pid is None:
        pytest.skip("no pending proposal in this small sample")
    res = client.get(f"/sanchay/proposals/{pid}")
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == pid
    assert len(body["options"]) >= 2
    assert len(body["reasons"]) == 4
    assert "can_decide" in body["rights"]


def test_proposal_detail_404_for_unknown_id(seeded_run):
    res = client.get("/sanchay/proposals/99999999")
    assert res.status_code == 404


def test_decide_approve_then_undo(seeded_run):
    pid = _a_pending_proposal_id()
    if pid is None:
        pytest.skip("no pending proposal in this small sample")

    res = client.post(f"/sanchay/proposals/{pid}/decide", json={"decision": "approve", "actor": "officer1", "checked": True})
    assert res.status_code == 200
    assert client.get(f"/sanchay/proposals/{pid}").json()["status"] == "approve"

    undo = client.post(f"/sanchay/proposals/{pid}/undo", json={"actor": "officer1"})
    assert undo.status_code == 200
    assert client.get(f"/sanchay/proposals/{pid}").json()["status"] == "pending"


def test_decide_reject_requires_a_reason(seeded_run):
    conn = get_connection()
    try:
        row = conn.execute("SELECT id FROM sanchay_proposal WHERE status = 'pending' LIMIT 1").fetchone()
    finally:
        conn.close()
    if row is None:
        pytest.skip("no pending proposal in this small sample")
    pid = row["id"]

    res = client.post(f"/sanchay/proposals/{pid}/decide", json={"decision": "reject", "actor": "officer1"})
    assert res.status_code == 422


def test_decide_change_must_be_pack_multiples(seeded_run):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT p.id, i.pack_size FROM sanchay_proposal p JOIN sanchay_items i ON i.pl_number = p.pl_number "
            "WHERE p.status = 'pending' AND i.pack_size > 1 LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        pytest.skip("no suitable pending proposal in this small sample")

    res = client.post(
        f"/sanchay/proposals/{row['id']}/decide",
        json={"decision": "change", "actor": "officer1", "demand_qty": row["pack_size"] + 1, "checked": True},
    )
    assert res.status_code == 422


def test_comment_is_readable_in_detail(seeded_run):
    pid = _a_pending_proposal_id()
    if pid is None:
        pytest.skip("no pending proposal in this small sample")
    res = client.post(f"/sanchay/proposals/{pid}/comments", json={"author": "viewer1", "text": "looks right to me"})
    assert res.status_code == 200
    detail = client.get(f"/sanchay/proposals/{pid}").json()
    assert any(c["text"] == "looks right to me" for c in detail["comments"])
