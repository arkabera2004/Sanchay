"""FastAPI app — Section 3.8 endpoints."""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
from collections.abc import Generator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from sqlalchemy.orm import Session

from sanchay.api.schemas import (
    AuditLogOut,
    BenchmarkOut,
    BodhamAskIn,
    BodhamAskOut,
    DataStatusOut,
    DecisionIn,
    DepotOut,
    ExceptionOut,
    ExceptionStatusUpdate,
    ForecastHorizonOut,
    ForecastListRow,
    ItemCardOut,
    ItemDepotStock,
    ItemOut,
    MonthlyForecastOut,
    NodeRunOut,
    OutcomeRow,
    OutcomesOut,
    PolicyListRow,
    ProposalOut,
    RuleOut,
    SettingsOut,
    SourceRow,
    SummaryOut,
)
from sanchay.benchmark import read_benchmark_summary
from sanchay.config import settings
from sanchay.db import get_session as _get_session
from sanchay.importer import LAST_IMPORT_REPORT_PATH
from sanchay.models import (
    AacRecord,
    AgentRun,
    AuditLog,
    Depot,
    Exception_,
    Forecast,
    Issue,
    Item,
    ItemProfile,
    LeadTimeObservation,
    NodeRun,
    Policy,
    Proposal,
    PurchaseOrder,
    StockPosition,
    Vendor,
)
from sanchay.officers import OFFICERS, resolve_officer
from sanchay.orchestrator import run_daily, run_weekly
from sanchay.queries import latest_stock_positions
from sanchay.rules import Rule, load_rules
from sanchay.scheduler import start as start_scheduler


@asynccontextmanager
async def lifespan(_: FastAPI):
    tasks = start_scheduler(run_weekly, run_daily) if settings.scheduler_enabled else []
    yield
    for task in tasks:
        task.cancel()


app = FastAPI(title="Sanchay API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Flatten pydantic's list-of-errors shape to match HTTPException's {"detail": str}."""
    first = exc.errors()[0]
    loc = ".".join(str(part) for part in first["loc"] if part != "body")
    return JSONResponse(status_code=422, content={"detail": f"{loc}: {first['msg']}" if loc else first["msg"]})


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "internal server error"})


def get_db() -> Generator[Session, None, None]:
    session = _get_session()
    try:
        yield session
    finally:
        session.close()


def current_officer(x_officer: str | None = Header(default=None)) -> str:
    """Demo identity only — no real auth. See docs/DECISIONS.md, Round 3 C2."""
    return resolve_officer(x_officer)


@app.get("/officers")
def list_officers() -> list[str]:
    return OFFICERS


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/summary", response_model=SummaryOut)
def summary(db: Session = Depends(get_db)) -> SummaryOut:
    policies = db.query(Policy).all()
    on_hand = latest_stock_positions(db)
    healthy = warning = critical = 0
    for p in policies:
        key = (p.item_id, p.depot_id)
        stock = on_hand.get(key, 0.0)
        if stock >= p.reorder_point:
            healthy += 1
        elif stock >= p.reorder_point * 0.6:
            warning += 1
        else:
            critical += 1
    total = healthy + warning + critical
    pct = round(100 * healthy / total, 1) if total else 0.0
    return SummaryOut(cover_health_pct=pct, healthy_count=healthy, warning_count=warning, critical_count=critical, total_count=total)


@app.get("/depots", response_model=list[DepotOut])
def list_depots(db: Session = Depends(get_db)) -> list[Depot]:
    return db.query(Depot).all()


@app.get("/items", response_model=list[ItemOut])
def list_items(
    search: str | None = None,
    criticality: str | None = None,
    db: Session = Depends(get_db),
) -> list[Item]:
    query = db.query(Item)
    if search:
        like = f"%{search}%"
        query = query.filter((Item.pl_number.ilike(like)) | (Item.description.ilike(like)))
    if criticality:
        query = query.filter(Item.criticality == criticality)
    return query.order_by(Item.pl_number).all()


