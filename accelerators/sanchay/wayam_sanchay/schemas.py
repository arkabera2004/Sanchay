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


class RunOut(BaseModel):
    run_id: str
    status: Literal["done", "paused", "failed"]
    step: str | None = None
    error: str | None = None


class SourceFreshness(BaseModel):
    name: str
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


class ExceptionsOut(BaseModel):
    total: int
    summary: ExceptionsSummary
    page: int
    page_size: int
    rows: list[ExceptionRow]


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


class HomeOut(BaseModel):
    week_of: str | None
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
