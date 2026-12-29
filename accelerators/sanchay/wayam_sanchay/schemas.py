"""Pydantic response/request models for the /sanchay API (Board 3 ·
API). One model per endpoint shape - built by hand from the dict rows
`store.py`'s plain sqlite3 connection returns, not `from_attributes`,
since there's no ORM layer underneath to read attributes off.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class RunCreateRequest(BaseModel):
    workspace: str = Field(min_length=1)
    params: dict = Field(default_factory=dict)
    run_cap_usd: float | None = Field(default=None, ge=0)
    auto_approve: bool = False
    # Set to retry a specific failed run from its failed step, reusing
    # that run's own params (R-UI-S13 "Retry from <step>").
    run_id: str | None = None


class RunOut(BaseModel):
    run_id: str
    status: Literal["done", "paused", "failed"]
    step: str | None = None
    error: str | None = None


class SourceFreshness(BaseModel):
    key: str
    display_name: str
    last_extract: str | None = None
    rows: int | None = None
    stale: bool = False


class SnapshotOut(BaseModel):
    as_of: str | None
    sources: list[SourceFreshness]


class DecideFirstItem(BaseModel):
    proposal_id: int
    pl_number: str
    description: str
    depot_code: str
    days_left: float
    criticality: str
    tags: list[str]


class DepotCount(BaseModel):
    depot_code: str
    count: int
    items_held: int


class WhatChangedThisWeek(BaseModel):
    aac_moved_count: int
    lead_time_grew_vendor_count: int
    donor_depot_count: int
    low_confidence_count: int


class ExceptionRow(BaseModel):
    proposal_id: int | None
    pl_number: str
    description: str
    depot_code: str
    days_left: float
    on_hand: float
    reorder_point: float
    forecast_next_month: float
    open_order_date: str | None
    open_order_status: Literal["none", "on_time", "late"]
    open_order_late_days: int | None
    why: str
    tags: list[str]


class ExceptionsSummary(BaseModel):
    under_30_days: int
    safety: int
    transfer_possible: int
    waiting_on_order: int
    low_confidence: int


class ClosestToReorderRow(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    days_of_cover: float
    days_until_reorder: float


class ExceptionsOut(BaseModel):
    total: int
    summary: ExceptionsSummary
    page: int
    page_size: int
    rows: list[ExceptionRow]
    items_checked: int = 0
    checked_at: str | None = None
    closest_to_reorder: list[ClosestToReorderRow] = []


class ItemRow(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    pattern: str
    criticality: str
    forecast_next_month: float
    sparkline: list[float]
    aac_on_record: float | None
    proposed_aac: float
    aac_change_pct: float | None
    safety_stock: float
    days_of_cover: float
    confidence_band: str


class ItemsOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[ItemRow]


class SeriesPoint(BaseModel):
    month: str
    actual: float | None = None
    forecast: float | None = None
    q10: float | None = None
    q90: float | None = None


class SimilarItemOut(BaseModel):
    pl_number: str
    description: str
    similarity_pct: float
    same_wagon_use: bool
    same_family: bool
    same_vendor_group: bool
    reason: str
    history: list[SeriesPoint]


class ItemDetailOut(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    criticality: str
    pattern: str
    confidence_band: str
    confidence_reasons: list[str] = []
    tags: list[str]
    aac_on_record_monthly: float | None
    history: list[SeriesPoint]
    forecast: list[SeriesPoint]
    next_month_forecast: float
    next_month_range_low: float
    next_month_range_high: float
    model: str
    backtest_accuracy_pct: float
    on_hand: float
    reorder_point: float
    safety_stock: float
    days_of_cover: float
    aac_on_record: float | None
    proposed_aac: float
    aac_change_pct: float | None
    aac_reasons: list[str]
    open_order_qty: float | None
    open_order_date: str | None
    open_order_status: Literal["none", "on_time", "late"]
    open_order_late_days: int | None
    drivers: dict[str, float]
    similar_item: SimilarItemOut | None = None


class ReviewedRequest(BaseModel):
    actor: str = Field(min_length=1)


class ProposalOptionOut(BaseModel):
    label: str
    days_without_stock_low: float
    days_without_stock_high: float
    cost_now: float
    wagons_held_up: int
    risk: str
    recommended: bool


class ProposalReasonOut(BaseModel):
    source: str
    text: str
    record_ref: str


class ProposalCommentOut(BaseModel):
    author: str
    text: str
    created_at: str


class ProposalListRow(BaseModel):
    id: int
    pl_number: str
    description: str
    depot_code: str
    status: str
    transfer_qty: float
    transfer_from_depot: str | None
    demand_qty: float
    created_at: str
    decided_by: str | None
    decided_at: str | None


class ProposalsOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[ProposalListRow]


class ProposalRightsOut(BaseModel):
    can_decide: bool
    can_comment: bool
    reason: str


class ProposalDetailOut(BaseModel):
    id: int
    pl_number: str
    description: str
    depot_code: str
    status: str
    created_at: str
    decided_by: str | None
    decided_at: str | None
    decision_reason: str | None
    transfer_qty: float
    transfer_from_depot: str | None
    demand_qty: float
    options: list[ProposalOptionOut]
    reasons: list[ProposalReasonOut]
    comments: list[ProposalCommentOut]
    rights: ProposalRightsOut


class DecideRequest(BaseModel):
    decision: Literal["approve", "change", "reject"]
    transfer_qty: float | None = Field(default=None, ge=0)
    demand_qty: float | None = Field(default=None, ge=0)
    note: str = ""
    reject_reason: str | None = None
    checked: bool = False
    actor: str = Field(min_length=1)


class DraftRequest(BaseModel):
    transfer_qty: float = Field(ge=0)
    demand_qty: float = Field(ge=0)
    actor: str = Field(min_length=1)


class UndoRequest(BaseModel):
    actor: str = Field(min_length=1)


class CommentRequest(BaseModel):
    author: str = Field(min_length=1)
    text: str = Field(min_length=1)


class DepotCard(BaseModel):
    depot_code: str
    name: str
    items_held: int
    median_days_of_cover: float
    below_reorder_count: int
    surplus_count: int


class TransferOpportunity(BaseModel):
    proposal_id: int
    pl_number: str
    description: str
    from_depot: str
    to_depot: str
    quantity: float
    days_of_cover_gained: float


class DepotsOut(BaseModel):
    cards: list[DepotCard]
    transfer_opportunities: list[TransferOpportunity]


class AccuracyWeekPoint(BaseModel):
    month: str
    sanchay_accuracy_pct: float
    aac_accuracy_pct: float


class AccuracyMiss(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    month: str
    actual: float
    forecast: float
    abs_error_pct: float


class PatternAccuracy(BaseModel):
    pattern: str
    pairs_scored: int
    accuracy_pct: float
    aac_accuracy_pct: float


class AccuracyOut(BaseModel):
    weeks: int
    sanchay_accuracy_pct: float
    aac_accuracy_pct: float
    pairs_scored: int
    bias_pct: float
    low_confidence_count: int
    series: list[AccuracyWeekPoint]
    largest_misses: list[AccuracyMiss]
    by_pattern: list[PatternAccuracy]


class PolicyOut(BaseModel):
    policy: dict
    change_history: list[dict]


class PolicyDraftRequest(BaseModel):
    service_level_by_criticality: dict[str, float] | None = None
    max_cover_days_by_criticality: dict[str, int] | None = None
    actor: str = Field(min_length=1)


class PolicyDraftOut(BaseModel):
    id: int
    status: str
    service_level_by_criticality: dict[str, float]
    max_cover_days_by_criticality: dict[str, int]
    created_at: str


class PolicyPreviewOut(BaseModel):
    items_changed: int
    safety_stock_total_before: float
    safety_stock_total_after: float
    safety_stock_pct_change: float
    items_newly_below_reorder_point: int
    stock_value_delta_rs: float


class SourceCard(BaseModel):
    key: str
    name: str
    description: str
    method: str
    connected: bool
    last_extract: str | None
    rows_read: int | None


class LinkedTool(BaseModel):
    name: str
    description: str
    linked: bool = True


class ExtractHistoryRow(BaseModel):
    ts: str
    source: str
    rows: int
    duration_sec: float
    result: str
    note: str


class SourcesOut(BaseModel):
    sources: list[SourceCard]
    linked_tools: list[LinkedTool]
    extract_history: list[ExtractHistoryRow]


class TestConnectionOut(BaseModel):
    source: str
    ok: bool
    rows: int | None
    detail: str


class ExtractNowRequest(BaseModel):
    actor: str = Field(min_length=1)


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    pl_number: str = Field(min_length=1)
    depot_code: str = Field(min_length=1)


class AskSource(BaseModel):
    source: str
    text: str


class AskOut(BaseModel):
    answer: str
    used_llm: bool
    figures: dict
    sources: list[AskSource]
    follow_ups: list[str]
    proposal_id: int | None


class HomeOut(BaseModel):
    week_of: str | None
    sanchay_accuracy_pct_12w: float
    aac_accuracy_pct_12w: float
    items_checked: int
    depots_checked: int
    items_at_risk: int
    decisions_needed: int
    under_30_days_count: int
    run_finished_at: str | None
    median_days_of_cover: float
    median_days_of_cover_safety: float
    proposals_waiting: int
    proposals_waiting_demands: int
    proposals_waiting_transfers: int
    decide_first: list[DecideFirstItem]
    decide_first_more_count: int
    what_changed_this_week: WhatChangedThisWeek
    exceptions_by_depot: list[DepotCount]


# --- Analytics (docs/sanchay/analytics/DESIGN.md) ---

class InventoryBands(BaseModel):
    healthy: int
    at_risk: int
    surplus: int
    non_moving: int


class InventoryMonthPoint(BaseModel):
    month: str
    value: float


class InventoryDepotCritPoint(BaseModel):
    depot_code: str
    criticality: str
    value: float


class SurplusRow(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    surplus_qty: float
    value: float
    needy_depot: str | None


class NonMovingRow(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    months_since_last_issue: int | None
    value: float
    action: str


class TopSurplusOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[SurplusRow]


class NonMovingOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[NonMovingRow]


class InventoryOut(BaseModel):
    stock_value: float
    stock_turns: float
    surplus_value: float
    non_moving_value: float
    stock_value_by_month: list[InventoryMonthPoint]
    stock_value_by_depot: list[InventoryDepotCritPoint]
    bands: InventoryBands
    top_surplus: TopSurplusOut
    non_moving: NonMovingOut


class AbcVedCell(BaseModel):
    abc: str
    ved: str
    count: int
    value: float


class AbcVedStatCard(BaseModel):
    count: int
    value: float


class AbcVedStatCards(BaseModel):
    a_items: AbcVedStatCard
    v_items: AbcVedStatCard
    av_items: AbcVedStatCard
    cd_items: AbcVedStatCard


class AbcVedRow(BaseModel):
    pl_number: str
    description: str
    family: str
    abc_class: str
    ved_class: str
    annual_value: float
    service_level: float | None
    review_period: str | None
    stock_value: float


class AbcVedTableOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[AbcVedRow]


class AbcVedOut(BaseModel):
    matrix: list[AbcVedCell]
    stat_cards: AbcVedStatCards
    control_guide: dict[str, str]
    table: AbcVedTableOut


class FamilyMonthPoint(BaseModel):
    family: str
    month: str
    qty: float


class SeasonalityPoint(BaseModel):
    family: str
    calendar_month: int
    index: float


class WagonsPoint(BaseModel):
    depot_code: str
    value: float


class MoverRow(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    last_6mo: float
    prior_6mo: float
    change_pct: float


class LevelShiftRow(BaseModel):
    pl_number: str
    description: str
    depot_code: str
    shift_pct: float
    note: str


class MoversOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[MoverRow]


class LevelShiftsOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[LevelShiftRow]


class PatternCounts(BaseModel):
    Seasonal: int = 0
    Lumpy: int = 0
    Steady: int = 0
    New: int = 0


class FamilySummaryRow(BaseModel):
    family: str
    issues_12mo: float
    share_pct: float
    change_pct: float
    peak_month: str | None
    sparkline: list[float]


class ConsumptionOut(BaseModel):
    issues_value_12mo: float
    growth_pct: float
    pattern_counts: PatternCounts
    by_family_month: list[FamilyMonthPoint]
    seasonality: list[SeasonalityPoint]
    issues_per_100_wagons: list[WagonsPoint]
    families_summary: list[FamilySummaryRow]
    movers: MoversOut
    level_shifts: LevelShiftsOut


class VendorScoreRow(BaseModel):
    vendor_name: str
    vendor_group: str
    orders_count: int
    value: float
    delivered_within_window_pct: float
    avg_delay_days: float
    real_lt_vs_promised: float
    band: str
    trend_pct: float


class ScorecardOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[VendorScoreRow]


class PromisedVsActualPoint(BaseModel):
    promised_days: float
    actual_days: float


class OnTimeQuarterPoint(BaseModel):
    quarter: str
    delivered_within_window_pct: float


class SingleSourceRow(BaseModel):
    pl_number: str
    description: str
    vendor_group: str
    vendor_name: str


class SingleSourceOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[SingleSourceRow]


class VendorsOut(BaseModel):
    delivered_within_window_pct: float
    avg_delay_days: float
    avg_real_lead_time_days: float
    unreliable_share: float
    scorecard: ScorecardOut
    promised_vs_actual: list[PromisedVsActualPoint]
    on_time_by_quarter: list[OnTimeQuarterPoint]
    single_source: SingleSourceOut


class CountValue(BaseModel):
    count: int
    value: float


class AgeingBucket(BaseModel):
    bucket: str
    count: int
    value: float


class ValueDueMonthPoint(BaseModel):
    month: str
    value: float


class AtRiskRow(BaseModel):
    po_no: str
    pl_number: str
    description: str
    depot_code: str
    vendor_name: str
    due_on: str
    days_late: int
    days_of_cover: float | None
    gap_days: float | None
    proposal_id: int | None


class AtRiskOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[AtRiskRow]


class OrdersFunnel(BaseModel):
    drafted: int
    approved: int
    demand_raised: int


class OrdersOut(BaseModel):
    open_orders: CountValue
    overdue: CountValue
    lands_after_stockout_count: int
    ageing: list[AgeingBucket]
    value_due_by_month: list[ValueDueMonthPoint]
    at_risk: AtRiskOut
    funnel: OrdersFunnel


class ByWeekPoint(BaseModel):
    week: str
    approved: int
    changed: int
    rejected: int


class RejectReasonRow(BaseModel):
    reason: str
    count: int


class ImpactAccuracyByPattern(BaseModel):
    pattern: str
    sanchay_accuracy_pct: float
    aac_accuracy_pct: float


class AacChangeValue(BaseModel):
    buy_more: float
    buy_less: float


class ByDepotImpactRow(BaseModel):
    depot_code: str
    proposals: int
    approval_pct: float
    median_decide_hours: float | None
    value_approved: float


class ByDepotImpactOut(BaseModel):
    total: int
    page: int
    page_size: int
    rows: list[ByDepotImpactRow]


class ImpactOut(BaseModel):
    decided_count: int
    approval_rate: float
    median_decide_hours: float | None
    moved_out_of_30d_count: int
    by_week: list[ByWeekPoint]
    reject_reasons: list[RejectReasonRow]
    accuracy_by_pattern: list[ImpactAccuracyByPattern]
    aac_change_value: AacChangeValue
    by_depot: ByDepotImpactOut


class AnalyticsRefreshOut(BaseModel):
    refreshed_at: str
    rows_by_table: dict[str, int]