@app.get("/items/{pl}/depots", response_model=list[ItemDepotStock])
def depots_for_item(pl: str, db: Session = Depends(get_db)) -> list[ItemDepotStock]:
    """The depots that stock this item, worst cover first."""
    item = db.query(Item).filter_by(pl_number=pl).one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="item not found")

    stock_positions = db.query(StockPosition).filter_by(item_id=item.id).all()
    depot_ids = {sp.depot_id for sp in stock_positions}
    if not depot_ids:
        return []

    depots_by_id = {d.id: d for d in db.query(Depot).filter(Depot.id.in_(depot_ids)).all()}
    on_hand_by_depot = {key[1]: v for key, v in latest_stock_positions(db).items() if key[0] == item.id}
    policies_by_depot = {p.depot_id: p for p in db.query(Policy).filter_by(item_id=item.id).all()}

    # Keep only the nearest upcoming month's forecast per depot — Round 4 R7
    # stores 12 months per item-depot now, not just one.
    seen = set()
    latest_forecast_by_depot = {}
    for f in db.query(Forecast).filter_by(item_id=item.id).order_by(Forecast.month.asc()).all():
        if f.depot_id not in seen:
            latest_forecast_by_depot[f.depot_id] = f
            seen.add(f.depot_id)

    rows = []
    for depot_id in depot_ids:
        depot = depots_by_id[depot_id]
        on_hand = on_hand_by_depot.get(depot_id)
        forecast = latest_forecast_by_depot.get(depot_id)
        policy = policies_by_depot.get(depot_id)
        days_left = round(on_hand / (forecast.p50 / 30)) if on_hand is not None and forecast and forecast.p50 else None

        if policy is None or on_hand is None:
            status = "unknown"
        elif on_hand < policy.reorder_point * 0.6:
            status = "critical"
        elif on_hand < policy.reorder_point:
            status = "warning"
        else:
            status = "healthy"

        rows.append(ItemDepotStock(depot=depot, on_hand=on_hand, days_left=days_left, status=status))

    status_rank = {"critical": 0, "warning": 1, "unknown": 2, "healthy": 3}
    rows.sort(key=lambda r: (status_rank.get(r.status, 4), r.days_left if r.days_left is not None else 10**9))
    return rows


@app.get("/items/{pl}/depots/{depot_code}", response_model=ItemCardOut)
def item_card(pl: str, depot_code: str, db: Session = Depends(get_db)) -> ItemCardOut:
    item = db.query(Item).filter_by(pl_number=pl).one_or_none()
    depot = db.query(Depot).filter_by(code=depot_code).one_or_none()
    if not item or not depot:
        raise HTTPException(status_code=404, detail="item or depot not found")

    key = (item.id, depot.id)
    on_hand = latest_stock_positions(db).get(key)
    # Round 4 R7: 12 rows now exist per item-depot (one per forecasted month) —
    # .asc() for the nearest upcoming month, not the farthest.
    forecast = db.query(Forecast).filter_by(item_id=item.id, depot_id=depot.id).order_by(Forecast.month.asc()).first()
    policy = db.query(Policy).filter_by(item_id=item.id, depot_id=depot.id).one_or_none()
    proposals = db.query(Proposal).filter_by(item_id=item.id, depot_id=depot.id, status="pending").all()
    aac = db.query(AacRecord).filter_by(item_id=item.id, depot_id=depot.id).order_by(AacRecord.year.desc()).first()
    profile = db.query(ItemProfile).filter_by(item_id=item.id, depot_id=depot.id).one_or_none()

    days_left = round(on_hand / (forecast.p50 / 30)) if on_hand is not None and forecast and forecast.p50 else None

    forecast_out = (
        {"p50": forecast.p50, "p10": forecast.p10, "p90": forecast.p90, "model": forecast.model, "confidence": forecast.confidence}
        if forecast
        else None
    )
    policy_out = (
        {
            "service_level": policy.service_level,
            "safety_stock": policy.safety_stock,
            "reorder_point": policy.reorder_point,
            "max_qty": policy.max_qty,
            "proposed_aac": policy.proposed_aac,
            "reason": policy.reason,
            "rule_ids": policy.rule_ids,
        }
        if policy
        else None
    )

    return ItemCardOut(
        item=item,
        depot=depot,
        on_hand=on_hand,
        forecast=forecast_out,
        policy=policy_out,
        days_left=days_left,
        proposals=proposals,
        aac_on_record=aac.on_record_qty if aac else None,
        sources=["UDM issue ledger", "iMMS stock and dues", "IREPS delivery history"] + ([f"profile: {profile.drivers}"] if profile else []),
        abc_class=profile.abc_class if profile else None,
    )


