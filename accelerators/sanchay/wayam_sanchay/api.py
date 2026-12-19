"""The /sanchay FastAPI router. Filled in at Stage 6."""

import datetime as dt
import json
import statistics
from pathlib import Path
from typing import Literal

from fastapi import APIRouter

from core.api import list_runs
from wayam_sanchay.decisions import decide_proposal
from wayam_sanchay.purti import latest_po_vendor_by_pair
from wayam_sanchay.schemas import (
    DecideFirstItem,
    DepotCount,
    HomeOut,
    RunCreateRequest,
    RunOut,
    SnapshotOut,
    SourceFreshness,
    WhatChangedThisWeek,
)
from wayam_sanchay.store import get_connection
from wayam_sanchay.workflow import nightly_cover_check, weekly_run

CRITICAL_LEVELS = ("safety", "vital")
AAC_MOVED_THRESHOLD = 0.10
LEAD_TIME_GREW_THRESHOLD = 0.10
DECIDE_FIRST_LIMIT = 5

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


_TAG_LABELS = {
    "safety": "Safety item",
    "transfer possible": "Transfer possible",
    "waiting on order": "Waiting on order",
    "low confidence": "Low confidence",
    "under 30 days": "Under 30 days",
}


def _donor_depot_count(policy_rows: list[dict], items_by_pl: dict) -> int:
    """Distinct depots that qualify as a real donor (own surplus clears
    a whole pack) for at least one other depot's exception on the same
    PL - reuses cover_monitor's own "transfer possible" rule read-side,
    rather than recomputing exceptions."""
    surplus_by_pl: dict[str, list[tuple[str, float]]] = {}
    for row in policy_rows:
        if row["surplus_at_donor"] > 0:
            surplus_by_pl.setdefault(row["pl_number"], []).append((row["depot_code"], row["surplus_at_donor"]))

    donor_depots = set()
    for row in policy_rows:
        if not row["is_exception"] or "transfer possible" not in (row["exception_tags"] or ""):
            continue
        item = items_by_pl.get(row["pl_number"])
        pack_size = item["pack_size"] if item else 0
        for depot, surplus in surplus_by_pl.get(row["pl_number"], []):
            if depot != row["depot_code"] and surplus >= max(pack_size, 0):
                donor_depots.add(depot)
    return len(donor_depots)


def _lead_time_grew_vendor_count(data_dir: str, policy_rows: list[dict], items_by_pl: dict) -> int:
    """Distinct vendors whose latest real observed lead time (Purti,
    from closed POs) exceeds their own catalog mean_lead_time_days by
    more than LEAD_TIME_GREW_THRESHOLD - only meaningful for pairs
    where Purti actually found a real, vendor-specific lead time."""
    data_path = Path(data_dir)
    vendor_by_pair = latest_po_vendor_by_pair(data_path)
    conn = get_connection()
    try:
        catalog_by_vendor = {r["name"]: r["mean_lead_time_days"] for r in conn.execute("SELECT name, mean_lead_time_days FROM sanchay_vendors")}
    finally:
        conn.close()

    grown_vendors = set()
    for row in policy_rows:
        if row["lead_time_source"] != "purti":
            continue
        vendor = vendor_by_pair.get((row["pl_number"], row["depot_code"]))
        catalog_days = catalog_by_vendor.get(vendor)
        if vendor and catalog_days and row["lead_time_days"] > catalog_days * (1 + LEAD_TIME_GREW_THRESHOLD):
            grown_vendors.add(vendor)
    return len(grown_vendors)


