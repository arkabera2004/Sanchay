import datetime as dt

import pytest
from wayam_sanchay.decisions import add_comment, decide_proposal, undo_decision
from wayam_sanchay.store import DB_PATH, get_connection

from core.audit import verify_chain
from core.db import DB_PATH as CORE_DB_PATH


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    if CORE_DB_PATH.exists():
        CORE_DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()
    if CORE_DB_PATH.exists():
        CORE_DB_PATH.unlink()


def _make_proposal() -> int:
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO sanchay_proposal (pl_number, depot_code, transfer_qty, demand_qty, status, created_at) VALUES (?,?,?,?,?,?)",
            ("PL1", "WD-A", 0.0, 100.0, "pending", dt.datetime.now(dt.UTC).isoformat()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def test_decide_proposal_updates_status_and_writes_audit(fresh_db):
    proposal_id = _make_proposal()
    entry = decide_proposal(proposal_id, "approve", reason="matches the planned transfer", actor="officer1")
    assert entry["action"] == "proposal_approve"

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM sanchay_proposal WHERE id = ?", (proposal_id,)).fetchone()
    finally:
        conn.close()
    assert row["status"] == "approve"
    assert row["decided_by"] == "officer1"
    assert verify_chain()["ok"] is True


def test_decide_proposal_rejects_an_unknown_decision(fresh_db):
    proposal_id = _make_proposal()
    with pytest.raises(ValueError):
        decide_proposal(proposal_id, "maybe", reason="", actor="officer1")


def test_undo_decision_within_the_window_by_the_same_user(fresh_db):
    proposal_id = _make_proposal()
    decide_proposal(proposal_id, "reject", reason="not needed", actor="officer1")
    undo_decision(proposal_id, actor="officer1", now=dt.datetime.now(dt.UTC) + dt.timedelta(minutes=10))

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM sanchay_proposal WHERE id = ?", (proposal_id,)).fetchone()
    finally:
        conn.close()
    assert row["status"] == "pending"
    assert row["decided_by"] is None


def test_undo_decision_fails_after_the_window(fresh_db):
    proposal_id = _make_proposal()
    decide_proposal(proposal_id, "reject", reason="not needed", actor="officer1")
    with pytest.raises(ValueError, match="window"):
        undo_decision(proposal_id, actor="officer1", now=dt.datetime.now(dt.UTC) + dt.timedelta(minutes=31))


def test_undo_decision_fails_for_a_different_user(fresh_db):
    proposal_id = _make_proposal()
    decide_proposal(proposal_id, "reject", reason="not needed", actor="officer1")
    with pytest.raises(PermissionError):
        undo_decision(proposal_id, actor="officer2")


def test_add_comment_writes_audit_and_is_readable(fresh_db):
    proposal_id = _make_proposal()
    add_comment(proposal_id, author="viewer1", text="looks right to me")

    conn = get_connection()
    try:
        comments = conn.execute("SELECT * FROM sanchay_proposal_comment WHERE proposal_id = ?", (proposal_id,)).fetchall()
    finally:
        conn.close()
    assert len(comments) == 1
    assert comments[0]["text"] == "looks right to me"
    assert verify_chain()["ok"] is True


def test_decide_proposal_change_overrides_quantities(fresh_db):
    """"change and approve" (Board 3 S6.09) lets the officer override
    the drafted transfer/demand quantities before the decision is
    recorded."""
    proposal_id = _make_proposal()
    decide_proposal(proposal_id, "change", reason="donor had less than planned", actor="officer1", transfer_qty=50.0, demand_qty=60.0)

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM sanchay_proposal WHERE id = ?", (proposal_id,)).fetchone()
    finally:
        conn.close()
    assert row["transfer_qty"] == 50.0
    assert row["demand_qty"] == 60.0
    assert row["status"] == "change"


def test_decide_proposal_approve_leaves_quantities_untouched_when_not_given(fresh_db):
    proposal_id = _make_proposal()
    decide_proposal(proposal_id, "approve", reason="as drafted", actor="officer1")

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM sanchay_proposal WHERE id = ?", (proposal_id,)).fetchone()
    finally:
        conn.close()
    assert row["demand_qty"] == 100.0