# Illustrative stand-in for real officer assignment — one named officer per zone.
OFFICER_BY_ZONE = {
    "Central": "R. Sharma",
    "Western": "A. Patil",
    "Eastern": "S. Banerjee",
    "Northern": "K. Singh",
    "Southern": "M. Reddy",
}


def _officer_for(zone: str) -> str:
    return OFFICER_BY_ZONE.get(zone, "Stores Officer")


@app.get("/exceptions", response_model=list[ExceptionOut])
def list_exceptions(
    status: str | None = None,
    priority: str | None = None,
    search: str | None = None,
    today: bool = False,
    db: Session = Depends(get_db),
) -> list[ExceptionOut]:
    query = db.query(Exception_)
    if status:
        query = query.filter(Exception_.status == status)
    if priority:
        query = query.filter(Exception_.priority == priority)
    if today:
        # created_at is stored as naive UTC (see models._utcnow); compare against UTC
        # midnight, not local midnight, or this misses/over-includes rows near the
        # boundary whenever the server's local timezone isn't UTC.
        utc_today = dt.datetime.now(dt.UTC).date()
        query = query.filter(Exception_.created_at >= dt.datetime.combine(utc_today, dt.time.min))
    rows = query.all()

    if search:
        needle = search.lower()
        rows = [e for e in rows if needle in e.item.pl_number.lower() or needle in e.item.description.lower()]

    priority_rank = {"critical": 0, "warning": 1, "info": 2}
    rows.sort(key=lambda e: (priority_rank.get(e.priority, 3), e.days_left))
    return [
        ExceptionOut(
            id=e.id, item=e.item, depot=e.depot, days_left=e.days_left, reason=e.reason,
            priority=e.priority, status=e.status, officer=_officer_for(e.depot.zone), assignee=e.assignee,
            # created_at is stored naive but is actually UTC (models._utcnow); attach
            # tzinfo so clients parse it as the correct instant, not local wall-clock.
            created_at=e.created_at.replace(tzinfo=dt.UTC),
        )
        for e in rows
    ]


# Forward-only workflow: an exception can move to "in_progress" or straight to
# "resolved" from "open", and from "in_progress" to "resolved" — never backward.
EXCEPTION_ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "open": {"open", "in_progress", "resolved"},
    "in_progress": {"in_progress", "resolved"},
    "resolved": {"resolved"},
}


@app.patch("/exceptions/{exception_id}", response_model=ExceptionOut)
def update_exception_status(
    exception_id: int,
    body: ExceptionStatusUpdate,
    db: Session = Depends(get_db),
    officer: str = Depends(current_officer),
) -> ExceptionOut:
    exception = db.get(Exception_, exception_id)
    if not exception:
        raise HTTPException(status_code=404, detail="exception not found")
    if body.status not in EXCEPTION_ALLOWED_TRANSITIONS:
        raise HTTPException(status_code=422, detail=f"unknown status '{body.status}'")
    if body.status not in EXCEPTION_ALLOWED_TRANSITIONS[exception.status]:
        raise HTTPException(status_code=422, detail=f"cannot move from '{exception.status}' to '{body.status}'")

    old_status = exception.status
    exception.status = body.status
    if body.assignee is not None:
        exception.assignee = body.assignee
    db.add(
        AuditLog(
            actor=officer,
            action=f"exception.status.{old_status}_to_{body.status}",
            entity_type="exception",
            entity_id=exception.id,
            payload={"note": body.note, "assignee": body.assignee} if (body.note or body.assignee) else {},
        )
    )
    db.commit()
    return ExceptionOut(
        id=exception.id, item=exception.item, depot=exception.depot, days_left=exception.days_left,
        reason=exception.reason, priority=exception.priority, status=exception.status,
        officer=_officer_for(exception.depot.zone), assignee=exception.assignee,
        created_at=exception.created_at.replace(tzinfo=dt.UTC),
    )