@router.get("/home")
def get_home(data_dir: str = DEFAULT_DATA_DIR) -> HomeOut:
    """Four figures, "Decide first", "What changed this week", and
    exceptions by depot (Board 3 S6.03 · screen 01). `week_of`/
    `run_finished_at` come from the latest matching run; every other
    figure reads `sanchay_stock_policy`/`sanchay_proposal` directly -
    no forecasting happens in this request."""
    as_of = _latest_run_as_of(data_dir)
    run_finished_at = None
    for run in list_runs(limit=20):
        if run["params"].get("data_dir") == data_dir and run["status"] in ("done", "paused"):
            run_finished_at = run.get("ended_at")
            break

    conn = get_connection()
    try:
        policy_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")]
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
        item_depot_rows = {(r["pl_number"], r["depot_code"]): dict(r) for r in conn.execute("SELECT * FROM sanchay_item_depot")}
        depots_checked = conn.execute("SELECT COUNT(DISTINCT depot_code) AS n FROM sanchay_item_depot").fetchone()["n"]

        exceptions = [r for r in policy_rows if r["is_exception"]]
        pending = [dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal WHERE status = 'pending'")]
    finally:
        conn.close()

    covers = [r["days_of_cover"] for r in policy_rows]
    safety_covers = [r["days_of_cover"] for r in policy_rows if items_by_pl.get(r["pl_number"], {}).get("criticality") in CRITICAL_LEVELS]

    pending_by_pair = {(p["pl_number"], p["depot_code"]): p for p in pending}
    criticality_rank = {"safety": 0, "vital": 0, "normal": 1}
    decide_rows = []
    for row in exceptions:
        proposal = pending_by_pair.get((row["pl_number"], row["depot_code"]))
        if proposal is None:
            continue
        item = items_by_pl.get(row["pl_number"], {})
        decide_rows.append({
            "proposal_id": proposal["id"], "pl_number": row["pl_number"], "description": item.get("description", ""),
            "depot_code": row["depot_code"], "days_left": row["days_of_cover"], "criticality": item.get("criticality", "normal"),
            "tags": [_TAG_LABELS.get(t, t) for t in (row["exception_tags"] or "").split(",") if t],
        })
    decide_rows.sort(key=lambda r: (r["days_left"], criticality_rank.get(r["criticality"], 1)))
    decide_first = decide_rows[:DECIDE_FIRST_LIMIT]

    aac_moved_count = sum(
        1 for r in policy_rows
        if (idr := item_depot_rows.get((r["pl_number"], r["depot_code"]))) and idr.get("aac_on_record")
        and abs(r["aac_proposed"] - idr["aac_on_record"]) > AAC_MOVED_THRESHOLD * idr["aac_on_record"]
    )

    by_depot: dict[str, int] = {}
    for row in exceptions:
        by_depot[row["depot_code"]] = by_depot.get(row["depot_code"], 0) + 1

    return HomeOut(
        week_of=as_of,
        items_checked=len(policy_rows),
        depots_checked=depots_checked,
        items_at_risk=len(exceptions),
        decisions_needed=len(exceptions),
        under_30_days_count=sum(1 for r in exceptions if "under 30 days" in (r["exception_tags"] or "")),
        run_finished_at=run_finished_at,
        median_days_of_cover=statistics.median(covers) if covers else 0.0,
        median_days_of_cover_safety=statistics.median(safety_covers) if safety_covers else 0.0,
        proposals_waiting=len(pending),
        proposals_waiting_demands=sum(1 for p in pending if p["demand_qty"] > 0),
        proposals_waiting_transfers=sum(1 for p in pending if p["transfer_qty"] > 0),
        decide_first=[DecideFirstItem(**r) for r in decide_first],
        decide_first_more_count=max(0, len(exceptions) - len(decide_first)),
        what_changed_this_week=WhatChangedThisWeek(
            aac_moved_count=aac_moved_count,
            lead_time_grew_vendor_count=_lead_time_grew_vendor_count(data_dir, policy_rows, items_by_pl),
            donor_depot_count=_donor_depot_count(policy_rows, items_by_pl),
            low_confidence_count=sum(1 for r in exceptions if "low confidence" in (r["exception_tags"] or "")),
        ),
        exceptions_by_depot=[DepotCount(depot_code=d, count=c) for d, c in sorted(by_depot.items(), key=lambda kv: -kv[1])],
    )
