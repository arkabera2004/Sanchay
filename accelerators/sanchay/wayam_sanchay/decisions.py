"""Proposal decisions (Board 3 S5.16): approve/change/reject with a
reason, undo within 30 minutes by the same user, and comments - every
action writes a hash-chained audit event. Policy draft/preview/send is
its own API surface (Board 3 S6.14) and is built there, not here.
"""

from __future__ import annotations

import datetime as dt

from core.audit import write_audit
from wayam_sanchay.store import get_connection

UNDO_WINDOW_MINUTES = 30
VALID_DECISIONS = {"approve", "change", "reject"}


def decide_proposal(
    proposal_id: int, decision: str, reason: str, actor: str,
    transfer_qty: float | None = None, demand_qty: float | None = None,
) -> dict:
    """Records a stores officer's decision and writes the audit event -
    the only mutation path for a proposal's status. "change" (Board 3
    S6.09) may override the drafted transfer_qty/demand_qty; any other
    decision leaves them as drafted."""
    if decision not in VALID_DECISIONS:
        raise ValueError(f"unknown decision: {decision!r} (must be one of {sorted(VALID_DECISIONS)})")
    conn = get_connection()
    try:
        now = dt.datetime.now(dt.UTC).isoformat()
        if transfer_qty is not None:
            conn.execute("UPDATE sanchay_proposal SET transfer_qty = ? WHERE id = ?", (transfer_qty, proposal_id))
        if demand_qty is not None:
            conn.execute("UPDATE sanchay_proposal SET demand_qty = ? WHERE id = ?", (demand_qty, proposal_id))
        conn.execute(
            "UPDATE sanchay_proposal SET status = ?, decided_by = ?, decided_at = ?, decision_reason = ? WHERE id = ?",
            (decision, actor, now, reason, proposal_id),
        )
        conn.commit()
    finally:
        conn.close()
    return write_audit(actor, f"proposal_{decision}", "proposal", str(proposal_id), {"reason": reason})


def save_proposal_draft(proposal_id: int, actor: str, transfer_qty: float, demand_qty: float) -> dict:
    """Persists an edited transfer/demand quantity on a still-pending
    proposal (Board 2 H2: "Decision panel saves quantity edits as a
    draft on blur") without recording a decision - status, decided_by
    and decided_at are untouched, so the proposal stays open for the
    officer to actually approve/change/reject later."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE sanchay_proposal SET transfer_qty = ?, demand_qty = ? WHERE id = ? AND status = 'pending'",
            (transfer_qty, demand_qty, proposal_id),
        )
        conn.commit()
    finally:
        conn.close()
    return write_audit(actor, "proposal_draft_saved", "proposal", str(proposal_id), {"transfer_qty": transfer_qty, "demand_qty": demand_qty})


def undo_decision(proposal_id: int, actor: str, now: dt.datetime | None = None) -> dict:
    """Reverts a proposal to pending, only within 30 minutes and only
    for the user who made the original decision (Board 3: "undo within
    30 min by the same user")."""
    now = now or dt.datetime.now(dt.UTC)
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM sanchay_proposal WHERE id = ?", (proposal_id,)).fetchone()
        if row is None:
            raise ValueError(f"no such proposal: {proposal_id}")
        if row["status"] == "pending":
            raise ValueError("proposal has no decision to undo")
        if row["decided_by"] != actor:
            raise PermissionError("only the user who made the decision may undo it")
        decided_at = dt.datetime.fromisoformat(row["decided_at"])
        if (now - decided_at).total_seconds() > UNDO_WINDOW_MINUTES * 60:
            raise ValueError(f"the {UNDO_WINDOW_MINUTES}-minute undo window has passed")
        conn.execute(
            "UPDATE sanchay_proposal SET status = 'pending', decided_by = NULL, decided_at = NULL, decision_reason = NULL WHERE id = ?",
            (proposal_id,),
        )
        conn.commit()
    finally:
        conn.close()
    return write_audit(actor, "proposal_undo", "proposal", str(proposal_id), {})


def add_comment(proposal_id: int, author: str, text: str) -> dict:
    """Any user (view-only included - commenting isn't a decision) can
    leave a note on a proposal."""
    conn = get_connection()
    try:
        now = dt.datetime.now(dt.UTC).isoformat()
        conn.execute(
            "INSERT INTO sanchay_proposal_comment (proposal_id, author, text, created_at) VALUES (?,?,?,?)",
            (proposal_id, author, text, now),
        )
        conn.commit()
    finally:
        conn.close()
    return write_audit(author, "proposal_comment", "proposal", str(proposal_id), {"text": text})