@app.get("/items/{pl}/depots/{depot_code}/forecast", response_model=ForecastHorizonOut)
def item_forecast_horizon(pl: str, depot_code: str, db: Session = Depends(get_db)) -> ForecastHorizonOut:
    """Round 4 R7: the 12-month forecast curve plus every candidate model's score."""
    item = db.query(Item).filter_by(pl_number=pl).one_or_none()
    depot = db.query(Depot).filter_by(code=depot_code).one_or_none()
    if not item or not depot:
        raise HTTPException(status_code=404, detail="item or depot not found")

    rows = (
        db.query(Forecast)
        .filter_by(item_id=item.id, depot_id=depot.id)
        .order_by(Forecast.month.asc())
        .all()
    )
    if not rows:
        raise HTTPException(status_code=404, detail="no forecast on record for this item/depot")

    return ForecastHorizonOut(
        item=item, depot=depot, model=rows[0].model, confidence=rows[0].confidence,
        candidate_scores=rows[0].candidate_scores,
        months=[MonthlyForecastOut(month=r.month, p50=r.p50, p10=r.p10, p90=r.p90) for r in rows],
    )


@app.get("/forecasts", response_model=list[ForecastListRow])
def list_forecasts(confidence: str | None = None, db: Session = Depends(get_db)) -> list[ForecastListRow]:
    # .asc() for the nearest upcoming month — Round 4 R7 stores 12 per item-depot.
    query = db.query(Forecast).order_by(Forecast.month.asc())
    if confidence:
        query = query.filter(Forecast.confidence == confidence)
    rows = query.all()
    latest: dict[tuple[int, int], Forecast] = {}
    for f in rows:
        key = (f.item_id, f.depot_id)
        if key not in latest:
            latest[key] = f
    return [
        ForecastListRow(item=f.item, depot=f.depot, model=f.model, p50=f.p50, p10=f.p10, p90=f.p90, backtest_error=f.backtest_error, confidence=f.confidence)
        for f in latest.values()
    ]


@app.get("/policies", response_model=list[PolicyListRow])
def list_policies(db: Session = Depends(get_db)) -> list[PolicyListRow]:
    policies = db.query(Policy).all()
    aac_by_key: dict[tuple[int, int], float] = {}
    for a in db.query(AacRecord).order_by(AacRecord.year.desc()).all():
        aac_by_key.setdefault((a.item_id, a.depot_id), a.on_record_qty)
    return [
        PolicyListRow(
            item=p.item, depot=p.depot, service_level=p.service_level, safety_stock=p.safety_stock,
            reorder_point=p.reorder_point, max_qty=p.max_qty, proposed_aac=p.proposed_aac,
            aac_on_record=aac_by_key.get((p.item_id, p.depot_id)), rule_ids=p.rule_ids,
        )
        for p in policies
    ]


@app.get("/proposals", response_model=list[ProposalOut])
def list_proposals(include_superseded: bool = False, db: Session = Depends(get_db)) -> list[Proposal]:
    query = db.query(Proposal)
    if not include_superseded:
        query = query.filter(Proposal.status != "superseded")
    return query.order_by(Proposal.land_by).all()


@app.post("/proposals/{proposal_id}/decision", response_model=ProposalOut)
def decide_proposal(
    proposal_id: int, decision: DecisionIn, db: Session = Depends(get_db), officer: str = Depends(current_officer)
) -> Proposal:
    proposal = db.get(Proposal, proposal_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="proposal not found")
    if decision.decision not in ("approve", "change", "reject"):
        raise HTTPException(status_code=400, detail="decision must be approve, change, or reject")

    payload: dict = {"note": decision.note} if decision.note else {}

    if decision.decision == "change":
        if decision.qty is None and decision.land_by is None:
            raise HTTPException(status_code=422, detail="change requires qty and/or land_by")
        if decision.qty is not None and decision.qty <= 0:
            raise HTTPException(status_code=422, detail="qty must be greater than 0")
        if decision.land_by is not None and decision.land_by < dt.date.today():
            raise HTTPException(status_code=422, detail="land_by must not be in the past")

        # Keep the pre-change values in the audit trail, then actually apply the change.
        payload["previous"] = {"qty": proposal.qty, "land_by": proposal.land_by.isoformat()}
        if decision.qty is not None:
            proposal.qty = decision.qty
        if decision.land_by is not None:
            proposal.land_by = decision.land_by

    status_map = {"approve": "approved", "change": "changed", "reject": "rejected"}
    proposal.status = status_map[decision.decision]
    proposal.officer_decision = decision.decision
    proposal.decided_at = dt.datetime.now(dt.UTC)
    db.add(
        AuditLog(
            actor=officer,
            action=f"proposal.{decision.decision}",
            entity_type="proposal",
            entity_id=proposal.id,
            payload=payload,
        )
    )
    db.commit()
    return proposal


