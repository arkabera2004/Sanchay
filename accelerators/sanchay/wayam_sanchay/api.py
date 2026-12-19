"""The /sanchay FastAPI router. Filled in at Stage 6."""

import datetime as dt
import json
from pathlib import Path
from typing import Literal

from fastapi import APIRouter

from core.api import list_runs
from wayam_sanchay.decisions import decide_proposal
from wayam_sanchay.schemas import RunCreateRequest, RunOut, SnapshotOut, SourceFreshness
from wayam_sanchay.store import get_connection
from wayam_sanchay.workflow import nightly_cover_check, weekly_run

router = APIRouter(prefix="/sanchay")

_WORKFLOWS_BY_KIND = {"weekly": weekly_run, "nightly": nightly_cover_check}

#: this build is single-deployment/single-data-dir (no Settings module
#: exists yet) - every endpoint that needs a data directory defaults
#: here and accepts an override only for tests.
DEFAULT_DATA_DIR = "data/sanchay"

#: matches analysis.py's check_freshness() own threshold (S2.19).
STALE_AFTER_HOURS = 26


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


def _latest_run_as_of(data_dir: str) -> str | None:
    for run in list_runs(limit=20):
        if run["params"].get("data_dir") == data_dir and run["params"].get("as_of"):
            return run["params"]["as_of"]
    return None


@router.get("/snapshot")
def get_snapshot(data_dir: str = DEFAULT_DATA_DIR, as_of: str | None = None) -> SnapshotOut:
    """as_of, source freshness/staleness (Board 3 S6.02) - drives the
    freshness card and the stale state (S05). `as_of` picks the point
    in time staleness is measured against; if not given, the latest
    run's own as_of is used, else the data directory's own
    `as_of.json`. Source freshness itself only exists where
    `extract_status.json` is present (the S2.19 staleness-test
    variants) - the main dataset has none, so `sources` is empty for
    it, matching `check_freshness()`'s own no-op policy there."""
    resolved_as_of = as_of or _latest_run_as_of(data_dir)
    if resolved_as_of is None:
        as_of_path = Path(data_dir) / "as_of.json"
        resolved_as_of = json.loads(as_of_path.read_text())["as_of"][:10] if as_of_path.exists() else None

    status_path = Path(data_dir) / "extract_status.json"
    sources = []
    if status_path.exists() and resolved_as_of is not None:
        as_of_date = dt.date.fromisoformat(resolved_as_of)
        status = json.loads(status_path.read_text())
        for name, info in status.items():
            last_extract = dt.date.fromisoformat(info["last_extract"])
            age_hours = (as_of_date - last_extract).days * 24
            sources.append(SourceFreshness(name=name, last_extract=info["last_extract"], rows=info.get("rows"), stale=age_hours > STALE_AFTER_HOURS))

    return SnapshotOut(as_of=resolved_as_of, sources=sources)
