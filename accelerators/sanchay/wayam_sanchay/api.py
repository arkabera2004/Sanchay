"""The /sanchay FastAPI router. Filled in at Stage 6."""

import csv
import datetime as dt
import functools
import io
import json
import statistics
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Response

from core.api import list_runs
from core.audit import list_audit, write_audit
from core.db import get_connection as get_core_connection
from core.llm import call_llm
from wayam_sanchay.analytics import run_analytics_rollup
from wayam_sanchay.backtest import accuracy as backtest_accuracy
from wayam_sanchay.decisions import add_comment, decide_proposal, save_proposal_draft, undo_decision
from wayam_sanchay.planner import days_without_stock
from wayam_sanchay.policy import Z_BY_SERVICE_LEVEL, max_cover_days_for_criticality, reorder_point, safety_stock, z_for_criticality
from wayam_sanchay.purti import latest_po_vendor_by_pair
from wayam_sanchay.schemas import (
    AacChangeValue,
    AbcVedCell,
    AbcVedOut,
    AbcVedRow,
    AbcVedStatCard,
    AbcVedStatCards,
    AbcVedTableOut,
    AccuracyMiss,
    AccuracyOut,
    AccuracyWeekPoint,
    AgeingBucket,
    AskOut,
    AskRequest,
    AskSource,
    AtRiskOut,
    AtRiskRow,
    ByDepotImpactOut,
    ByDepotImpactRow,
    ByWeekPoint,
    ClosestToReorderRow,
    CommentRequest,
    ConsumptionOut,
    CountValue,
    DecideFirstItem,
    DecideRequest,
    DepotCard,
    DepotCount,
    DepotsOut,
    DraftRequest,
    ExceptionRow,
    ExceptionsOut,
    ExceptionsSummary,
    ExtractHistoryRow,
    ExtractNowRequest,
    FamilyMonthPoint,
    FamilySummaryRow,
    HomeOut,
    ImpactAccuracyByPattern,
    ImpactOut,
    InventoryBands,
    InventoryDepotCritPoint,
    InventoryMonthPoint,
    InventoryOut,
    ItemDetailOut,
    ItemRow,
    ItemsOut,
    LevelShiftRow,
    LevelShiftsOut,
    LinkedTool,
    MoverRow,
    MoversOut,
    NonMovingOut,
    NonMovingRow,
    OnTimeQuarterPoint,
    OrdersFunnel,
    OrdersOut,
    PatternAccuracy,
    PatternCounts,
    PolicyDraftOut,
    PolicyDraftRequest,
    PolicyOut,
    PolicyPreviewOut,
    PromisedVsActualPoint,
    ProposalCommentOut,
    ProposalDetailOut,
    ProposalListRow,
    ProposalOptionOut,
    ProposalReasonOut,
    ProposalRightsOut,
    ProposalsOut,
    RejectReasonRow,
    ReviewedRequest,
    RunCreateRequest,
    RunOut,
    ScorecardOut,
    SeasonalityPoint,
    SeriesPoint,
    SimilarItemOut,
    SingleSourceOut,
    SingleSourceRow,
    SnapshotOut,
    SourceCard,
    SourceFreshness,
    SourcesOut,
    SurplusRow,
    TestConnectionOut,
    TopSurplusOut,
    TransferOpportunity,
    UndoRequest,
    ValueDueMonthPoint,
    VendorScoreRow,
    VendorsOut,
    WagonsPoint,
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

ROLES = ("stores_officer", "controlling_officer", "admin", "view_only")

#: Board 3 S6.18 - canned per-state responses for the frontend's own
#: tests, one JSON file per state (s01..s13), each {"endpoint": ...,
#: "data": ...} - "endpoint" guards against using the wrong state for
#: the wrong view. Not every endpoint has a fixture for every state;
#: states without one for the endpoint you're on raise 404.
FIXTURES_DIR = Path(__file__).parent / "fixtures" / "states"


def _state_fixture(state: str | None, endpoint: str) -> dict | None:
    if not state:
        return None
    path = FIXTURES_DIR / f"{state}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"no fixture for state {state!r}")
    content = json.loads(path.read_text())
    if content["endpoint"] != endpoint:
        raise HTTPException(status_code=404, detail=f"state {state!r} has no fixture for the {endpoint!r} view")
    return content["data"]


@dataclass
class Identity:
    """Resolved from X-Role/X-Depot (Board 3 S6.17) - the one function
    every endpoint that needs rights reads its caller's identity
    through. No real auth exists in this build (no login, no tokens);
    the headers are trusted as given, same as every other field a
    caller sends."""
    role: str
    depot: str | None


def current_identity(x_role: str | None = Header(default=None), x_depot: str | None = Header(default=None)) -> Identity:
    role = x_role if x_role in ROLES else "view_only"
    return Identity(role=role, depot=x_depot)


def require_admin(identity: Identity = Depends(current_identity)) -> Identity:
    """admin = sources, runs, audit (Board 3 S6.17)."""
    if identity.role != "admin":
        raise HTTPException(status_code=403, detail="only admin may do this")
    return identity


def _auto_approve_pending_proposals() -> None:
    conn = get_connection()
    try:
        ids = [r["id"] for r in conn.execute("SELECT id FROM sanchay_proposal WHERE status = 'pending'")]
    finally:
        conn.close()
    for proposal_id in ids:
        decide_proposal(proposal_id, "approve", "auto_approve (POST /sanchay/runs)", actor="system")


@router.post("/runs")
def create_run(body: RunCreateRequest, kind: Literal["weekly", "nightly"] = "weekly", sync: bool = True, _: Identity = Depends(require_admin)) -> RunOut:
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
    params = dict(body.params)
    retry_run_id = None
    retry_start_from = None
    if body.run_id:
        # runs/node_runs live in core's own db (core/db.py), not this
        # module's sanchay business db - using the wrong get_connection
        # here 500'd every retry with "no such table: runs" (found by
        # tracing the Retry button's actual request/response directly,
        # not assumed from reading alone).
        conn = get_core_connection()
        try:
            run_row = conn.execute("SELECT params_json FROM runs WHERE id = ?", (body.run_id,)).fetchone()
            failed_row = conn.execute(
                "SELECT step FROM node_runs WHERE run_id = ? AND status = 'failed' ORDER BY id DESC LIMIT 1",
                (body.run_id,),
            ).fetchone()
        finally:
            conn.close()
        if run_row is not None:
            params = json.loads(run_row["params_json"])
        if failed_row is not None:
            retry_run_id = body.run_id
            retry_start_from = failed_row["step"]
    params.setdefault("data_dir", DEFAULT_DATA_DIR)
    if not params.get("as_of"):
        resolved_as_of = _latest_run_as_of(params["data_dir"])
        if resolved_as_of is None:
            as_of_path = Path(params["data_dir"]) / "as_of.json"
            resolved_as_of = json.loads(as_of_path.read_text())["as_of"][:10] if as_of_path.exists() else None
        if resolved_as_of is not None:
            params["as_of"] = resolved_as_of
    result = workflow.run(params=params, run_id=retry_run_id, start_from=retry_start_from)
    if body.auto_approve and result["status"] == "paused":
        _auto_approve_pending_proposals()
        result = workflow.run(params=params, run_id=result["run_id"], start_from=result["step"])
    if kind == "weekly" and result["status"] in ("done", "paused"):
        _refresh_analytics(params["data_dir"], params["as_of"])
        _warm_vendor_lookup_cache(params["data_dir"])
        _accuracy_summary(weeks=12)
    return RunOut(**result)


def _warm_vendor_lookup_cache(data_dir: str) -> None:
    """F0.4 root cause: _cached_latest_po_vendor_by_pair's lru_cache is
    empty until the first real request, so whichever request calls
    GET /sanchay/home first always pays a full ireps_orders.csv parse
    (thousands of rows) - this is exactly what made the 300ms
    performance test fail. Pre-warming it here, right after the run
    that invalidates it, means every request after that - including
    the first - hits a warm cache."""
    ireps_path = Path(data_dir) / "ireps_orders.csv"
    if ireps_path.exists():
        _cached_latest_po_vendor_by_pair(data_dir, ireps_path.stat().st_mtime)


def _refresh_analytics(data_dir: str, as_of: str) -> dict[str, int]:
    """Post-run job (DESIGN.md's rollup section) - a plain function call
    after weekly_run, not a new @step. Shared by create_run and
    POST /sanchay/analytics/refresh."""
    policy = json.loads((Path(data_dir) / "policy.json").read_text())
    conn = get_connection()
    try:
        counts = run_analytics_rollup(conn, dt.date.fromisoformat(as_of), policy)
    finally:
        conn.close()
    return counts


def require_stores_or_controlling(identity: Identity = Depends(current_identity)) -> Identity:
    if identity.role not in ("stores_officer", "controlling_officer"):
        raise HTTPException(status_code=403, detail="only a stores or controlling officer may do this")
    return identity


@router.post("/analytics/refresh")
def refresh_analytics(_: Identity = Depends(require_stores_or_controlling)) -> dict:
    as_of = _latest_run_as_of(DEFAULT_DATA_DIR) or dt.date.today().isoformat()
    counts = _refresh_analytics(DEFAULT_DATA_DIR, as_of)
    return {"refreshed_at": dt.datetime.now(dt.UTC).isoformat(), "rows_by_table": counts}


def _last_node_ended_at(run_id: str) -> str | None:
    """A paused run has no `runs.ended_at` (core/workflow.py only sets it on
    done/failed). The automated portion is in fact finished - it's paused
    waiting on the officer - so fall back to the last completed node's
    timestamp (logged as a core/ gap in CONTRACT-GAPS.md, not a core/ edit)."""
    from core.db import get_connection as core_connection

    conn = core_connection()
    try:
        row = conn.execute(
            "SELECT ended_at FROM node_runs WHERE run_id = ? AND status = 'done' ORDER BY id DESC LIMIT 1",
            (run_id,),
        ).fetchone()
        return row["ended_at"] if row else None
    finally:
        conn.close()


def _latest_run_as_of(data_dir: str) -> str | None:
    for run in list_runs(limit=20):
        if run["params"].get("data_dir") == data_dir and run["params"].get("as_of"):
            return run["params"]["as_of"]
    return None


@router.get("/snapshot")
def get_snapshot(as_of: str | None = None, state: str | None = None) -> SnapshotOut:
    """as_of, source freshness/staleness (Board 3 S6.02) - drives the
    freshness card and the stale state (S05). `as_of` picks the point
    in time staleness is measured against; if not given, the latest
    run's own as_of is used, else the data directory's own
    `as_of.json`. Source freshness itself only exists where
    `extract_status.json` is present (the S2.19 staleness-test
    variants) - the main dataset has none, so `sources` is empty for
    it, matching `check_freshness()`'s own no-op policy there. `state`
    (S6.18) returns a fixed fixture instead of reading real data."""
    data_dir = DEFAULT_DATA_DIR
    if (fixture := _state_fixture(state, "snapshot")) is not None:
        return SnapshotOut(**fixture)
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
            display_name = SOURCE_METADATA.get(name, {}).get("name", name)
            sources.append(SourceFreshness(
                key=name, display_name=display_name, last_extract=info["last_extract"],
                rows=info.get("rows"), stale=age_hours > STALE_AFTER_HOURS,
            ))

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


@functools.lru_cache(maxsize=8)
def _cached_latest_po_vendor_by_pair(data_dir: str, ireps_mtime: float) -> dict:
    """`latest_po_vendor_by_pair()` parses all of `ireps_orders.csv`
    (thousands of rows) - too slow to redo on every /home request
    (S6.20: < 300ms). Cached per data_dir, keyed by the file's own
    mtime so a regenerated dataset invalidates it automatically."""
    return latest_po_vendor_by_pair(Path(data_dir))


def _lead_time_grew_vendor_count(data_dir: str, policy_rows: list[dict], items_by_pl: dict) -> int:
    """Distinct vendors whose latest real observed lead time (Purti,
    from closed POs) exceeds their own catalog mean_lead_time_days by
    more than LEAD_TIME_GREW_THRESHOLD - only meaningful for pairs
    where Purti actually found a real, vendor-specific lead time."""
    ireps_path = Path(data_dir) / "ireps_orders.csv"
    ireps_mtime = ireps_path.stat().st_mtime if ireps_path.exists() else 0.0
    vendor_by_pair = _cached_latest_po_vendor_by_pair(data_dir, ireps_mtime)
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
def get_home(state: str | None = None) -> HomeOut:
    """Four figures, "Decide first", "What changed this week", and
    exceptions by depot (Board 3 S6.03 · screen 01). `week_of`/
    `run_finished_at` come from the latest matching run; every other
    figure reads `sanchay_stock_policy`/`sanchay_proposal` directly -
    no forecasting happens in this request. The accuracy figure calls
    `get_accuracy(weeks=12)`, which only reads `sanchay_backtest`'s
    already-persisted rows (no forecasting either) - this gap was
    deferred in CONTRACT-GAPS.md until S6.13 built that persistence;
    it now has. `state` (S6.18) returns a fixed fixture instead - note
    s13 (run failed) is indistinguishable from s01/s02 (no run yet)
    under this schema, since HomeOut has no run-status field of its
    own (logged in CONTRACT-GAPS.md)."""
    data_dir = DEFAULT_DATA_DIR
    if (fixture := _state_fixture(state, "home")) is not None:
        return HomeOut(**fixture)
    as_of = _latest_run_as_of(data_dir)
    run_finished_at = None
    for run in list_runs(limit=20):
        if run["params"].get("data_dir") == data_dir and run["status"] in ("done", "paused"):
            run_finished_at = run.get("ended_at") or _last_node_ended_at(run["id"])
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
    held_by_depot: dict[str, int] = {}
    for _pl, depot_code in item_depot_rows:
        held_by_depot[depot_code] = held_by_depot.get(depot_code, 0) + 1

    sanchay_accuracy_pct_12w, aac_accuracy_pct_12w = _accuracy_summary(weeks=12)

    return HomeOut(
        week_of=as_of,
        sanchay_accuracy_pct_12w=sanchay_accuracy_pct_12w,
        aac_accuracy_pct_12w=aac_accuracy_pct_12w,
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
        exceptions_by_depot=[
            DepotCount(depot_code=d, count=c, items_held=held_by_depot.get(d, 0))
            for d, c in sorted(by_depot.items(), key=lambda kv: -kv[1])
        ],
    )


_TAB_FILTERS = {
    "all": lambda tags: True,
    "safety": lambda tags: "safety" in tags,
    "transfer_possible": lambda tags: "transfer possible" in tags,
    "waiting_on_order": lambda tags: "waiting on order" in tags,
}


@router.get("/exceptions")
def get_exceptions(
    workspace: str,
    tab: Literal["all", "safety", "transfer_possible", "waiting_on_order"] = "all",
    depot: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> ExceptionsOut:
    """Summary chips + rows below reorder point, sorted by days left
    (Board 3 S6.04 · screen 02). `why` is the first sourced reason
    already drafted for this pair's proposal (iMMS/UDM/Purti/IREPS) -
    not the richer pattern-specific narrative the mock screen shows,
    which would need new diagnostic rules this stage doesn't build
    (logged in DECISIONS.md)."""
    data_dir = DEFAULT_DATA_DIR
    as_of = _latest_run_as_of(data_dir)
    as_of_date = dt.date.fromisoformat(as_of) if as_of else None

    conn = get_connection()
    try:
        exceptions = [dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy WHERE is_exception = 1")]
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
        proposals_by_pair = {(r["pl_number"], r["depot_code"]): dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal")}
        next_month_by_key: dict[tuple[str, str], float] = {}
        for r in conn.execute("SELECT pl_number, depot_code, MIN(month) AS month, q50 FROM sanchay_forecast GROUP BY pl_number, depot_code"):
            next_month_by_key[(r["pl_number"], r["depot_code"])] = r["q50"]
        orders_by_key: dict[tuple[str, str], list[dict]] = {}
        for r in conn.execute("SELECT pl_number, depot_code, promised_on, qty FROM sanchay_orders WHERE status = 'open'"):
            orders_by_key.setdefault((r["pl_number"], r["depot_code"]), []).append(dict(r))
        reasons_by_proposal: dict[int, str] = {}
        for r in conn.execute("SELECT proposal_id, MIN(rowid) AS rid, text FROM sanchay_proposal_reason GROUP BY proposal_id"):
            reasons_by_proposal[r["proposal_id"]] = r["text"]
        non_exceptions = [dict(r) for r in conn.execute(
            "SELECT * FROM sanchay_stock_policy WHERE is_exception = 0 ORDER BY days_of_cover ASC LIMIT 3"
        )]
        items_checked = conn.execute("SELECT COUNT(*) AS n FROM sanchay_stock_policy").fetchone()["n"]
    finally:
        conn.close()

    summary = ExceptionsSummary(
        under_30_days=sum(1 for r in exceptions if "under 30 days" in (r["exception_tags"] or "")),
        safety=sum(1 for r in exceptions if "safety" in (r["exception_tags"] or "")),
        transfer_possible=sum(1 for r in exceptions if "transfer possible" in (r["exception_tags"] or "")),
        waiting_on_order=sum(1 for r in exceptions if "waiting on order" in (r["exception_tags"] or "")),
        low_confidence=sum(1 for r in exceptions if "low confidence" in (r["exception_tags"] or "")),
    )

    rows = []
    tab_filter = _TAB_FILTERS[tab]
    for row in exceptions:
        tags = (row["exception_tags"] or "").split(",")
        if not tab_filter(tags):
            continue
        if depot and row["depot_code"] != depot:
            continue

        key = (row["pl_number"], row["depot_code"])
        item = items_by_pl.get(row["pl_number"], {})
        proposal = proposals_by_pair.get(key)
        open_orders = sorted(orders_by_key.get(key, []), key=lambda o: o["promised_on"])
        open_order_date, open_order_status, late_days = None, "none", None
        if open_orders:
            earliest = open_orders[0]
            open_order_date = earliest["promised_on"]
            if as_of_date is not None:
                promised = dt.date.fromisoformat(earliest["promised_on"])
                if promised <= as_of_date:
                    open_order_status, late_days = "late", (as_of_date - promised).days
                else:
                    open_order_status = "on_time"

        rows.append(ExceptionRow(
            proposal_id=proposal["id"] if proposal else None,
            pl_number=row["pl_number"], description=item.get("description", ""), depot_code=row["depot_code"],
            days_left=row["days_of_cover"], on_hand=row["on_hand"], reorder_point=row["reorder_point"],
            forecast_next_month=next_month_by_key.get(key, 0.0),
            open_order_date=open_order_date, open_order_status=open_order_status, open_order_late_days=late_days,
            why=reasons_by_proposal.get(proposal["id"], "") if proposal else "",
            tags=[_TAG_LABELS.get(t, t) for t in tags if t],
        ))

    rows.sort(key=lambda r: r.days_left)
    total = len(rows)
    start = (page - 1) * page_size

    checked_at = None
    for run in list_runs(limit=20):
        if run["params"].get("data_dir") == data_dir and run.get("ended_at"):
            checked_at = run["ended_at"]
            break

    closest_to_reorder: list[ClosestToReorderRow] = []
    if total == 0:
        for r in non_exceptions:
            item = items_by_pl.get(r["pl_number"], {})
            days_until_reorder = (r["on_hand"] - r["reorder_point"]) / r["daily_rate"] if r["daily_rate"] else r["days_of_cover"]
            closest_to_reorder.append(ClosestToReorderRow(
                pl_number=r["pl_number"], description=item.get("description", ""), depot_code=r["depot_code"],
                days_of_cover=r["days_of_cover"], days_until_reorder=max(0.0, days_until_reorder),
            ))

    return ExceptionsOut(
        total=total, summary=summary, page=page, page_size=page_size, rows=rows[start:start + page_size],
        items_checked=items_checked, checked_at=checked_at, closest_to_reorder=closest_to_reorder,
    )


_ITEMS_SORT_FIELDS = {"pl_number", "depot_code", "pattern", "criticality", "safety_stock", "days_of_cover", "aac_proposed"}


@router.get("/items")
def get_items(
    workspace: str,
    q: str | None = None,
    depot: str | None = None,
    pattern: str | None = None,
    criticality: str | None = None,
    page: int = 1,
    page_size: int = 10,
    sort: str = "pl_number",
    state: str | None = None,
) -> ItemsOut:
    """Paged item/depot rows: forecast, AAC on record vs. proposed,
    safety stock, cover, confidence, and a 12-month sparkline of
    cleaned actuals (Board 3 S6.05 · screen 03). `q` matches a PL
    number with or without its internal space. `state` (S6.18) returns
    a fixed fixture instead of reading real data."""
    if (fixture := _state_fixture(state, "items")) is not None:
        return ItemsOut(**fixture)
    conn = get_connection()
    try:
        policy_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")]
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
        item_depot_rows = {(r["pl_number"], r["depot_code"]): dict(r) for r in conn.execute("SELECT * FROM sanchay_item_depot")}
        next_month_by_key: dict[tuple[str, str], float] = {}
        confidence_by_key: dict[tuple[str, str], str] = {}
        for r in conn.execute("SELECT pl_number, depot_code, MIN(month) AS month, q50, confidence_band FROM sanchay_forecast GROUP BY pl_number, depot_code"):
            key = (r["pl_number"], r["depot_code"])
            next_month_by_key[key] = r["q50"]
            confidence_by_key[key] = r["confidence_band"]

        # Filter/sort/page on plain dicts first - sparklines are the
        # expensive part (a full sanchay_demand_monthly scan), so only
        # fetch them for the page_size rows actually being returned,
        # not all 2,840 pairs (this endpoint must answer in < 300ms
        # even after a full run - S6.20).
        # PL numbers are matched with spaces stripped from both sides (so
        # "30102217" finds "3010 2217"); the description is a normal,
        # space-sensitive text search - stripping spaces from a multi-word
        # query like "wear plate" would turn it into "wearplate", which
        # never matches "Wear plate" (fixed: these were wrongly sharing
        # one stripped needle).
        needle_pl = q.replace(" ", "").lower() if q else None
        needle_text = q.lower() if q else None
        candidates = []
        for row in policy_rows:
            pl, dep = row["pl_number"], row["depot_code"]
            item = items_by_pl.get(pl, {})
            item_depot = item_depot_rows.get((pl, dep), {})

            if needle_pl and needle_pl not in pl.replace(" ", "").lower() and needle_text not in item.get("description", "").lower():
                continue
            if depot and dep != depot:
                continue
            if pattern and item_depot.get("pattern") != pattern:
                continue
            if criticality and item.get("criticality") != criticality:
                continue
            candidates.append((row, item, item_depot))

        reverse = sort.startswith("-")
        sort_key = sort.lstrip("-")
        if sort_key not in _ITEMS_SORT_FIELDS:
            raise HTTPException(status_code=422, detail=f"sort must be one of {sorted(_ITEMS_SORT_FIELDS)} (optionally prefixed with '-')")

        def _sort_value(entry):
            row, item, item_depot = entry
            if sort_key in ("safety_stock", "days_of_cover", "aac_proposed"):
                return row[sort_key]
            if sort_key == "pattern":
                return item_depot.get("pattern", "")
            if sort_key == "criticality":
                return item.get("criticality", "")
            if sort_key == "depot_code":
                return row["depot_code"]
            return row["pl_number"]

        candidates.sort(key=_sort_value, reverse=reverse)
        total = len(candidates)
        start = (page - 1) * page_size
        page_candidates = candidates[start:start + page_size]

        rows = []
        for row, item, item_depot in page_candidates:
            pl, dep = row["pl_number"], row["depot_code"]
            spark_rows = conn.execute(
                "SELECT qty_cleaned FROM sanchay_demand_monthly WHERE pl_number = ? AND depot_code = ? ORDER BY month DESC LIMIT 12",
                (pl, dep),
            ).fetchall()
            aac_on_record = item_depot.get("aac_on_record")
            aac_change_pct = (row["aac_proposed"] - aac_on_record) / aac_on_record if aac_on_record else None
            rows.append(ItemRow(
                pl_number=pl, description=item.get("description", ""), depot_code=dep,
                pattern=item_depot.get("pattern", ""), criticality=item.get("criticality", ""),
                forecast_next_month=next_month_by_key.get((pl, dep), 0.0),
                sparkline=[r["qty_cleaned"] for r in reversed(spark_rows)],
                aac_on_record=aac_on_record, proposed_aac=row["aac_proposed"], aac_change_pct=aac_change_pct,
                safety_stock=row["safety_stock"], days_of_cover=row["days_of_cover"],
                confidence_band=confidence_by_key.get((pl, dep), "High"),
            ))
    finally:
        conn.close()

    return ItemsOut(total=total, page=page, page_size=page_size, rows=rows)


@router.get("/items/{pl}/{depot}")
def get_item_detail(pl: str, depot: str, state: str | None = None) -> ItemDetailOut:
    """Header, 24 months of history, 12 months of forecast with range,
    cover, AAC with reasons, SHAP-derived drivers for Seasonal pairs,
    and a similar-item block for New pairs (Board 3 S6.06 · screen 04,
    state S07) - `forecast_new()` already stores its top analog's
    `(key, similarity)` in `sanchay_demand_stats.drivers_json` (reused
    for Seasonal's SHAP drivers too), so New's block reads the same
    column rather than needing its own. `state` (S6.18) returns a
    fixed fixture instead of reading real data."""
    if (fixture := _state_fixture(state, "item_detail")) is not None:
        return ItemDetailOut(**fixture)
    conn = get_connection()
    try:
        policy = conn.execute("SELECT * FROM sanchay_stock_policy WHERE pl_number = ? AND depot_code = ?", (pl, depot)).fetchone()
        if policy is None:
            raise HTTPException(status_code=404, detail=f"no stock policy for {pl}/{depot}")
        policy = dict(policy)
        item = dict(conn.execute("SELECT * FROM sanchay_items WHERE pl_number = ?", (pl,)).fetchone())
        item_depot = dict(conn.execute("SELECT * FROM sanchay_item_depot WHERE pl_number = ? AND depot_code = ?", (pl, depot)).fetchone())
        stats_row = conn.execute("SELECT * FROM sanchay_demand_stats WHERE pl_number = ? AND depot_code = ?", (pl, depot)).fetchone()
        history_rows = conn.execute(
            "SELECT month, qty_cleaned FROM sanchay_demand_monthly WHERE pl_number = ? AND depot_code = ? ORDER BY month DESC LIMIT 24",
            (pl, depot),
        ).fetchall()
        forecast_rows = conn.execute(
            "SELECT month, q10, q50, q90, model, confidence_band FROM sanchay_forecast WHERE pl_number = ? AND depot_code = ? ORDER BY month",
            (pl, depot),
        ).fetchall()
        open_orders = sorted(
            (dict(r) for r in conn.execute("SELECT promised_on, qty FROM sanchay_orders WHERE pl_number = ? AND depot_code = ? AND status = 'open'", (pl, depot))),
            key=lambda o: o["promised_on"],
        )
        proposal = conn.execute("SELECT id FROM sanchay_proposal WHERE pl_number = ? AND depot_code = ? ORDER BY id DESC LIMIT 1", (pl, depot)).fetchone()
        aac_reasons = []
        if proposal is not None:
            aac_reasons = [r["text"] for r in conn.execute("SELECT text FROM sanchay_proposal_reason WHERE proposal_id = ?", (proposal["id"],))]

        analog_item, analog_similarity, analog_history_rows = None, 0.0, []
        drivers = json.loads(stats_row["drivers_json"]) if stats_row and stats_row["drivers_json"] else {}
        if item_depot.get("pattern") == "New" and drivers:
            analog_key, analog_similarity = max(drivers.items(), key=lambda kv: kv[1])
            analog_pl, analog_depot = analog_key.split("|")
            analog_item_row = conn.execute("SELECT * FROM sanchay_items WHERE pl_number = ?", (analog_pl,)).fetchone()
            if analog_item_row is not None:
                analog_item = dict(analog_item_row)
                analog_item["depot_code"] = analog_depot
                analog_history_rows = conn.execute(
                    "SELECT month, qty_cleaned FROM sanchay_demand_monthly WHERE pl_number = ? AND depot_code = ? ORDER BY month DESC LIMIT 24",
                    (analog_pl, analog_depot),
                ).fetchall()
    finally:
        conn.close()

    as_of = _latest_run_as_of(DEFAULT_DATA_DIR)
    as_of_date = dt.date.fromisoformat(as_of) if as_of else None

    open_order_qty, open_order_date, open_order_status, late_days = None, None, "none", None
    if open_orders:
        earliest = open_orders[0]
        open_order_qty, open_order_date = earliest["qty"], earliest["promised_on"]
        if as_of_date is not None:
            promised = dt.date.fromisoformat(earliest["promised_on"])
            if promised <= as_of_date:
                open_order_status, late_days = "late", (as_of_date - promised).days
            else:
                open_order_status = "on_time"

    history = [SeriesPoint(month=r["month"], actual=r["qty_cleaned"]) for r in reversed(history_rows)]
    forecast = [SeriesPoint(month=r["month"], forecast=r["q50"], q10=r["q10"], q90=r["q90"]) for r in forecast_rows]
    next_point = forecast_rows[0] if forecast_rows else None

    aac_on_record = item_depot.get("aac_on_record")
    aac_change_pct = (policy["aac_proposed"] - aac_on_record) / aac_on_record if aac_on_record else None
    pair_accuracy = stats_row["pair_accuracy"] if stats_row else 1.0

    similar_item = None
    if analog_item is not None:
        similar_item = SimilarItemOut(
            pl_number=analog_item["pl_number"], description=analog_item.get("description", ""),
            similarity_pct=analog_similarity * 100,
            same_wagon_use=analog_item.get("wagon_use") == item.get("wagon_use"),
            same_family=analog_item.get("family") == item.get("family"),
            same_vendor_group=analog_item.get("vendor_group") == item.get("vendor_group"),
            reason=(
                f"{analog_item.get('description', '')} (PL {analog_item['pl_number']}) at the same depot. "
                "It will switch to this item's own history after six months of issues."
            ),
            history=[SeriesPoint(month=r["month"], actual=r["qty_cleaned"]) for r in reversed(analog_history_rows)],
        )

    confidence_band = next_point["confidence_band"] if next_point else "High"
    confidence_reasons: list[str] = []
    if confidence_band == "Low":
        nonzero = [h.actual for h in history if h.actual]
        confidence_reasons.append(f"Only {len(nonzero)} issues in {len(history)} months")
        if nonzero:
            confidence_reasons.append(f"Lot sizes vary from {min(nonzero):.0f} to {max(nonzero):.0f}")
        if item_depot.get("pattern") != "Seasonal":
            confidence_reasons.append("No link to season or schedule found")

    return ItemDetailOut(
        pl_number=pl, description=item.get("description", ""), depot_code=depot,
        criticality=item.get("criticality", ""), pattern=item_depot.get("pattern", ""),
        confidence_band=confidence_band, confidence_reasons=confidence_reasons,
        tags=[_TAG_LABELS.get(t, t) for t in (policy["exception_tags"] or "").split(",") if t],
        aac_on_record_monthly=(aac_on_record / 12) if aac_on_record else None,
        history=history, forecast=forecast,
        next_month_forecast=next_point["q50"] if next_point else 0.0,
        next_month_range_low=next_point["q10"] if next_point else 0.0,
        next_month_range_high=next_point["q90"] if next_point else 0.0,
        model=next_point["model"] if next_point else "",
        backtest_accuracy_pct=pair_accuracy * 100,
        on_hand=policy["on_hand"], reorder_point=policy["reorder_point"], safety_stock=policy["safety_stock"],
        days_of_cover=policy["days_of_cover"],
        aac_on_record=aac_on_record, proposed_aac=policy["aac_proposed"], aac_change_pct=aac_change_pct,
        aac_reasons=aac_reasons,
        open_order_qty=open_order_qty, open_order_date=open_order_date,
        open_order_status=open_order_status, open_order_late_days=late_days,
        drivers=drivers, similar_item=similar_item,
    )


@router.post("/items/{pl}/{depot}/reviewed")
def mark_reviewed(pl: str, depot: str, body: ReviewedRequest) -> dict:
    """Marks a low-confidence forecast as reviewed - the review itself
    *is* the audit event (Board 3 S6.07 · state S06); no separate
    "reviewed" flag is stored."""
    conn = get_connection()
    try:
        exists = conn.execute("SELECT 1 FROM sanchay_stock_policy WHERE pl_number = ? AND depot_code = ?", (pl, depot)).fetchone()
    finally:
        conn.close()
    if exists is None:
        raise HTTPException(status_code=404, detail=f"no stock policy for {pl}/{depot}")
    return write_audit(body.actor, "forecast_reviewed", "forecast", f"{pl}/{depot}", {})


def _depot_name(code: str) -> str:
    return f"Wagon depot {code[3:]}" if code.startswith("WD-") else code


def _proposal_rights(identity: Identity, proposal_depot: str) -> ProposalRightsOut:
    """Only the stores officer for the proposal's own depot may decide
    on it; anyone else (another depot's officer, admin, controlling
    officer, view-only) can view and comment but not decide (Board 3
    S6.17 · state S12)."""
    if identity.role == "stores_officer" and identity.depot == proposal_depot:
        return ProposalRightsOut(can_decide=True, can_comment=True, reason="you are the stores officer for this depot")
    return ProposalRightsOut(
        can_decide=False, can_comment=True, reason=f"only the stores officer for {_depot_name(proposal_depot)} can decide on this"
    )


def _proposal_row(conn, proposal_id: int) -> dict:
    row = conn.execute("SELECT * FROM sanchay_proposal WHERE id = ?", (proposal_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"no such proposal: {proposal_id}")
    return dict(row)


@router.get("/proposals")
def list_proposals(workspace: str, status: str | None = None, depot: str | None = None, page: int = 1, page_size: int = 20) -> ProposalsOut:
    """List + detail (Board 3 S6.08 · screen 05/list). `depot` is a plain
    filter, not a rights check - view rights are intentionally
    unrestricted (see _proposal_rights: anyone can view/comment, only
    the proposal's own stores officer can decide), so this accepts any
    depot regardless of the caller's X-Role/X-Depot."""
    conn = get_connection()
    try:
        items_by_pl = {r["pl_number"]: r["description"] for r in conn.execute("SELECT pl_number, description FROM sanchay_items")}
        query = "SELECT * FROM sanchay_proposal"
        conditions: list[str] = []
        params: list = []
        if status:
            conditions.append("status = ?")
            params.append(status)
        if depot:
            conditions.append("depot_code = ?")
            params.append(depot)
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY id DESC"
        rows = [dict(r) for r in conn.execute(query, params)]
    finally:
        conn.close()

    total = len(rows)
    start = (page - 1) * page_size
    page_rows = rows[start:start + page_size]
    return ProposalsOut(
        total=total, page=page, page_size=page_size,
        rows=[
            ProposalListRow(
                id=r["id"], pl_number=r["pl_number"], description=items_by_pl.get(r["pl_number"], ""),
                depot_code=r["depot_code"], status=r["status"], transfer_qty=r["transfer_qty"],
                transfer_from_depot=r["transfer_from_depot"], demand_qty=r["demand_qty"], created_at=r["created_at"],
                decided_by=r["decided_by"], decided_at=r["decided_at"],
            )
            for r in page_rows
        ],
    )


@router.get("/proposals/{proposal_id}")
def get_proposal(proposal_id: int, identity: Identity = Depends(current_identity), state: str | None = None) -> ProposalDetailOut:
    """`state` (S6.18) returns a fixed fixture instead of reading real
    data; `proposal_id` is ignored in that case. S10's `decided_at` is
    rewritten to 5 minutes ago regardless of what's on disk - the
    30-minute undo window (R-UI-S10.01) is measured against the real
    clock, so a calendar-fixed fixture timestamp would only ever show
    the "Undo" button on the day it was written."""
    if (fixture := _state_fixture(state, "proposal_detail")) is not None:
        if state == "s10" and fixture.get("decided_at"):
            fixture = {**fixture, "decided_at": (dt.datetime.now(dt.UTC) - dt.timedelta(minutes=5)).isoformat()}
        return ProposalDetailOut(**fixture)
    conn = get_connection()
    try:
        row = _proposal_row(conn, proposal_id)
        description = conn.execute("SELECT description FROM sanchay_items WHERE pl_number = ?", (row["pl_number"],)).fetchone()
        options = [dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal_option WHERE proposal_id = ?", (proposal_id,))]
        reasons = [dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal_reason WHERE proposal_id = ?", (proposal_id,))]
        comments = [dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal_comment WHERE proposal_id = ? ORDER BY created_at", (proposal_id,))]
    finally:
        conn.close()

    return ProposalDetailOut(
        id=row["id"], pl_number=row["pl_number"], description=description["description"] if description else "",
        depot_code=row["depot_code"], status=row["status"], created_at=row["created_at"],
        decided_by=row["decided_by"], decided_at=row["decided_at"], decision_reason=row["decision_reason"],
        transfer_qty=row["transfer_qty"], transfer_from_depot=row["transfer_from_depot"], demand_qty=row["demand_qty"],
        options=[ProposalOptionOut(label=o["label"], days_without_stock_low=o["days_without_stock_low"], days_without_stock_high=o["days_without_stock_high"], cost_now=o["cost_now"], wagons_held_up=o["wagons_held_up"], risk=o["risk"], recommended=bool(o["recommended"])) for o in options],
        reasons=[ProposalReasonOut(source=r["source"], text=r["text"], record_ref=r["record_ref"]) for r in reasons],
        comments=[ProposalCommentOut(author=c["author"], text=c["text"], created_at=c["created_at"]) for c in comments],
        rights=_proposal_rights(identity, row["depot_code"]),
    )


@router.post("/proposals/{proposal_id}/draft")
def save_draft(proposal_id: int, body: DraftRequest, identity: Identity = Depends(current_identity)) -> dict:
    """Decision-panel quantity fields save on blur (Board 2 H2), not
    only on approve/change/reject - same rights and pack-size checks
    as a real decision, but the proposal stays pending."""
    conn = get_connection()
    try:
        row = _proposal_row(conn, proposal_id)
        item = conn.execute("SELECT pack_size FROM sanchay_items WHERE pl_number = ?", (row["pl_number"],)).fetchone()
    finally:
        conn.close()
    pack_size = item["pack_size"] if item else 0

    if not _proposal_rights(identity, row["depot_code"]).can_decide:
        raise HTTPException(status_code=403, detail=f"only the stores officer for {row['depot_code']} can decide on this proposal")
    for qty, name in ((body.transfer_qty, "transfer_qty"), (body.demand_qty, "demand_qty")):
        if pack_size > 0 and qty % pack_size != 0:
            raise HTTPException(status_code=422, detail=f"{name} must be a multiple of the item's pack size ({pack_size})")

    return save_proposal_draft(proposal_id, body.actor, body.transfer_qty, body.demand_qty)


@router.post("/proposals/{proposal_id}/decide")
def decide(proposal_id: int, body: DecideRequest, identity: Identity = Depends(current_identity)) -> dict:
    """approve/change/reject (Board 3 S6.09): a reject must carry a
    reason; a quantity override ("change") must be a non-negative pack
    multiple of the item's own pack_size. Only the stores officer for
    the proposal's own depot may decide (Board 3 S6.17)."""
    conn = get_connection()
    try:
        row = _proposal_row(conn, proposal_id)
        item = conn.execute("SELECT pack_size FROM sanchay_items WHERE pl_number = ?", (row["pl_number"],)).fetchone()
    finally:
        conn.close()
    pack_size = item["pack_size"] if item else 0

    if not _proposal_rights(identity, row["depot_code"]).can_decide:
        raise HTTPException(status_code=403, detail=f"only the stores officer for {row['depot_code']} can decide on this proposal")
    if body.decision == "reject" and not body.reject_reason:
        raise HTTPException(status_code=422, detail="reject requires reject_reason")
    for qty, name in ((body.transfer_qty, "transfer_qty"), (body.demand_qty, "demand_qty")):
        if qty is not None and pack_size > 0 and qty % pack_size != 0:
            raise HTTPException(status_code=422, detail=f"{name} must be a multiple of the item's pack size ({pack_size})")

    reason = body.reject_reason if body.decision == "reject" else body.note
    return decide_proposal(proposal_id, body.decision, reason, body.actor, transfer_qty=body.transfer_qty, demand_qty=body.demand_qty)


@router.post("/proposals/{proposal_id}/undo")
def undo(proposal_id: int, body: UndoRequest) -> dict:
    """Only within 30 minutes, only by the same user (Board 3 S6.10)."""
    try:
        return undo_decision(proposal_id, body.actor)
    except (ValueError, PermissionError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/proposals/{proposal_id}/comments")
def comment(proposal_id: int, body: CommentRequest) -> dict:
    """A view-only user may comment without deciding (Board 3 S6.11)."""
    conn = get_connection()
    try:
        _proposal_row(conn, proposal_id)
    finally:
        conn.close()
    return add_comment(proposal_id, body.author, body.text)


@router.get("/depots")
def get_depots(workspace: str) -> DepotsOut:
    """12 cards (items held, median cover, below-reorder/surplus
    counts) + transfer opportunities from pending transfer proposals
    (Board 3 S6.12 · screen 06)."""
    conn = get_connection()
    try:
        depots = [dict(r) for r in conn.execute("SELECT code, name FROM sanchay_depots ORDER BY code")]
        policy_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")]
        items_held_by_depot: dict[str, int] = {}
        for r in conn.execute("SELECT depot_code, COUNT(*) AS n FROM sanchay_item_depot GROUP BY depot_code"):
            items_held_by_depot[r["depot_code"]] = r["n"]
        items_by_pl = {r["pl_number"]: r["description"] for r in conn.execute("SELECT pl_number, description FROM sanchay_items")}
        pending_transfers = [
            dict(r) for r in conn.execute(
                "SELECT * FROM sanchay_proposal WHERE status = 'pending' AND transfer_qty > 0 AND transfer_from_depot IS NOT NULL"
            )
        ]
    finally:
        conn.close()

    covers_by_depot: dict[str, list[float]] = {}
    below_reorder_by_depot: dict[str, int] = {}
    surplus_by_depot: dict[str, int] = {}
    for row in policy_rows:
        covers_by_depot.setdefault(row["depot_code"], []).append(row["days_of_cover"])
        if row["is_exception"]:
            below_reorder_by_depot[row["depot_code"]] = below_reorder_by_depot.get(row["depot_code"], 0) + 1
        if row["surplus_at_donor"] > 0:
            surplus_by_depot[row["depot_code"]] = surplus_by_depot.get(row["depot_code"], 0) + 1

    cards = [
        DepotCard(
            depot_code=d["code"], name=d["name"], items_held=items_held_by_depot.get(d["code"], 0),
            median_days_of_cover=statistics.median(covers_by_depot[d["code"]]) if covers_by_depot.get(d["code"]) else 0.0,
            below_reorder_count=below_reorder_by_depot.get(d["code"], 0), surplus_count=surplus_by_depot.get(d["code"], 0),
        )
        for d in depots
    ]

    rate_by_pair = {(r["pl_number"], r["depot_code"]): r["daily_rate"] for r in policy_rows}
    opportunities = []
    for p in pending_transfers:
        rate = rate_by_pair.get((p["pl_number"], p["depot_code"]))
        gained = p["transfer_qty"] / rate if rate else 0.0
        opportunities.append(TransferOpportunity(
            proposal_id=p["id"], pl_number=p["pl_number"], description=items_by_pl.get(p["pl_number"], ""),
            from_depot=p["transfer_from_depot"], to_depot=p["depot_code"], quantity=p["transfer_qty"],
            days_of_cover_gained=gained,
        ))

    return DepotsOut(cards=cards, transfer_opportunities=opportunities)


@functools.lru_cache(maxsize=8)
def _cached_accuracy_summary(weeks: int, latest_month: str | None) -> tuple[float, float]:
    """Just the two headline accuracy percentages `/home` shows -
    `get_accuracy()` also builds a per-row `misses` list (one Pydantic
    object per sanchay_backtest row in the window, ~10k rows at 12
    "weeks"/months) plus a monthly series and a by-pattern breakdown,
    none of which `/home` uses. Profiled at ~310ms of /home's ~340ms
    (cProfile, 20 calls) - building those unused Pydantic objects, not
    the WAPE math itself (that part alone still cost ~100ms, since it
    still reads every row in the window) - cached here, keyed on
    `latest_month` (cheap to check, invalidates whenever a new
    weekly/nightly run adds a month's backtest rows), same pattern as
    _cached_latest_po_vendor_by_pair below."""
    conn = get_connection()
    try:
        rows = [dict(r) for r in conn.execute("SELECT month, actual, forecast, aac_baseline FROM sanchay_backtest ORDER BY month")]
    finally:
        conn.close()
    months_present = sorted({r["month"] for r in rows})
    recent_months = set(months_present[-weeks:]) if weeks > 0 else set(months_present)
    rows = [r for r in rows if r["month"] in recent_months]
    if not rows:
        return 0.0, 0.0
    sanchay_acc = backtest_accuracy([r["actual"] for r in rows], [r["forecast"] for r in rows]) * 100
    aac_acc = backtest_accuracy([r["actual"] for r in rows], [r["aac_baseline"] for r in rows]) * 100
    return sanchay_acc, aac_acc


def _accuracy_summary(weeks: int) -> tuple[float, float]:
    conn = get_connection()
    try:
        latest_month = conn.execute("SELECT MAX(month) AS m FROM sanchay_backtest").fetchone()["m"]
    finally:
        conn.close()
    return _cached_accuracy_summary(weeks, latest_month)


@router.get("/accuracy")
def get_accuracy(weeks: int = 12) -> AccuracyOut:
    """Four figures, a weekly* series for Sanchay vs. the AAC method,
    largest misses, and accuracy by pattern (Board 3 S6.13 · screen
    08). *Reads from `sanchay_backtest`'s monthly rolling-origin
    backtest rows (persisted in `forecaster()` alongside pair_accuracy/
    drivers) - this build's native cadence is monthly, not weekly, so
    `weeks` selects the most recent N *months* of backtest history,
    not literal weeks (logged in DECISIONS.md)."""
    conn = get_connection()
    try:
        rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_backtest ORDER BY month")]
        items_by_pl = {r["pl_number"]: r["description"] for r in conn.execute("SELECT pl_number, description FROM sanchay_items")}
        pattern_by_key = {(r["pl_number"], r["depot_code"]): r["pattern"] for r in conn.execute("SELECT pl_number, depot_code, pattern FROM sanchay_item_depot")}
        confidence_by_key = {
            (r["pl_number"], r["depot_code"]): r["confidence_band"]
            for r in conn.execute("SELECT pl_number, depot_code, MIN(month) AS month, confidence_band FROM sanchay_forecast GROUP BY pl_number, depot_code")
        }
    finally:
        conn.close()

    months_present = sorted({r["month"] for r in rows})
    recent_months = set(months_present[-weeks:]) if weeks > 0 else set(months_present)
    rows = [r for r in rows if r["month"] in recent_months]

    scored_pairs = {(r["pl_number"], r["depot_code"]) for r in rows}
    pairs_scored = len(scored_pairs)
    low_confidence_count = sum(1 for key in scored_pairs if confidence_by_key.get(key) == "Low")
    total_actual = sum(r["actual"] for r in rows)
    bias_pct = (sum(r["forecast"] - r["actual"] for r in rows) / total_actual * 100) if total_actual else 0.0
    sanchay_acc = backtest_accuracy([r["actual"] for r in rows], [r["forecast"] for r in rows]) * 100 if rows else 0.0
    aac_acc = backtest_accuracy([r["actual"] for r in rows], [r["aac_baseline"] for r in rows]) * 100 if rows else 0.0

    by_month: dict[str, list[dict]] = {}
    for r in rows:
        by_month.setdefault(r["month"], []).append(r)
    series = [
        AccuracyWeekPoint(
            month=m,
            sanchay_accuracy_pct=backtest_accuracy([r["actual"] for r in g], [r["forecast"] for r in g]) * 100,
            aac_accuracy_pct=backtest_accuracy([r["actual"] for r in g], [r["aac_baseline"] for r in g]) * 100,
        )
        for m, g in sorted(by_month.items())
    ]

    misses = [
        AccuracyMiss(
            pl_number=r["pl_number"], description=items_by_pl.get(r["pl_number"], ""), depot_code=r["depot_code"],
            month=r["month"], actual=r["actual"], forecast=r["forecast"],
            abs_error_pct=abs(r["actual"] - r["forecast"]) / r["actual"] * 100,
        )
        for r in rows if r["actual"] > 0
    ]
    misses.sort(key=lambda m: -m.abs_error_pct)

    by_pattern_rows: dict[str, list[dict]] = {}
    for r in rows:
        pattern = pattern_by_key.get((r["pl_number"], r["depot_code"]), "")
        by_pattern_rows.setdefault(pattern, []).append(r)
    by_pattern = [
        PatternAccuracy(
            pattern=p,
            pairs_scored=len({(r["pl_number"], r["depot_code"]) for r in g}),
            accuracy_pct=backtest_accuracy([r["actual"] for r in g], [r["forecast"] for r in g]) * 100,
            aac_accuracy_pct=backtest_accuracy([r["actual"] for r in g], [r["aac_baseline"] for r in g]) * 100,
        )
        for p, g in sorted(by_pattern_rows.items())
    ]

    return AccuracyOut(
        weeks=weeks, sanchay_accuracy_pct=sanchay_acc, aac_accuracy_pct=aac_acc, pairs_scored=pairs_scored,
        bias_pct=bias_pct, low_confidence_count=low_confidence_count,
        series=series, largest_misses=misses[:10], by_pattern=by_pattern,
    )


CRITICALITY_LEVELS = ("safety", "vital", "essential", "desirable")


@router.get("/policy")
def get_policy() -> PolicyOut:
    """The live policy.json + its change history (Board 3 S6.14 ·
    screen 09). Change history reads the audit log directly - no
    separate change-log table."""
    policy = json.loads((Path(DEFAULT_DATA_DIR) / "policy.json").read_text())
    history = list_audit(entity_type="policy")
    return PolicyOut(policy=policy, change_history=history)


def _latest_draft(conn) -> dict | None:
    row = conn.execute("SELECT * FROM sanchay_policy_draft WHERE status = 'draft' ORDER BY id DESC LIMIT 1").fetchone()
    return dict(row) if row else None


@router.put("/policy/draft")
def save_policy_draft(body: PolicyDraftRequest) -> PolicyDraftOut:
    """Saves (or updates) the one open draft (Board 3 S6.14). A
    service level must be one of the 4 service levels this build's
    fixed z-score table supports (0.99/0.97/0.95/0.90) - there's no
    inverse-normal-CDF approximation here (Section 0.5 doesn't list
    scipy), so an arbitrary percentage can't be turned into a z-score
    (logged in CONTRACT-GAPS.md)."""
    for level in (body.service_level_by_criticality or {}).values():
        if level not in Z_BY_SERVICE_LEVEL:
            raise HTTPException(status_code=422, detail=f"unsupported service level {level} - must be one of {sorted(Z_BY_SERVICE_LEVEL)}")

    conn = get_connection()
    try:
        existing = _latest_draft(conn)
        service_levels = {**(json.loads(existing["service_level_json"]) if existing else {}), **(body.service_level_by_criticality or {})}
        max_covers = {**(json.loads(existing["max_cover_json"]) if existing else {}), **(body.max_cover_days_by_criticality or {})}
        now = dt.datetime.now(dt.UTC).isoformat()
        if existing:
            conn.execute(
                "UPDATE sanchay_policy_draft SET service_level_json = ?, max_cover_json = ? WHERE id = ?",
                (json.dumps(service_levels), json.dumps(max_covers), existing["id"]),
            )
            draft_id = existing["id"]
        else:
            cur = conn.execute(
                "INSERT INTO sanchay_policy_draft (service_level_json, max_cover_json, status, created_by, created_at) VALUES (?,?,?,?,?)",
                (json.dumps(service_levels), json.dumps(max_covers), "draft", body.actor, now),
            )
            draft_id = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    write_audit(body.actor, "policy_draft_saved", "policy", str(draft_id), {"service_level_by_criticality": service_levels, "max_cover_days_by_criticality": max_covers})
    return PolicyDraftOut(id=draft_id, status="draft", service_level_by_criticality=service_levels, max_cover_days_by_criticality=max_covers, created_at=now)


@router.post("/policy/draft/preview")
def preview_policy_draft(data_dir: str = DEFAULT_DATA_DIR) -> PolicyPreviewOut:
    """Re-derives safety_stock/reorder_point for every pair from
    already-stored stock_policy numbers (daily_rate, lead_time,
    sd_daily) under the draft's overrides - no forecasting, just
    replaying existing formulas with different inputs (Board 3 S6.14's
    "preview items changed and stock value")."""
    base_policy = json.loads((Path(data_dir) / "policy.json").read_text())
    conn = get_connection()
    try:
        draft = _latest_draft(conn)
        policy_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_stock_policy")]
        items_by_pl = {r["pl_number"]: dict(r) for r in conn.execute("SELECT * FROM sanchay_items")}
    finally:
        conn.close()
    if draft is None:
        raise HTTPException(status_code=404, detail="no open draft to preview")

    draft_policy = json.loads(json.dumps(base_policy))
    for level_name, value in json.loads(draft["service_level_json"]).items():
        draft_policy["service_level_by_criticality"][level_name]["value"] = value
    for level_name, value in json.loads(draft["max_cover_json"]).items():
        draft_policy["max_cover_days_by_criticality"][level_name]["value"] = value

    items_changed, newly_below, before_total, after_total, value_delta = 0, 0, 0.0, 0.0, 0.0
    for row in policy_rows:
        item = items_by_pl.get(row["pl_number"])
        if item is None:
            continue
        criticality = item["criticality"]
        before_total += row["safety_stock"]

        z = z_for_criticality(criticality, draft_policy)
        new_safety = safety_stock(z, row["lead_time_days"], row["sd_daily"], row["daily_rate"], row["sd_lead_time_days"])
        max_cover = max_cover_days_for_criticality(criticality, draft_policy)
        new_rop = reorder_point(row["daily_rate"], row["lead_time_days"], new_safety, max_cover)
        after_total += new_safety

        if abs(new_safety - row["safety_stock"]) > 1e-6 or abs(new_rop - row["reorder_point"]) > 1e-6:
            items_changed += 1
            value_delta += (new_safety - row["safety_stock"]) * item["unit_rate_rs"]
            if not row["is_exception"] and (row["on_hand"] + row["dues_on_time"]) <= new_rop:
                newly_below += 1

    pct_change = (after_total - before_total) / before_total if before_total else 0.0
    return PolicyPreviewOut(
        items_changed=items_changed, safety_stock_total_before=before_total, safety_stock_total_after=after_total,
        safety_stock_pct_change=pct_change, items_newly_below_reorder_point=newly_below, stock_value_delta_rs=value_delta,
    )


@router.post("/policy/draft/send")
def send_policy_draft(body: ReviewedRequest) -> dict:
    """Marks the open draft sent for approval (Board 3 S6.14). Writes
    an audit event; doesn't post to core's `inbox` table, since that
    table is scoped to a run's own consent gate (`run_id NOT NULL`)
    and this action isn't tied to any run - logged in
    CONTRACT-GAPS.md."""
    conn = get_connection()
    try:
        draft = _latest_draft(conn)
        if draft is None:
            raise HTTPException(status_code=404, detail="no open draft to send")
        now = dt.datetime.now(dt.UTC).isoformat()
        conn.execute("UPDATE sanchay_policy_draft SET status = 'sent', sent_at = ? WHERE id = ?", (now, draft["id"]))
        conn.commit()
    finally:
        conn.close()
    write_audit(body.actor, "policy_sent_for_approval", "policy", str(draft["id"]), {})
    return {"id": draft["id"], "status": "sent"}


SOURCE_METADATA = {
    "imms": {"name": "iMMS", "description": "Stock, AAC, receipts and issues", "method": "Database view", "file": "imms_issues.csv"},
    "udm": {"name": "UDM", "description": "Issues at the depot counter", "method": "File drop", "file": "udm_ledger.csv"},
    "ireps": {"name": "IREPS", "description": "Purchase orders and delivery dates", "method": "API", "file": "ireps_orders.csv"},
}

LINKED_TOOLS = [
    LinkedTool(name="Purti", description="Real lead time per vendor"),
    LinkedTool(name="Sankalp", description="Prices the options on a proposal"),
    LinkedTool(name="Bodham", description="Answers questions with the record attached"),
]


def _count_rows(path: Path) -> int:
    with path.open(newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1


@router.get("/sources")
def get_sources() -> SourcesOut:
    """Source cards, linked tools, and extract history (Board 3 S6.15
    · screen 10). Sanchay reads nightly extracts only - this never
    touches a live transaction table and writes nothing back (Board 3
    S1.XX). Row counts come only from `extract_status.json`/the audit
    log, never a live file scan: `imms_issues.csv` alone is ~1.2M rows,
    and this is a view endpoint (< 300ms, S6.20) - counting it live
    belongs in the explicit `test`/`extract` actions, not every page
    load."""
    data_path = Path(DEFAULT_DATA_DIR)
    status_path = data_path / "extract_status.json"
    status = json.loads(status_path.read_text()) if status_path.exists() else {}

    sources = []
    for key, meta in SOURCE_METADATA.items():
        file_path = data_path / meta["file"]
        connected = file_path.exists()
        info = status.get(key, {})
        sources.append(SourceCard(
            key=key, name=meta["name"], description=meta["description"], method=meta["method"],
            connected=connected, last_extract=info.get("last_extract"), rows_read=info.get("rows"),
        ))

    history_entries = list_audit(entity_type="source")
    extract_history = []
    for e in history_entries:
        payload = json.loads(e["payload_json"])
        extract_history.append(ExtractHistoryRow(
            ts=e["ts"], source=e["entity_id"], rows=payload.get("rows", 0),
            duration_sec=payload.get("duration_sec", 0.0), result=payload.get("result", ""),
            note=payload.get("note", ""),
        ))
    return SourcesOut(sources=sources, linked_tools=LINKED_TOOLS, extract_history=extract_history)


@router.post("/sources/{name}/test")
def test_source_connection(name: str, data_dir: str = DEFAULT_DATA_DIR, _: Identity = Depends(require_admin)) -> TestConnectionOut:
    """Only a local-file existence/readability check - there's no real
    external connection to test against in this build (database view/
    file drop/API are all simulated by local CSVs)."""
    if name not in SOURCE_METADATA:
        raise HTTPException(status_code=404, detail=f"unknown source: {name}")
    file_path = Path(data_dir) / SOURCE_METADATA[name]["file"]
    if not file_path.exists():
        return TestConnectionOut(source=name, ok=False, rows=None, detail=f"missing file: {file_path.name}")
    try:
        rows = _count_rows(file_path)
        return TestConnectionOut(source=name, ok=True, rows=rows, detail="file is readable")
    except OSError as exc:
        return TestConnectionOut(source=name, ok=False, rows=None, detail=str(exc))


@router.post("/sources/extract")
def extract_now(body: ExtractNowRequest, data_dir: str = DEFAULT_DATA_DIR, _: Identity = Depends(require_admin)) -> list[dict]:
    """Re-reads every source file and writes one audit event per
    source (Board 3 S6.15's "Run extract now") - no new history
    table; the audit log is the extract history `get_sources()` reads
    back. Never writes to `extract_status.json` or any source file:
    Sanchay "writes nothing back in phase 1" (screen 10's own "Read
    only" badge)."""
    data_path = Path(data_dir)
    results = []
    for key, meta in SOURCE_METADATA.items():
        file_path = data_path / meta["file"]
        start = time.monotonic()
        try:
            rows = _count_rows(file_path)
            result, note = "Done", ""
        except OSError as exc:
            rows, result, note = 0, "Failed", str(exc)
        duration_sec = time.monotonic() - start

        write_audit(body.actor, "source_extracted", "source", key, {"rows": rows, "duration_sec": duration_sec, "result": result, "note": note})
        results.append({"source": key, "rows": rows, "result": result})

    return results


FOLLOW_UP_QUESTIONS = [
    "Which depots can spare this item?",
    "How often has this vendor been late?",
    "What if issues stay at this level?",
]


@router.post("/ask")
def ask_bodham(body: AskRequest, state: str | None = None) -> AskOut:
    """Gathers figures/sources in code, then has the LLM phrase them -
    never the other way round (Board 3 S6.16 · S08). No answer without
    source records: a pair with no stock policy gets a 404, not a
    guess. Figures computed in code; the LLM prompt tells it to use
    only the given numbers, and `core.llm.call_llm`'s own deterministic
    fallback (no API key) echoes the same figures back plainly, so the
    product answers either way. `state` (S6.18) returns a fixed
    fixture instead."""
    if (fixture := _state_fixture(state, "ask")) is not None:
        return AskOut(**fixture)
    conn = get_connection()
    try:
        policy = conn.execute(
            "SELECT * FROM sanchay_stock_policy WHERE pl_number = ? AND depot_code = ?", (body.pl_number, body.depot_code)
        ).fetchone()
        if policy is None:
            raise HTTPException(status_code=404, detail=f"no records for {body.pl_number}/{body.depot_code}")
        policy = dict(policy)
        proposal = conn.execute(
            "SELECT id FROM sanchay_proposal WHERE pl_number = ? AND depot_code = ? ORDER BY id DESC LIMIT 1", (body.pl_number, body.depot_code)
        ).fetchone()
        reasons = []
        if proposal is not None:
            reasons = [dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal_reason WHERE proposal_id = ?", (proposal["id"],))]
    finally:
        conn.close()

    low, high = days_without_stock(policy["days_of_cover"], policy["lead_time_days"], policy["sd_lead_time_days"])
    figures = {
        "on_hand": policy["on_hand"], "days_of_cover": policy["days_of_cover"],
        "days_without_stock_low": low, "days_without_stock_high": high, "reorder_point": policy["reorder_point"],
    }
    sources = [AskSource(source=r["source"], text=r["text"]) for r in reasons] or [
        AskSource(source="iMMS", text=f"On-hand stock is {policy['on_hand']:.0f} units today, against a reorder point of {policy['reorder_point']:.0f}."),
    ]

    summary = (
        f"On hand is {figures['on_hand']:.0f} units, giving {figures['days_of_cover']:.0f} days of cover; "
        f"without any change, stock runs out in {low:.0f} to {high:.0f} days."
    )
    prompt = f"{summary}\nQuestion: {body.question}\nPhrase this plainly for a stores officer, using only the figures given - don't invent numbers."
    answer, used_llm = call_llm(prompt)

    return AskOut(
        answer=answer, used_llm=used_llm, figures=figures, sources=sources,
        follow_ups=FOLLOW_UP_QUESTIONS, proposal_id=proposal["id"] if proposal else None,
    )


# --- Analytics (docs/sanchay/analytics/DESIGN.md) ---

def _effective_depot(identity: Identity, depot: str | None) -> str | None:
    """B6 rights: a stores_officer with an X-Depot header is pinned to
    their own depot regardless of what `depot` they pass (matches the
    existing stores_officer + X-Depot pattern in _proposal_rights - no
    separate depot_officer role exists). controlling_officer/admin/
    view_only are unrestricted, same as every other analytics-adjacent
    read endpoint in this build."""
    if identity.role == "stores_officer" and identity.depot:
        return identity.depot
    return depot


def _items_lookup(conn) -> dict[str, dict]:
    return {r["pl_number"]: dict(r) for r in conn.execute("SELECT pl_number, description, family, criticality, unit_rate_rs FROM sanchay_items")}


def _item_matches(
    items_by_pl: dict, pl_number: str, depot_code: str, depot: str | None, family: str | None, criticality: str | None,
    q: str | None = None,
) -> bool:
    if depot and depot_code != depot:
        return False
    item = items_by_pl.get(pl_number, {})
    if family and item.get("family") != family:
        return False
    if criticality and item.get("criticality") != criticality:
        return False
    if q:
        # Same convention as /sanchay/items' own q: a PL number with or
        # without its internal space, or a substring of the description.
        needle_pl = q.replace(" ", "").lower()
        needle_text = q.lower()
        if needle_pl not in pl_number.replace(" ", "").lower() and needle_text not in item.get("description", "").lower():
            return False
    return True


def _sort_rows(rows: list, sort: str | None, dir: str, whitelist: set[str]) -> list:
    """Sort a page's row models (or plain dicts, pre-Pydantic) by one
    of its own field names, before pagination slices it - every
    analytics table's sort goes through this so the CSV export (which
    calls the same GET endpoint with page_size covering every row)
    sees identical ordering. `sort` must be a field on the row or this
    422s; rows are left in their existing (default) order when `sort`
    is omitted. Takes dicts too (not just built row models) so a table
    can validate/sort/paginate *before* paying to construct a Pydantic
    model for every row - movers was building all ~1,300 matches into
    MoverRow just to sort+slice to page_size, which is what pushed
    /analytics/consumption's p95 past 300ms (PERFCHECK.md)."""
    if sort is None:
        return rows
    if sort not in whitelist:
        raise HTTPException(status_code=422, detail=f"sort must be one of {sorted(whitelist)}")
    if dir not in ("asc", "desc"):
        raise HTTPException(status_code=422, detail="dir must be 'asc' or 'desc'")
    get = (lambda r: r[sort]) if rows and isinstance(rows[0], dict) else (lambda r: getattr(r, sort))
    return sorted(rows, key=lambda r: (get(r) is None, get(r)), reverse=dir == "desc")


_TOP_SURPLUS_SORT_FIELDS = {"pl_number", "description", "depot_code", "surplus_qty", "value", "needy_depot"}
_NON_MOVING_SORT_FIELDS = {"pl_number", "description", "depot_code", "months_since_last_issue", "value", "action"}


@router.get("/analytics/inventory")
def get_inventory_analytics(
    depot: str | None = None, family: str | None = None, criticality: str | None = None, q: str | None = None,
    months: int = 12, page: int = 1, page_size: int = 20,
    sort: str | None = None, dir: str = "asc",
    non_moving_sort: str | None = None, non_moving_dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> InventoryOut:
    """A1 - stock value, surplus/non-moving bands, top surplus and
    non-moving/slow-moving tables. Reads only sanchay_an_inventory and
    sanchay_an_month_end_stock (the rollup), never re-derives from CSVs."""
    depot = _effective_depot(identity, depot)
    where, params = ["1=1"], []
    if depot:
        where.append("m.depot_code = ?")
        params.append(depot)
    if family:
        where.append("i.family = ?")
        params.append(family)
    if criticality:
        where.append("i.criticality = ?")
        params.append(criticality)
    where_sql = " AND ".join(where)

    conn = get_connection()
    try:
        items_by_pl = _items_lookup(conn)
        inv_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_an_inventory")]
        inv_rows = [r for r in inv_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], depot, family, criticality, q)]

        by_month = {
            r["month"]: r["value"] for r in conn.execute(
                f"SELECT m.month AS month, SUM(m.on_hand * i.unit_rate_rs) AS value FROM sanchay_an_month_end_stock m "
                f"JOIN sanchay_items i ON i.pl_number = m.pl_number WHERE {where_sql} GROUP BY m.month", params,
            )
        }
        months_sorted = sorted(by_month)
        recent_12 = months_sorted[-12:]
        avg_stock_12mo = (sum(by_month[m] for m in recent_12) / len(recent_12)) if recent_12 else 0.0

        consumption_12mo = 0.0
        if recent_12:
            where_d, params_d = ["1=1"], []
            if depot:
                where_d.append("d.depot_code = ?")
                params_d.append(depot)
            if family:
                where_d.append("i.family = ?")
                params_d.append(family)
            if criticality:
                where_d.append("i.criticality = ?")
                params_d.append(criticality)
            month_in = ",".join("?" * len(recent_12))
            row = conn.execute(
                f"SELECT SUM(d.qty_cleaned * i.unit_rate_rs) AS value FROM sanchay_demand_monthly d "
                f"JOIN sanchay_items i ON i.pl_number = d.pl_number WHERE d.month IN ({month_in}) AND {' AND '.join(where_d)}",
                recent_12 + params_d,
            ).fetchone()
            consumption_12mo = row["value"] or 0.0
        stock_turns = (consumption_12mo / avg_stock_12mo) if avg_stock_12mo else 0.0

        window_months = months_sorted[-months:]
        stock_value_by_month = [InventoryMonthPoint(month=m, value=by_month[m]) for m in window_months]

        latest_month = months_sorted[-1] if months_sorted else None
        stock_value_by_depot = []
        if latest_month:
            rows = conn.execute(
                f"SELECT m.depot_code AS depot_code, i.criticality AS criticality, SUM(m.on_hand * i.unit_rate_rs) AS value "
                f"FROM sanchay_an_month_end_stock m JOIN sanchay_items i ON i.pl_number = m.pl_number "
                f"WHERE m.month = ? AND {where_sql} GROUP BY m.depot_code, i.criticality", [latest_month] + params,
            )
            stock_value_by_depot = [InventoryDepotCritPoint(depot_code=r["depot_code"], criticality=r["criticality"], value=r["value"]) for r in rows]
    finally:
        conn.close()

    stock_value = sum(r["stock_value"] for r in inv_rows)
    surplus_value = sum(r["surplus_value"] for r in inv_rows)
    non_moving_value = sum(r["non_moving_value"] for r in inv_rows)

    bands = InventoryBands(
        healthy=sum(1 for r in inv_rows if r["band"] == "healthy"),
        at_risk=sum(1 for r in inv_rows if r["band"] == "at_risk"),
        surplus=sum(1 for r in inv_rows if r["band"] == "surplus"),
        non_moving=sum(1 for r in inv_rows if r["band"] == "non_moving"),
    )

    surplus_rows_full = [
        SurplusRow(
            pl_number=r["pl_number"], description=items_by_pl.get(r["pl_number"], {}).get("description", ""),
            depot_code=r["depot_code"],
            surplus_qty=(r["surplus_value"] / items_by_pl[r["pl_number"]]["unit_rate_rs"]) if items_by_pl.get(r["pl_number"], {}).get("unit_rate_rs") else 0.0,
            value=r["surplus_value"], needy_depot=r["needy_depot"],
        )
        for r in inv_rows if r["surplus_value"] > 0
    ]
    surplus_rows_full.sort(key=lambda r: -r.value)
    surplus_rows_full = _sort_rows(surplus_rows_full, sort, dir, _TOP_SURPLUS_SORT_FIELDS)
    surplus_total = len(surplus_rows_full)
    start = (page - 1) * page_size
    top_surplus = TopSurplusOut(total=surplus_total, page=page, page_size=page_size, rows=surplus_rows_full[start:start + page_size])

    slow_max = policy_analytics_thresholds()["slow_moving_max_months_with_issues"]["value"]
    non_moving_rows_full = [
        NonMovingRow(
            pl_number=r["pl_number"], description=items_by_pl.get(r["pl_number"], {}).get("description", ""),
            depot_code=r["depot_code"], months_since_last_issue=r["months_since_last_issue"], value=r["non_moving_value"] or 0.0,
            action="Transfer" if r["needy_depot"] else "Review for disposal",
        )
        for r in inv_rows if r["band"] == "non_moving" or (0 < r["issue_months_12mo"] <= slow_max)
    ]
    non_moving_rows_full.sort(key=lambda r: -(r.months_since_last_issue or 0))
    non_moving_rows_full = _sort_rows(non_moving_rows_full, non_moving_sort, non_moving_dir, _NON_MOVING_SORT_FIELDS)
    non_moving_total = len(non_moving_rows_full)
    non_moving = NonMovingOut(total=non_moving_total, page=page, page_size=page_size, rows=non_moving_rows_full[start:start + page_size])

    return InventoryOut(
        stock_value=stock_value, stock_turns=stock_turns, surplus_value=surplus_value, non_moving_value=non_moving_value,
        stock_value_by_month=stock_value_by_month, stock_value_by_depot=stock_value_by_depot, bands=bands,
        top_surplus=top_surplus, non_moving=non_moving,
    )


def policy_analytics_thresholds() -> dict:
    return json.loads((Path(DEFAULT_DATA_DIR) / "policy.json").read_text())["analytics_thresholds"]


_CONTROL_GUIDE = {
    "AV": "weekly, tight", "AE": "weekly, tight", "AD": "every two weeks, tight",
    "BV": "weekly, tight", "BE": "every two weeks, moderate", "BD": "monthly, moderate",
    "CV": "every two weeks, moderate", "CE": "monthly, loose", "CD": "monthly, loose",
}


_ABC_VED_TABLE_SORT_FIELDS = {
    "pl_number", "description", "family", "abc_class", "ved_class", "annual_value", "service_level", "review_period", "stock_value",
}


@router.get("/analytics/abc-ved")
def get_abc_ved_analytics(
    depot: str | None = None, family: str | None = None, criticality: str | None = None, q: str | None = None,
    months: int = 12, cell: str | None = None, page: int = 1, page_size: int = 20, sort: str | None = None, dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> AbcVedOut:
    """A2 - the ABC x VED matrix, stat cards and the item table. ABC/VED
    classes are item-level (sanchay_an_abc_ved, DESIGN.md's open question
    #1); `depot` narrows to items actually stocked there and narrows the
    stock-value column, not the classification itself."""
    depot = _effective_depot(identity, depot)
    conn = get_connection()
    try:
        items_by_pl = _items_lookup(conn)
        abc_rows = [dict(r) for r in conn.execute("SELECT * FROM sanchay_an_abc_ved")]
        depots_by_pl: dict[str, set[str]] = {}
        for r in conn.execute("SELECT pl_number, depot_code FROM sanchay_item_depot"):
            depots_by_pl.setdefault(r["pl_number"], set()).add(r["depot_code"])
        stock_value_by_pair = {(r["pl_number"], r["depot_code"]): r["on_hand"] for r in conn.execute("SELECT pl_number, depot_code, on_hand FROM sanchay_stock_policy")}
        policy = json.loads((Path(DEFAULT_DATA_DIR) / "policy.json").read_text())
    finally:
        conn.close()

    def matches(r):
        item = items_by_pl.get(r["pl_number"], {})
        if family and item.get("family") != family:
            return False
        if criticality and item.get("criticality") != criticality:
            return False
        if depot and depot not in depots_by_pl.get(r["pl_number"], set()):
            return False
        if q:
            needle_pl = q.replace(" ", "").lower()
            needle_text = q.lower()
            if needle_pl not in r["pl_number"].replace(" ", "").lower() and needle_text not in item.get("description", "").lower():
                return False
        return True

    abc_rows = [r for r in abc_rows if matches(r)]

    matrix_counts: dict[tuple[str, str], list] = {}
    for r in abc_rows:
        key = (r["abc_class"], r["ved_class"])
        agg = matrix_counts.setdefault(key, [0, 0.0])
        agg[0] += 1
        agg[1] += r["annual_value"]
    matrix = [AbcVedCell(abc=a, ved=v, count=c, value=val) for (a, v), (c, val) in sorted(matrix_counts.items())]

    def stat_card(predicate) -> AbcVedStatCard:
        matching = [r for r in abc_rows if predicate(r)]
        return AbcVedStatCard(count=len(matching), value=sum(r["annual_value"] for r in matching))

    stat_cards = AbcVedStatCards(
        a_items=stat_card(lambda r: r["abc_class"] == "A"),
        v_items=stat_card(lambda r: r["ved_class"] == "V"),
        av_items=stat_card(lambda r: r["abc_class"] == "A" and r["ved_class"] == "V"),
        cd_items=stat_card(lambda r: r["abc_class"] == "C" and r["ved_class"] == "D"),
    )

    if cell:
        abc_rows = [r for r in abc_rows if f"{r['abc_class']}{r['ved_class']}" == cell]

    def row_stock_value(pl_number: str) -> float:
        unit_rate = items_by_pl.get(pl_number, {}).get("unit_rate_rs", 0.0)
        pairs = [(pl_number, depot)] if depot else [(pl_number, d) for d in depots_by_pl.get(pl_number, set())]
        return sum(stock_value_by_pair.get(p, 0.0) for p in pairs) * unit_rate

    table_rows_full = []
    for r in abc_rows:
        item = items_by_pl.get(r["pl_number"], {})
        table_rows_full.append(AbcVedRow(
            pl_number=r["pl_number"], description=item.get("description", ""), family=item.get("family", ""),
            abc_class=r["abc_class"], ved_class=r["ved_class"], annual_value=r["annual_value"],
            service_level=policy["service_level_by_criticality"].get(item.get("criticality", ""), {}).get("value"),
            review_period=policy["review_period_by_criticality"].get(item.get("criticality", ""), {}).get("value"),
            stock_value=row_stock_value(r["pl_number"]),
        ))
    table_rows_full.sort(key=lambda r: -r.annual_value)
    table_rows_full = _sort_rows(table_rows_full, sort, dir, _ABC_VED_TABLE_SORT_FIELDS)
    total = len(table_rows_full)
    start = (page - 1) * page_size

    return AbcVedOut(
        matrix=matrix, stat_cards=stat_cards, control_guide=_CONTROL_GUIDE,
        table=AbcVedTableOut(total=total, page=page, page_size=page_size, rows=table_rows_full[start:start + page_size]),
    )


_MOVERS_SORT_FIELDS = {"pl_number", "description", "depot_code", "last_6mo", "prior_6mo", "change_pct"}
_LEVEL_SHIFT_SORT_FIELDS = {"pl_number", "description", "depot_code", "shift_pct", "note"}


@router.get("/analytics/consumption")
def get_consumption_analytics(
    depot: str | None = None, family: str | None = None, criticality: str | None = None,
    q: str | None = None,
    months: int = 12, page: int = 1, page_size: int = 20, sort: str | None = None, dir: str = "asc",
    level_shift_sort: str | None = None, level_shift_dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> ConsumptionOut:
    """A3 - monthly issues by family, seasonality, fleet-normalised
    issues by depot, biggest movers and level shifts. The line/heatmap
    sections read the family-level rollup (sanchay_an_consumption);
    movers/level-shifts read sanchay_demand_monthly/sanchay_profile
    directly, per DESIGN.md (cheap enough at this scale)."""
    depot = _effective_depot(identity, depot)
    mover_cut = policy_analytics_thresholds()["mover_change_pct"]["value"]

    conn = get_connection()
    try:
        items_by_pl = _items_lookup(conn)
        depot_key = depot or None
        rows = [
            dict(r) for r in conn.execute(
                "SELECT * FROM sanchay_an_consumption WHERE depot_code IS ? AND (? IS NULL OR family = ?)",
                (depot_key, family, family),
            )
        ]
        if criticality:
            fam_with_crit = {r["family"] for r in items_by_pl.values() if r["criticality"] == criticality}
            rows = [r for r in rows if r["family"] in fam_with_crit]

        months_sorted = sorted({r["month"] for r in rows})
        recent_12, prior_12 = months_sorted[-12:], months_sorted[-24:-12]

        # issues_value_12mo/growth_pct need item-level criticality
        # filtering, which the family-level rollup rows above can't do
        # (a family with any matching-criticality item would otherwise
        # pass through unfiltered, making the filter a near no-op) -
        # read sanchay_demand_monthly directly instead, same as movers/
        # level-shifts below.
        def _consumption_value(month_list: list[str]) -> float:
            if not month_list:
                return 0.0
            placeholders = ",".join("?" * len(month_list))
            row = conn.execute(
                f"SELECT SUM(d.qty_cleaned * i.unit_rate_rs) AS v FROM sanchay_demand_monthly d "
                f"JOIN sanchay_items i ON i.pl_number = d.pl_number "
                f"WHERE d.month IN ({placeholders}) AND (? IS NULL OR d.depot_code = ?) "
                f"AND (? IS NULL OR i.family = ?) AND (? IS NULL OR i.criticality = ?)",
                [*month_list, depot, depot, family, family, criticality, criticality],
            ).fetchone()
            return row["v"] or 0.0

        issues_value_12mo = _consumption_value(recent_12)
        prior_value_12mo = _consumption_value(prior_12)
        growth_pct = ((issues_value_12mo - prior_value_12mo) / prior_value_12mo) if prior_value_12mo else 0.0

        window_months = months_sorted[-months:]
        by_family_month = [FamilyMonthPoint(family=r["family"], month=r["month"], qty=r["qty"]) for r in rows if r["month"] in window_months]

        # U1: "Families at a glance" - one row per family, independent
        # of the `months` filter above (always a 12-vs-prior-12 window,
        # same convention as issues_value_12mo/growth_pct), so switching
        # Period doesn't change what this table means.
        recent_12_set, prior_12_set = set(recent_12), set(prior_12)
        rows_by_family: dict[str, list[dict]] = {}
        for r in rows:
            rows_by_family.setdefault(r["family"], []).append(r)
        total_recent = sum(r["qty"] for r in rows if r["month"] in recent_12_set) or 1.0
        families_summary = []
        for family_name, family_rows in sorted(rows_by_family.items()):
            recent_rows = [r for r in family_rows if r["month"] in recent_12_set]
            recent_sum = sum(r["qty"] for r in recent_rows)
            prior_sum = sum(r["qty"] for r in family_rows if r["month"] in prior_12_set)
            change = ((recent_sum - prior_sum) / prior_sum) if prior_sum else (1.0 if recent_sum > 0 else 0.0)
            peak = max(recent_rows, key=lambda r: r["qty"], default=None)
            sparkline = [next((r["qty"] for r in recent_rows if r["month"] == m), 0.0) for m in recent_12]
            families_summary.append(FamilySummaryRow(
                family=family_name, issues_12mo=recent_sum, share_pct=recent_sum / total_recent,
                change_pct=change, peak_month=peak["month"] if peak else None, sparkline=sparkline,
            ))

        by_family_overall: dict[str, list[float]] = {}
        for r in rows:
            by_family_overall.setdefault(r["family"], []).append(r["qty"])
        seasonality = []
        for family_name, qtys in by_family_overall.items():
            overall_avg = sum(qtys) / len(qtys) if qtys else 0.0
            by_cal_month: dict[int, list[float]] = {}
            for r in rows:
                if r["family"] == family_name:
                    by_cal_month.setdefault(int(r["month"][5:7]), []).append(r["qty"])
            for cal_month, vals in sorted(by_cal_month.items()):
                avg_val = sum(vals) / len(vals)
                seasonality.append(SeasonalityPoint(family=family_name, calendar_month=cal_month, index=(avg_val / overall_avg) if overall_avg else 0.0))

        pattern_rows = conn.execute(
            "SELECT p.pattern_label AS pattern, COUNT(*) AS n FROM sanchay_profile p "
            "JOIN sanchay_items i ON i.pl_number = p.pl_number "
            "WHERE (? IS NULL OR p.depot_code = ?) AND (? IS NULL OR i.family = ?) AND (? IS NULL OR i.criticality = ?) "
            "GROUP BY p.pattern_label",
            (depot, depot, family, family, criticality, criticality),
        )
        pattern_counts = PatternCounts(**{r["pattern"]: r["n"] for r in pattern_rows if r["pattern"] in ("Seasonal", "Lumpy", "Steady", "New")})

        depot_rows = [
            dict(r) for r in conn.execute(
                "SELECT * FROM sanchay_an_consumption WHERE depot_code IS NOT NULL AND (? IS NULL OR depot_code = ?) AND (? IS NULL OR family = ?)",
                (depot, depot, family, family),
            )
        ]
        latest_month = max((r["month"] for r in depot_rows), default=None)
        wagons_by_depot_month = {(r["depot_code"], r["month"]): r["wagons_based"] for r in conn.execute("SELECT depot_code, month, wagons_based FROM sanchay_an_fleet_holdings")}
        qty_by_depot: dict[str, float] = {}
        for r in depot_rows:
            if r["month"] == latest_month:
                qty_by_depot[r["depot_code"]] = qty_by_depot.get(r["depot_code"], 0.0) + r["qty"]
        issues_per_100_wagons = []
        for depot_code, qty in sorted(qty_by_depot.items()):
            wagons = wagons_by_depot_month.get((depot_code, latest_month), 0)
            issues_per_100_wagons.append(WagonsPoint(depot_code=depot_code, value=(qty / wagons * 100) if wagons else 0.0))

        pair_rows = [
            dict(r) for r in conn.execute(
                "SELECT d.pl_number AS pl_number, d.depot_code AS depot_code, d.month AS month, d.qty_cleaned AS qty "
                "FROM sanchay_demand_monthly d JOIN sanchay_items i ON i.pl_number = d.pl_number "
                "WHERE (? IS NULL OR d.depot_code = ?) AND (? IS NULL OR i.family = ?) AND (? IS NULL OR i.criticality = ?)",
                (depot, depot, family, family, criticality, criticality),
            )
        ]
        level_shift_rows = [
            dict(r) for r in conn.execute(
                "SELECT p.pl_number AS pl_number, p.depot_code AS depot_code, p.level_shift_pct AS shift_pct, p.level_shift_note AS note "
                "FROM sanchay_profile p JOIN sanchay_items i ON i.pl_number = p.pl_number "
                "WHERE p.level_shift_detected = 1 AND (? IS NULL OR p.depot_code = ?) AND (? IS NULL OR i.family = ?) AND (? IS NULL OR i.criticality = ?)",
                (depot, depot, family, family, criticality, criticality),
            )
        ]
    finally:
        conn.close()

    if q:
        level_shift_rows = [r for r in level_shift_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], None, None, None, q)]
    for r in level_shift_rows:
        r["description"] = items_by_pl.get(r["pl_number"], {}).get("description", "")
    level_shift_rows = _sort_rows(level_shift_rows, level_shift_sort, level_shift_dir, _LEVEL_SHIFT_SORT_FIELDS)

    by_pair: dict[tuple[str, str], list] = {}
    for r in pair_rows:
        by_pair.setdefault((r["pl_number"], r["depot_code"]), []).append(r)
    movers = []
    for (pl_number, depot_code), pair in by_pair.items():
        pair_months = sorted({r["month"] for r in pair})
        # Sets, not the list slices themselves - membership-testing
        # against a 6-element list for every one of a pair's ~36
        # months, across ~2,840 pairs, was real measured cost
        # (PERFCHECK.md: consumption's p95 was failing the 300ms gate).
        last6_months, prior6_months = set(pair_months[-6:]), set(pair_months[-12:-6])
        last6 = sum(r["qty"] for r in pair if r["month"] in last6_months)
        prior6 = sum(r["qty"] for r in pair if r["month"] in prior6_months)
        change_pct = ((last6 - prior6) / prior6) if prior6 else (1.0 if last6 > 0 else 0.0)
        if abs(change_pct) >= mover_cut:
            movers.append({
                "pl_number": pl_number, "description": items_by_pl.get(pl_number, {}).get("description", ""),
                "depot_code": depot_code, "last_6mo": last6, "prior_6mo": prior6, "change_pct": change_pct,
            })
    if q:
        needle_pl = q.replace(" ", "").lower()
        needle_text = q.lower()
        movers = [m for m in movers if needle_pl in m["pl_number"].replace(" ", "").lower() or needle_text in m["description"].lower()]
    movers.sort(key=lambda m: -abs(m["change_pct"]))
    # Sort/paginate the plain dicts first, then build MoverRow only for
    # the page_size rows actually returned - building a MoverRow for
    # every match (often 1,000+) just to slice it down was the real
    # cost here, not the dict-building loop above.
    movers = _sort_rows(movers, sort, dir, _MOVERS_SORT_FIELDS)
    start = (page - 1) * page_size
    movers_rows = [MoverRow(**m) for m in movers[start:start + page_size]]

    level_shift_table = [
        LevelShiftRow(pl_number=r["pl_number"], description=r["description"], depot_code=r["depot_code"], shift_pct=r["shift_pct"] or 0.0, note=r["note"] or "")
        for r in level_shift_rows[start:start + page_size]
    ]

    return ConsumptionOut(
        issues_value_12mo=issues_value_12mo, growth_pct=growth_pct, pattern_counts=pattern_counts,
        by_family_month=by_family_month, seasonality=seasonality, issues_per_100_wagons=issues_per_100_wagons,
        families_summary=families_summary,
        movers=MoversOut(total=len(movers), page=page, page_size=page_size, rows=movers_rows),
        level_shifts=LevelShiftsOut(total=len(level_shift_rows), page=page, page_size=page_size, rows=level_shift_table),
    )


_SCORECARD_SORT_FIELDS = {
    "vendor_name", "vendor_group", "orders_count", "value", "delivered_within_window_pct", "avg_delay_days", "real_lt_vs_promised", "band", "trend_pct",
}
_SINGLE_SOURCE_SORT_FIELDS = {"pl_number", "description", "vendor_group", "vendor_name"}


@router.get("/analytics/vendors")
def get_vendors_analytics(
    depot: str | None = None, family: str | None = None, criticality: str | None = None, q: str | None = None,
    months: int = 12, page: int = 1, page_size: int = 20, sort: str | None = None, dir: str = "asc",
    single_source_sort: str | None = None, single_source_dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> VendorsOut:
    """A4 - on-time/delay/real-lead-time stat cards, the vendor
    scorecard, promised-vs-actual scatter, on-time-by-quarter and
    single-source items. Reads sanchay_orders/sanchay_an_receipts
    directly (order-level, ~9.6K rows - DESIGN.md's own note that this
    is cheap enough per request without a further rollup), not the
    vendor rollup table, so depot/family/criticality can filter which
    orders count."""
    depot = _effective_depot(identity, depot)
    thresholds = policy_analytics_thresholds()
    good_max_days, poor_min_days = thresholds["vendor_band_avg_delay_days"]["value"]
    on_time_window_days = thresholds["vendor_on_time_window_days"]["value"]

    conn = get_connection()
    try:
        items_by_pl = _items_lookup(conn)
        vendor_groups = {r["name"]: r["vendor_group"] for r in conn.execute("SELECT name, vendor_group FROM sanchay_vendors")}
        mean_lead_time_by_vendor = {r["name"]: r["mean_lead_time_days"] for r in conn.execute("SELECT name, mean_lead_time_days FROM sanchay_vendors")}
        unreliable_vendors = {r["name"] for r in conn.execute("SELECT name FROM sanchay_vendors WHERE unreliable = 1")}
        last_receipt_by_po = {r["po_no"]: r["last_received"] for r in conn.execute("SELECT po_no, MAX(received_on) AS last_received FROM sanchay_an_receipts GROUP BY po_no")}
        order_rows = [
            dict(r) for r in conn.execute(
                "SELECT o.po_no, o.pl_number, o.depot_code, o.vendor_name, o.qty, o.ordered_on, o.promised_on "
                "FROM sanchay_orders o JOIN sanchay_items i ON i.pl_number = o.pl_number "
                "WHERE (? IS NULL OR o.depot_code = ?) AND (? IS NULL OR i.family = ?) AND (? IS NULL OR i.criticality = ?)",
                (depot, depot, family, family, criticality, criticality),
            )
        ]
    finally:
        conn.close()

    if q:
        order_rows = [r for r in order_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], None, None, None, q)]

    by_vendor: dict[str, dict] = {}
    all_delays, all_real_lts = [], []
    unreliable_order_count = 0
    for o in order_rows:
        v = by_vendor.setdefault(o["vendor_name"], {"orders": 0, "value": 0.0, "delays": [], "real_lts": [], "monthly": {}})
        v["orders"] += 1
        v["value"] += o["qty"] * items_by_pl.get(o["pl_number"], {}).get("unit_rate_rs", 0.0)
        if o["vendor_name"] in unreliable_vendors:
            unreliable_order_count += 1
        last_received = last_receipt_by_po.get(o["po_no"])
        if last_received is None:
            continue
        delay_days = (dt.date.fromisoformat(last_received) - dt.date.fromisoformat(o["promised_on"])).days
        real_lt = (dt.date.fromisoformat(last_received) - dt.date.fromisoformat(o["ordered_on"])).days
        v["delays"].append(delay_days)
        v["real_lts"].append(real_lt)
        all_delays.append(delay_days)
        all_real_lts.append(real_lt)
        v["monthly"].setdefault(o["ordered_on"][:7], []).append(delay_days <= on_time_window_days)

    # F0.2: "on-time vs promised_on" (delay <= 0) is near-zero for every
    # vendor by construction (CONTRACT-GAPS.md) - the headline instead
    # reads "delivered within <window> days of promise", a threshold
    # settable in policy.json, which does differentiate vendors.
    delivered_within_window_pct = (sum(1 for d in all_delays if d <= on_time_window_days) / len(all_delays)) if all_delays else 0.0
    avg_delay_days = (sum(all_delays) / len(all_delays)) if all_delays else 0.0
    avg_real_lt = (sum(all_real_lts) / len(all_real_lts)) if all_real_lts else 0.0
    unreliable_share = (unreliable_order_count / len(order_rows)) if order_rows else 0.0

    scorecard_rows = []
    quarter_buckets: dict[str, list[bool]] = {}
    for vendor_name, v in by_vendor.items():
        delays = v["delays"]
        v_delivered_within_window = (sum(1 for d in delays if d <= on_time_window_days) / len(delays)) if delays else 0.0
        v_avg_delay = (sum(delays) / len(delays)) if delays else 0.0
        v_avg_lt = (sum(v["real_lts"]) / len(v["real_lts"])) if v["real_lts"] else 0.0
        real_lt_vs_promised = v_avg_lt - mean_lead_time_by_vendor.get(vendor_name, v_avg_lt)
        band = "Good" if v_avg_delay <= good_max_days else ("Poor" if v_avg_delay > poor_min_days else "Watch")
        months_sorted = sorted(v["monthly"])
        recent3 = [x for m in months_sorted[-3:] for x in v["monthly"][m]]
        prior3 = [x for m in months_sorted[-6:-3] for x in v["monthly"][m]]
        trend_pct = ((sum(recent3) / len(recent3)) - (sum(prior3) / len(prior3))) if (recent3 and prior3) else 0.0
        scorecard_rows.append(VendorScoreRow(
            vendor_name=vendor_name, vendor_group=vendor_groups.get(vendor_name, ""), orders_count=v["orders"], value=v["value"],
            delivered_within_window_pct=v_delivered_within_window, avg_delay_days=v_avg_delay, real_lt_vs_promised=real_lt_vs_promised, band=band, trend_pct=trend_pct,
        ))
        for m, flags in v["monthly"].items():
            quarter = f"{m[:4]}-Q{(int(m[5:7]) - 1) // 3 + 1}"
            quarter_buckets.setdefault(quarter, []).extend(flags)
    scorecard_rows.sort(key=lambda r: -r.orders_count)
    scorecard_rows = _sort_rows(scorecard_rows, sort, dir, _SCORECARD_SORT_FIELDS)

    start = (page - 1) * page_size
    on_time_by_quarter = [OnTimeQuarterPoint(quarter=quarter, delivered_within_window_pct=(sum(f) / len(f)) if f else 0.0) for quarter, f in sorted(quarter_buckets.items())]
    promised_vs_actual = [
        PromisedVsActualPoint(
            promised_days=(dt.date.fromisoformat(o["promised_on"]) - dt.date.fromisoformat(o["ordered_on"])).days,
            actual_days=(dt.date.fromisoformat(last_receipt_by_po[o["po_no"]]) - dt.date.fromisoformat(o["ordered_on"])).days,
        )
        for o in order_rows if o["po_no"] in last_receipt_by_po
    ]

    single_source_candidates: dict[tuple[str, str], set[str]] = {}
    for o in order_rows:
        vg = vendor_groups.get(o["vendor_name"], "")
        single_source_candidates.setdefault((o["pl_number"], vg), set()).add(o["vendor_name"])
    single_source_rows = [
        SingleSourceRow(pl_number=pl, description=items_by_pl.get(pl, {}).get("description", ""), vendor_group=vg, vendor_name=next(iter(vendors)))
        for (pl, vg), vendors in single_source_candidates.items() if len(vendors) == 1
    ]
    single_source_rows = _sort_rows(single_source_rows, single_source_sort, single_source_dir, _SINGLE_SOURCE_SORT_FIELDS)

    return VendorsOut(
        delivered_within_window_pct=delivered_within_window_pct, avg_delay_days=avg_delay_days, avg_real_lead_time_days=avg_real_lt, unreliable_share=unreliable_share,
        scorecard=ScorecardOut(total=len(scorecard_rows), page=page, page_size=page_size, rows=scorecard_rows[start:start + page_size]),
        promised_vs_actual=promised_vs_actual, on_time_by_quarter=on_time_by_quarter,
        single_source=SingleSourceOut(total=len(single_source_rows), page=page, page_size=page_size, rows=single_source_rows[start:start + page_size]),
    )


_AGEING_ORDER = ["0-30", "31-60", "61-90", "90+"]


_AT_RISK_SORT_FIELDS = {
    "po_no", "pl_number", "description", "depot_code", "vendor_name", "due_on", "days_late", "days_of_cover", "gap_days", "proposal_id",
}


@router.get("/analytics/orders")
def get_orders_analytics(
    depot: str | None = None, family: str | None = None, criticality: str | None = None, q: str | None = None,
    months: int = 12, page: int = 1, page_size: int = 20, sort: str | None = None, dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> OrdersOut:
    """A5 - open/overdue/lands-after-stockout stat cards, ageing
    buckets (overdue only - "current" open orders aren't aged), value
    due in the next 6 months, the at-risk dues table, and the proposal
    funnel. `months` (F0.6's answer to DESIGN.md's open question #2)
    means "orders placed in the last N months" - it narrows the ageing/
    value-due/at-risk sections, but open_orders/overdue/
    lands_after_stockout_count always cover every open order regardless
    of when it was placed."""
    depot = _effective_depot(identity, depot)
    as_of = _latest_run_as_of(DEFAULT_DATA_DIR)
    as_of_date = dt.date.fromisoformat(as_of) if as_of else dt.date.today()
    cutoff_month_index = as_of_date.year * 12 + (as_of_date.month - 1) - months
    period_cutoff = dt.date(cutoff_month_index // 12, cutoff_month_index % 12 + 1, 1)

    conn = get_connection()
    try:
        items_by_pl = _items_lookup(conn)
        cover_by_pair = {(r["pl_number"], r["depot_code"]): r["days_of_cover"] for r in conn.execute("SELECT pl_number, depot_code, days_of_cover FROM sanchay_stock_policy")}
        proposal_by_pair = {(r["pl_number"], r["depot_code"]): r["id"] for r in conn.execute("SELECT id, pl_number, depot_code FROM sanchay_proposal")}
        order_rows = [
            dict(r) for r in conn.execute(
                "SELECT ao.*, o.ordered_on AS ordered_on FROM sanchay_an_orders ao JOIN sanchay_orders o ON o.po_no = ao.po_no"
            )
        ]
        order_rows = [r for r in order_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], depot, family, criticality, q)]

        proposals = [dict(r) for r in conn.execute("SELECT * FROM sanchay_proposal")]
        proposals = [p for p in proposals if _item_matches(items_by_pl, p["pl_number"], p["depot_code"], depot, family, criticality, q)]
    finally:
        conn.close()

    open_orders = CountValue(count=len(order_rows), value=sum(r["value"] for r in order_rows))
    overdue_rows_all = [r for r in order_rows if r["bucket"] != "current"]
    overdue = CountValue(count=len(overdue_rows_all), value=sum(r["value"] for r in overdue_rows_all))
    lands_after_stockout_count = sum(1 for r in order_rows if r["gap_days"] is not None and r["gap_days"] > 0)

    period_rows = [r for r in order_rows if dt.date.fromisoformat(r["ordered_on"]) >= period_cutoff]
    overdue_rows = [r for r in period_rows if r["bucket"] != "current"]

    bucket_counts = {b: [0, 0.0] for b in _AGEING_ORDER}
    for r in overdue_rows:
        agg = bucket_counts.setdefault(r["bucket"], [0, 0.0])
        agg[0] += 1
        agg[1] += r["value"]
    ageing = [AgeingBucket(bucket=b, count=bucket_counts[b][0], value=bucket_counts[b][1]) for b in _AGEING_ORDER]

    next6_start = as_of_date.replace(day=1)
    next6_months = [((next6_start.year * 12 + next6_start.month - 1 + k) // 12, (next6_start.year * 12 + next6_start.month - 1 + k) % 12 + 1) for k in range(6)]
    next6_labels = {f"{y:04d}-{m:02d}" for y, m in next6_months}
    value_by_month: dict[str, float] = {}
    for r in period_rows:
        month_label = r["due_on"][:7]
        if month_label in next6_labels:
            value_by_month[month_label] = value_by_month.get(month_label, 0.0) + r["value"]
    value_due_by_month = [ValueDueMonthPoint(month=m, value=value_by_month.get(m, 0.0)) for m in sorted(next6_labels)]

    at_risk_candidates = sorted(
        (r for r in period_rows if r["bucket"] != "current" or (r["gap_days"] is not None and r["gap_days"] > 0)),
        key=lambda r: (-r["days_late"], -(r["gap_days"] or 0)),
    )
    at_risk_rows_full = [
        AtRiskRow(
            po_no=r["po_no"], pl_number=r["pl_number"], description=items_by_pl.get(r["pl_number"], {}).get("description", ""),
            depot_code=r["depot_code"], vendor_name=r["vendor_name"], due_on=r["due_on"], days_late=r["days_late"],
            days_of_cover=cover_by_pair.get((r["pl_number"], r["depot_code"])), gap_days=r["gap_days"],
            proposal_id=proposal_by_pair.get((r["pl_number"], r["depot_code"])),
        )
        for r in at_risk_candidates
    ]
    at_risk_rows_full = _sort_rows(at_risk_rows_full, sort, dir, _AT_RISK_SORT_FIELDS)
    start = (page - 1) * page_size
    at_risk = AtRiskOut(total=len(at_risk_rows_full), page=page, page_size=page_size, rows=at_risk_rows_full[start:start + page_size])

    funnel = OrdersFunnel(
        drafted=len(proposals),
        approved=sum(1 for p in proposals if p["status"] == "approve"),
        demand_raised=sum(1 for p in proposals if p["status"] == "approve" and p["demand_qty"] > 0),
    )

    return OrdersOut(
        open_orders=open_orders, overdue=overdue, lands_after_stockout_count=lands_after_stockout_count,
        ageing=ageing, value_due_by_month=value_due_by_month, at_risk=at_risk, funnel=funnel,
    )


_BY_DEPOT_SORT_FIELDS = {"depot_code", "proposals", "approval_pct", "median_decide_hours", "value_approved"}
_PATTERN_SORT_FIELDS = {"pattern", "sanchay_accuracy_pct", "aac_accuracy_pct"}


@router.get("/analytics/impact")
def get_impact_analytics(
    depot: str | None = None, family: str | None = None, criticality: str | None = None, q: str | None = None,
    months: int = 12, page: int = 1, page_size: int = 20, sort: str | None = None, dir: str = "asc",
    pattern_sort: str | None = None, pattern_dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> ImpactOut:
    """A6 - decided/approval-rate/median-time/moved-out-of-30d stat
    cards, approve/change/reject by week, reject reasons, Sanchay vs
    AAC accuracy by pattern (reuses get_accuracy(), not re-derived), AAC
    change value, and a by-depot table. `moved_out_of_30d_count` is an
    approximation (DESIGN.md's open question #3): no history table
    records a pair's exception tags at proposal-creation time, so it
    counts approved proposals whose pair is not an exception *today*."""
    depot = _effective_depot(identity, depot)
    cutoff = (dt.date.today() - dt.timedelta(days=31 * months)).isoformat()

    conn = get_connection()
    try:
        items_by_pl = _items_lookup(conn)
        impact_rows = [
            dict(r) for r in conn.execute(
                "SELECT ai.*, p.decided_at AS decided_at, p.pl_number AS pl_number FROM sanchay_an_impact ai "
                "JOIN sanchay_proposal p ON p.id = ai.proposal_id WHERE p.decided_at >= ?",
                (cutoff,),
            )
        ]
        impact_rows = [r for r in impact_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], depot, family, criticality, q)]

        reject_rows = conn.execute(
            "SELECT p.decision_reason AS reason, p.pl_number AS pl_number, p.depot_code AS depot_code, COUNT(*) AS n FROM sanchay_proposal p "
            "JOIN sanchay_items i ON i.pl_number = p.pl_number "
            "WHERE p.status = 'reject' AND (? IS NULL OR p.depot_code = ?) AND (? IS NULL OR i.family = ?) AND (? IS NULL OR i.criticality = ?) "
            "GROUP BY p.decision_reason, p.pl_number, p.depot_code", (depot, depot, family, family, criticality, criticality),
        )
        reject_rows = [r for r in reject_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], None, None, None, q)]
        reject_counts: dict[str, int] = {}
        for r in reject_rows:
            reject_counts[r["reason"] or ""] = reject_counts.get(r["reason"] or "", 0) + r["n"]
        reject_reasons = [RejectReasonRow(reason=reason, count=n) for reason, n in reject_counts.items()]

        exception_by_pair = {(r["pl_number"], r["depot_code"]): bool(r["is_exception"]) for r in conn.execute("SELECT pl_number, depot_code, is_exception FROM sanchay_stock_policy")}
        aac_rows = conn.execute(
            "SELECT sp.pl_number AS pl_number, sp.depot_code AS depot_code, sp.aac_proposed AS aac_proposed, "
            "id.aac_on_record AS aac_on_record, i.unit_rate_rs AS unit_rate_rs "
            "FROM sanchay_stock_policy sp JOIN sanchay_item_depot id ON id.pl_number = sp.pl_number AND id.depot_code = sp.depot_code "
            "JOIN sanchay_items i ON i.pl_number = sp.pl_number",
        )
        aac_rows = [dict(r) for r in aac_rows if _item_matches(items_by_pl, r["pl_number"], r["depot_code"], depot, family, criticality, q)]
    finally:
        conn.close()

    decided_count = len(impact_rows)
    approved = [r for r in impact_rows if r["status"] == "approve"]
    approval_rate = (len(approved) / decided_count) if decided_count else 0.0
    decide_hours = sorted(r["decide_seconds"] / 3600 for r in impact_rows if r["decide_seconds"] is not None)
    median_decide_hours = statistics.median(decide_hours) if decide_hours else None
    moved_out_of_30d_count = sum(1 for r in approved if exception_by_pair.get((r["pl_number"], r["depot_code"])) is False)

    by_week_counts: dict[str, dict[str, int]] = {}
    for r in impact_rows:
        week = r["decided_week"] or ""
        wk = by_week_counts.setdefault(week, {"approve": 0, "change": 0, "reject": 0})
        if r["status"] in wk:
            wk[r["status"]] += 1
    by_week = [ByWeekPoint(week=w, approved=c["approve"], changed=c["change"], rejected=c["reject"]) for w, c in sorted(by_week_counts.items())]

    buy_more = sum((r["aac_proposed"] - (r["aac_on_record"] or 0)) * r["unit_rate_rs"] for r in aac_rows if r["aac_on_record"] is not None and r["aac_proposed"] > r["aac_on_record"])
    buy_less = sum((r["aac_proposed"] - (r["aac_on_record"] or 0)) * r["unit_rate_rs"] for r in aac_rows if r["aac_on_record"] is not None and r["aac_proposed"] < r["aac_on_record"])

    by_depot_agg: dict[str, dict] = {}
    for r in impact_rows:
        agg = by_depot_agg.setdefault(r["depot_code"], {"n": 0, "approved": 0, "hours": [], "value": 0.0})
        agg["n"] += 1
        if r["status"] == "approve":
            agg["approved"] += 1
            agg["value"] += r["value"]
        if r["decide_seconds"] is not None:
            agg["hours"].append(r["decide_seconds"] / 3600)
    by_depot_rows_full = [
        ByDepotImpactRow(
            depot_code=d, proposals=agg["n"], approval_pct=(agg["approved"] / agg["n"]) if agg["n"] else 0.0,
            median_decide_hours=statistics.median(agg["hours"]) if agg["hours"] else None, value_approved=agg["value"],
        )
        for d, agg in sorted(by_depot_agg.items())
    ]
    by_depot_rows_full = _sort_rows(by_depot_rows_full, sort, dir, _BY_DEPOT_SORT_FIELDS)
    start = (page - 1) * page_size

    accuracy = get_accuracy(weeks=months)

    return ImpactOut(
        decided_count=decided_count, approval_rate=approval_rate, median_decide_hours=median_decide_hours,
        moved_out_of_30d_count=moved_out_of_30d_count, by_week=by_week, reject_reasons=reject_reasons,
        accuracy_by_pattern=_sort_rows(
            [ImpactAccuracyByPattern(pattern=p.pattern, sanchay_accuracy_pct=p.accuracy_pct, aac_accuracy_pct=p.aac_accuracy_pct) for p in accuracy.by_pattern],
            pattern_sort, pattern_dir, _PATTERN_SORT_FIELDS,
        ),
        aac_change_value=AacChangeValue(buy_more=buy_more, buy_less=buy_less),
        by_depot=ByDepotImpactOut(total=len(by_depot_rows_full), page=page, page_size=page_size, rows=by_depot_rows_full[start:start + page_size]),
    )


_EXPORT_ROWS_LIMIT = 1_000_000  # effectively "all rows" at this dataset's scale


@router.get("/analytics/{page}/export")
def export_analytics_csv(
    page: Literal["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"],
    table: str,
    depot: str | None = None, family: str | None = None, criticality: str | None = None, q: str | None = None,
    months: int = 12, sort: str | None = None, dir: str = "asc",
    identity: Identity = Depends(current_identity),
) -> Response:
    """B5 - same filters, search and sort, same rows as the page's own
    table section, as text/csv. Calls straight into that page's own GET
    endpoint with a page_size covering every matching row (and the
    same sort/dir), so a mismatch between the export and the screen
    can't happen by construction."""
    kwargs = {
        "depot": depot, "family": family, "criticality": criticality, "q": q, "months": months,
        "page": 1, "page_size": _EXPORT_ROWS_LIMIT, "identity": identity,
    }
    rows: list | None = None
    if page == "inventory":
        # top_surplus and non_moving are sorted independently (see
        # get_inventory_analytics) - route the export's one sort/dir
        # pair to whichever table this export is actually for.
        if table == "non_moving":
            kwargs["non_moving_sort"], kwargs["non_moving_dir"] = sort, dir
        else:
            kwargs["sort"], kwargs["dir"] = sort, dir
        data = get_inventory_analytics(**kwargs)
        rows = {"top_surplus": data.top_surplus.rows, "non_moving": data.non_moving.rows}.get(table)
    elif page == "abc-ved":
        data = get_abc_ved_analytics(sort=sort, dir=dir, **kwargs)
        rows = {"table": data.table.rows}.get(table)
    elif page == "consumption":
        # movers and level_shifts are sorted independently (see
        # get_consumption_analytics) - route the export's one sort/dir
        # pair to whichever table this export is actually for.
        if table == "level_shifts":
            kwargs["level_shift_sort"], kwargs["level_shift_dir"] = sort, dir
        else:
            kwargs["sort"], kwargs["dir"] = sort, dir
        data = get_consumption_analytics(**kwargs)
        rows = {"movers": data.movers.rows, "level_shifts": data.level_shifts.rows}.get(table)
    elif page == "vendors":
        # scorecard and single_source are sorted independently (see
        # get_vendors_analytics) - route the export's one sort/dir pair
        # to whichever table this export is actually for.
        if table == "single_source":
            kwargs["single_source_sort"], kwargs["single_source_dir"] = sort, dir
        else:
            kwargs["sort"], kwargs["dir"] = sort, dir
        data = get_vendors_analytics(**kwargs)
        rows = {"scorecard": data.scorecard.rows, "single_source": data.single_source.rows}.get(table)
    elif page == "orders":
        data = get_orders_analytics(sort=sort, dir=dir, **kwargs)
        rows = {"at_risk": data.at_risk.rows}.get(table)
    elif page == "impact":
        data = get_impact_analytics(sort=sort, dir=dir, **kwargs)
        rows = {"by_depot": data.by_depot.rows}.get(table)

    if rows is None:
        raise HTTPException(status_code=404, detail=f"no exportable table {table!r} on page {page!r}")

    buf = io.StringIO()
    if rows:
        fieldnames = list(rows[0].model_dump().keys())
        writer = csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(r.model_dump() for r in rows)
    return Response(content=buf.getvalue(), media_type="text/csv")