@app.get("/audit", response_model=list[AuditLogOut])
def list_audit(
    entity_type: str | None = None,
    entity_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[AuditLogOut]:
    query = db.query(AuditLog)
    if entity_type:
        query = query.filter(AuditLog.entity_type == entity_type)
    if entity_id is not None:
        query = query.filter(AuditLog.entity_id == entity_id)
    rows = query.order_by(AuditLog.created_at.desc()).limit(200).all()
    return [
        AuditLogOut(
            id=r.id, actor=r.actor, action=r.action, entity_type=r.entity_type, entity_id=r.entity_id,
            payload=r.payload, created_at=r.created_at.replace(tzinfo=dt.UTC),
        )
        for r in rows
    ]


@app.get("/sources", response_model=list[SourceRow])
def list_sources(
    item: str,
    kind: str,
    depot: str | None = None,
    db: Session = Depends(get_db),
) -> list[SourceRow]:
    """The raw seeded rows behind a number shown in the UI — traceability guardrail."""
    if kind not in ("issues", "stock", "po", "lead_time"):
        raise HTTPException(status_code=422, detail="kind must be one of: issues, stock, po, lead_time")

    item_row = db.query(Item).filter_by(pl_number=item).one_or_none()
    if not item_row:
        raise HTTPException(status_code=404, detail="item not found")

    depot_row = None
    if depot:
        depot_row = db.query(Depot).filter_by(code=depot).one_or_none()
        if not depot_row:
            raise HTTPException(status_code=404, detail="depot not found")
    elif kind != "lead_time":
        raise HTTPException(status_code=422, detail="depot is required for this kind")

    if kind == "issues":
        rows = db.query(Issue).filter_by(item_id=item_row.id, depot_id=depot_row.id).order_by(Issue.date.desc()).limit(100).all()
        return [SourceRow(kind="issues", date=r.date, qty=r.qty, source_ref=r.source_ref, flag=r.injected_fault) for r in rows]

    if kind == "stock":
        rows = (
            db.query(StockPosition)
            .filter_by(item_id=item_row.id, depot_id=depot_row.id)
            .order_by(StockPosition.date.desc())
            .limit(100)
            .all()
        )
        return [SourceRow(kind="stock", date=r.date, on_hand=r.on_hand, source_ref=r.source_ref) for r in rows]

    if kind == "po":
        rows = (
            db.query(PurchaseOrder)
            .filter_by(item_id=item_row.id, depot_id=depot_row.id)
            .order_by(PurchaseOrder.due_date.desc())
            .all()
        )
        vendors_by_id = {v.id: v.name for v in db.query(Vendor).all()}
        return [
            SourceRow(kind="po", po_no=r.po_no, vendor=vendors_by_id.get(r.vendor_id), qty=r.qty, due_date=r.due_date, status=r.status)
            for r in rows
        ]

    # kind == "lead_time" — vendor+item scoped, not depot scoped (matches the schema: Section 3.6)
    rows = db.query(LeadTimeObservation).filter_by(item_id=item_row.id).order_by(LeadTimeObservation.ordered.desc()).all()
    vendors_by_id = {v.id: v.name for v in db.query(Vendor).all()}
    return [
        SourceRow(
            kind="lead_time", vendor=vendors_by_id.get(r.vendor_id), ordered=r.ordered, received=r.received,
            lead_time_days=(r.received - r.ordered).days,
        )
        for r in rows
    ]


@app.get("/outcomes", response_model=OutcomesOut)
def list_outcomes(recent_months: int = 3, db: Session = Depends(get_db)) -> OutcomesOut:
    """Forecast vs actual per item-depot. WAPE comes from Agent 03's own backtest
    (held-out last 12 months) — the one genuinely out-of-sample accuracy figure
    this system has; bias compares the current forecast against the mean of the
    most recent real months on record, which is the closest available stand-in
    for "did the forecast match what actually happened" without years of
    historical forecast vintages to compare against realized actuals."""
    # .asc() for the nearest upcoming month — Round 4 R7 stores 12 per item-depot.
    forecasts = db.query(Forecast).order_by(Forecast.month.asc()).all()
    latest_by_key: dict[tuple[int, int], Forecast] = {}
    for f in forecasts:
        key = (f.item_id, f.depot_id)
        if key not in latest_by_key:
            latest_by_key[key] = f

    rows = []
    wapes = []
    for key, f in latest_by_key.items():
        recent_issues = (
            db.query(Issue)
            .filter_by(item_id=key[0], depot_id=key[1])
            .order_by(Issue.date.desc())
            .limit(recent_months)
            .all()
        )
        if not recent_issues:
            continue
        actual_mean = sum(i.qty for i in recent_issues) / len(recent_issues)
        bias_pct = round(100 * (f.p50 - actual_mean) / actual_mean, 1) if actual_mean else 0.0
        # Round 4 R6 made backtest_error hold MASE when available (unbounded,
        # different scale from WAPE) — the real WAPE for this metric comes from
        # the winning model's own candidate_scores entry, falling back to
        # backtest_error only for "analog" forecasts (no candidate_scores at all).
        row_wape = f.candidate_scores.get(f.model, {}).get("wape", f.backtest_error)
        wapes.append(row_wape)
        rows.append(
            OutcomeRow(
                item=f.item, depot=f.depot, forecast_p50=f.p50, actual_recent_mean=round(actual_mean, 1),
                wape=row_wape, bias_pct=bias_pct,
            )
        )

    overall_accuracy_pct = round(100 * (1 - (sum(wapes) / len(wapes))), 1) if wapes else 0.0
    overall_accuracy_pct = max(0.0, min(100.0, overall_accuracy_pct))
    return OutcomesOut(overall_accuracy_pct=overall_accuracy_pct, rows=rows)


def _csv_response(rows: list[dict], filename: str) -> Response:
    buffer = io.StringIO()
    if rows:
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return Response(content=buffer.getvalue(), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={filename}"})


@app.get("/exceptions.csv")
def export_exceptions_csv(db: Session = Depends(get_db)) -> Response:
    rows = db.query(Exception_).order_by(Exception_.days_left).all()
    data = [
        {
            "pl_number": e.item.pl_number,
            "description": e.item.description,
            "depot": e.depot.name,
            "priority": e.priority,
            "days_left": e.days_left,
            "reason": e.reason,
            "officer": _officer_for(e.depot.zone),
            "assignee": e.assignee or "",
            "status": e.status,
        }
        for e in rows
    ]
    return _csv_response(data, "exceptions.csv")


@app.get("/proposals.csv")
def export_proposals_csv(db: Session = Depends(get_db)) -> Response:
    rows = db.query(Proposal).filter(Proposal.status != "superseded").order_by(Proposal.land_by).all()
    data = [
        {
            "pl_number": p.item.pl_number,
            "depot": p.depot.name,
            "type": p.type,
            "qty": p.qty,
            "land_by": p.land_by.isoformat(),
            "source_depot": p.source_depot.name if p.source_depot else "",
            "status": p.status,
        }
        for p in rows
    ]
    return _csv_response(data, "proposals.csv")


@app.get("/proposals/{proposal_id}/draft-demand")
def draft_demand_csv(proposal_id: int, db: Session = Depends(get_db)) -> Response:
    """Phase 2 only — an iMMS-style draft demand CSV for an approved demand
    proposal. Nothing is written back to iMMS or anywhere else; this is a
    downloadable preview of what Phase 2's write-back would eventually submit."""
    if not settings.demand_proposal_write_enabled:
        raise HTTPException(status_code=403, detail="demand proposal write-back is disabled (DEMAND_PROPOSAL_WRITE_ENABLED=false)")

    proposal = db.get(Proposal, proposal_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="proposal not found")
    if proposal.type != "demand" or proposal.status != "approved":
        raise HTTPException(status_code=422, detail="draft demand requires an approved demand proposal")

    data = [
        {
            "pl_number": proposal.item.pl_number,
            "depot_code": proposal.depot.code,
            "qty": proposal.qty,
            "land_by": proposal.land_by.isoformat(),
            "requested_by": proposal.officer_decision or "",
            "reasons": proposal.reasons,
        }
    ]
    return _csv_response(data, f"draft-demand-{proposal_id}.csv")


@app.get("/runs")
def list_runs(limit: int = 10, db: Session = Depends(get_db)) -> list[dict]:
    # Over-fetch AgentRun rows (6 agents/run) so `limit` runs worth are available
    # after grouping, then trim to `limit` runs at the end.
    runs = db.query(AgentRun).order_by(AgentRun.started_at.desc()).limit(limit * 10).all()
    by_run_id: dict[str, list[AgentRun]] = {}
    for r in runs:
        by_run_id.setdefault(r.run_id, []).append(r)

    summaries = []
    for run_id, agents in by_run_id.items():
        started_at = min(a.started_at for a in agents)
        ended_ats = [a.ended_at for a in agents if a.ended_at is not None]
        all_ended = len(ended_ats) == len(agents)
        ended_at = max(ended_ats) if ended_ats else None
        duration_seconds = (ended_at - started_at).total_seconds() if all_ended else None
        if any(a.status == "failed" for a in agents):
            status = "failed"
        elif all_ended:
            status = "success"
        else:
            status = "running"
        summaries.append(
            {
                "run_id": run_id,
                "trigger": agents[0].trigger,
                "started_at": started_at,
                "ended_at": ended_at,
                "duration_seconds": duration_seconds,
                "status": status,
                "agents": [{"agent": a.agent, "status": a.status} for a in agents],
            }
        )
    summaries.sort(key=lambda s: s["started_at"], reverse=True)
    return summaries[:limit]


@app.get("/runs/{run_id}", response_model=list[NodeRunOut])
def run_detail(run_id: str, db: Session = Depends(get_db)) -> list[NodeRun]:
    nodes = db.query(NodeRun).filter_by(run_id=run_id).order_by(NodeRun.id).all()
    if not nodes:
        raise HTTPException(status_code=404, detail="run not found")
    return nodes


@app.get("/settings", response_model=SettingsOut)
def get_settings(db: Session = Depends(get_db)) -> dict:
    last_weekly = db.query(AgentRun).filter_by(trigger="weekly").order_by(AgentRun.started_at.desc()).first()
    last_daily = db.query(AgentRun).filter_by(trigger="daily").order_by(AgentRun.started_at.desc()).first()
    rules = load_rules()
    return {
        "service_level_by_criticality": {
            "vital": rules["service_level_vital"].value,
            "essential": rules["service_level_essential"].value,
            "desirable": rules["service_level_desirable"].value,
        },
        "review_period_months": rules["review_period_months"].value,
        "default_lot_size": 1,  # Item.lot_size column default, models.py
        "demand_proposal_write_enabled": settings.demand_proposal_write_enabled,
        "scheduler_enabled": settings.scheduler_enabled,
        "last_weekly_run_at": last_weekly.started_at if last_weekly else None,
        "last_daily_run_at": last_daily.started_at if last_daily else None,
    }


@app.get("/rules", response_model=list[RuleOut])
def list_rules() -> list[Rule]:
    return list(load_rules().values())


@app.get("/data-status", response_model=DataStatusOut)
def data_status() -> DataStatusOut:
    """Round 4 R10/R11: which data this instance is running on, and the last
    CSV import's result if `python -m sanchay import` has ever been run."""
    report: dict = {}
    if LAST_IMPORT_REPORT_PATH.exists():
        report = json.loads(LAST_IMPORT_REPORT_PATH.read_text())
    return DataStatusOut(
        data_mode=settings.data_mode,
        last_import_at=report.get("imported_at"),
        rows_ok=report.get("rows_ok", {}),
        rows_rejected=report.get("rows_rejected", {}),
    )


@app.get("/benchmark", response_model=BenchmarkOut)
def benchmark_summary() -> BenchmarkOut:
    """Round 4 R11: last `python -m sanchay benchmark carparts` run, re-read
    from docs/BENCHMARK.md rather than stored twice."""
    summary = read_benchmark_summary()
    if summary is None:
        raise HTTPException(status_code=404, detail="no benchmark run yet — run `python -m sanchay benchmark carparts`")
    return BenchmarkOut(**summary)


@app.post("/runs/weekly")
def trigger_weekly() -> dict:
    run_id = run_weekly()
    return {"run_id": run_id}


@app.post("/runs/daily")
def trigger_daily() -> dict:
    run_id = run_daily()
    return {"run_id": run_id}


@app.post("/bodham/ask", response_model=BodhamAskOut)
def bodham_ask(body: BodhamAskIn, db: Session = Depends(get_db)) -> BodhamAskOut:
    from sanchay.bodham import answer

    return answer(db, body.question)
