from __future__ import annotations

import datetime as dt
from typing import Any

from pydantic import BaseModel


class DepotOut(BaseModel):
    id: int
    code: str
    name: str
    zone: str
    type: str
    lat: float
    lng: float

    model_config = {"from_attributes": True}


class ItemOut(BaseModel):
    id: int
    pl_number: str
    description: str
    category: str
    criticality: str
    unit: str

    model_config = {"from_attributes": True}


class ItemListRow(BaseModel):
    item: ItemOut
    depot_count: int
    worst_status: str


class ItemDepotStock(BaseModel):
    depot: DepotOut
    on_hand: float | None
    days_left: int | None
    status: str  # critical | warning | healthy | unknown (no forecast/policy yet)


class SummaryOut(BaseModel):
    cover_health_pct: float
    healthy_count: int
    warning_count: int
    critical_count: int
    total_count: int


class ExceptionOut(BaseModel):
    id: int
    item: ItemOut
    depot: DepotOut
    days_left: float
    reason: str
    priority: str
    status: str
    officer: str
    assignee: str | None
    created_at: dt.datetime

    model_config = {"from_attributes": True}


class ExceptionStatusUpdate(BaseModel):
    status: str  # open | in_progress | resolved
    assignee: str | None = None
    note: str | None = None


class ProposalOut(BaseModel):
    id: int
    type: str
    item: ItemOut
    depot: DepotOut
    qty: float
    land_by: dt.date
    source_depot: DepotOut | None
    reasons: str
    sources: str
    scenarios: dict
    status: str
    officer_decision: str | None
    rule_ids: list[str] = []
    npq_breakdown: dict = {}

    model_config = {"from_attributes": True}


class ForecastListRow(BaseModel):
    item: ItemOut
    depot: DepotOut
    model: str
    p50: float
    p10: float
    p90: float
    backtest_error: float
    confidence: str


class MonthlyForecastOut(BaseModel):
    month: dt.date
    p50: float
    p10: float
    p90: float


class ForecastHorizonOut(BaseModel):
    item: ItemOut
    depot: DepotOut
    model: str
    confidence: str
    candidate_scores: dict[str, dict[str, Any]]
    months: list[MonthlyForecastOut]


class PolicyListRow(BaseModel):
    item: ItemOut
    depot: DepotOut
    service_level: float
    safety_stock: float
    reorder_point: float
    max_qty: float
    proposed_aac: float
    aac_on_record: float | None
    rule_ids: list[str] = []


class DecisionIn(BaseModel):
    decision: str  # approve | change | reject
    note: str | None = None
    qty: float | None = None  # "change" only
    land_by: dt.date | None = None  # "change" only


class ItemCardOut(BaseModel):
    item: ItemOut
    depot: DepotOut
    on_hand: float | None
    forecast: dict | None
    policy: dict | None
    days_left: int | None
    proposals: list[ProposalOut]
    aac_on_record: float | None
    sources: list[str]
    abc_class: str | None


class NodeRunOut(BaseModel):
    id: int
    agent: str
    node: str
    status: str
    started_at: dt.datetime
    ended_at: dt.datetime | None
    rows_in: int
    rows_out: int
    notes: str

    model_config = {"from_attributes": True}


class RunOut(BaseModel):
    run_id: str
    agents: list[dict]


class BodhamAskIn(BaseModel):
    question: str


class BodhamAskOut(BaseModel):
    answer: str
    record_refs: list[dict]


class AuditLogOut(BaseModel):
    id: int
    actor: str
    action: str
    entity_type: str
    entity_id: int
    payload: dict
    created_at: dt.datetime

    model_config = {"from_attributes": True}


class SourceRow(BaseModel):
    kind: str  # issues | stock | po | lead_time
    date: dt.date | None = None
    qty: float | None = None
    source_ref: str | None = None
    flag: str | None = None
    on_hand: float | None = None
    po_no: str | None = None
    vendor: str | None = None
    due_date: dt.date | None = None
    status: str | None = None
    ordered: dt.date | None = None
    received: dt.date | None = None
    lead_time_days: int | None = None


class OutcomeRow(BaseModel):
    item: ItemOut
    depot: DepotOut
    forecast_p50: float
    actual_recent_mean: float
    wape: float
    bias_pct: float  # (forecast - actual) / actual, as a percentage; positive = over-forecasting


class OutcomesOut(BaseModel):
    overall_accuracy_pct: float
    rows: list[OutcomeRow]


class SettingsOut(BaseModel):
    service_level_by_criticality: dict[str, float]
    review_period_months: float
    default_lot_size: int
    demand_proposal_write_enabled: bool
    scheduler_enabled: bool
    last_weekly_run_at: dt.datetime | None
    last_daily_run_at: dt.datetime | None


class DataStatusOut(BaseModel):
    data_mode: str  # synthetic | benchmark | cris
    last_import_at: dt.datetime | None
    rows_ok: dict[str, int]
    rows_rejected: dict[str, int]


class BenchmarkOut(BaseModel):
    series_scored: int
    mean_mase: dict[str, float]
    win_counts: dict[str, int]


class RuleOut(BaseModel):
    id: str
    value: Any
    unit: str
    description: str
    status: str
    source_title: str
    source_url: str
    source_section: str
