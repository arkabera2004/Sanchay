"""The /sanchay FastAPI router. Filled in at Stage 6."""

from typing import Literal

from fastapi import APIRouter

from wayam_sanchay.decisions import decide_proposal
from wayam_sanchay.schemas import RunCreateRequest, RunOut
from wayam_sanchay.store import get_connection
from wayam_sanchay.workflow import nightly_cover_check, weekly_run

router = APIRouter(prefix="/sanchay")

_WORKFLOWS_BY_KIND = {"weekly": weekly_run, "nightly": nightly_cover_check}


def _auto_approve_pending_proposals() -> None:
    conn = get_connection()
    try:
        ids = [r["id"] for r in conn.execute("SELECT id FROM sanchay_proposal WHERE status = 'pending'")]
    finally:
        conn.close()
    for proposal_id in ids:
        decide_proposal(proposal_id, "approve", "auto_approve (POST /sanchay/runs)", actor="system")


@router.post("/runs")
def create_run(body: RunCreateRequest, kind: Literal["weekly", "nightly"] = "weekly", sync: bool = True) -> RunOut:
    """Starts a weekly or nightly run (Board 3 S7.01). `workspace` is
    accepted and validated for forward-compatibility with multi-tenant
    deployments, but this build is single-tenant (see CORE_SHIM.md) so
    it doesn't filter anything yet. `sync` is likewise accepted but
    always behaves like `sync=true`: no background task runner exists
    in core to make `sync=false` meaningfully asynchronous (logged in
    CONTRACT-GAPS.md). `run_cap_usd` is accepted but not enforced - no
    cost-tracking concept exists in core yet (also logged). If the run
    pauses for consent and `auto_approve` is set, every pending
    proposal is approved and the run is resumed once."""
    workflow = _WORKFLOWS_BY_KIND[kind]
    result = workflow.run(params=body.params)
    if body.auto_approve and result["status"] == "paused":
        _auto_approve_pending_proposals()
        result = workflow.run(params=body.params, run_id=result["run_id"], start_from=result["step"])
    return RunOut(**result)
