"""SQLAlchemy models — Section 3.6 of the master prompt.

Tables split into two groups:
- Source data (populated by seed.py, standing in for iMMS/UDM/IREPS/fleet extracts):
  Item, Depot, Vendor, StockPosition, Issue, Receipt, PurchaseOrder,
  LeadTimeObservation, FleetPlan, AacRecord.
- Agent outputs (populated by the agents in Phase 7):
  ItemProfile (A02), Forecast (A03), Policy (A04), Exception (A05),
  Proposal (A06), AgentRun/NodeRun (orchestrator), AuditLog (officer decisions).
"""

from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, Date, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sanchay.db import Base


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)
    pl_number: Mapped[str] = mapped_column(String, unique=True, index=True)
    description: Mapped[str] = mapped_column(String)
    category: Mapped[str] = mapped_column(String)
    criticality: Mapped[str] = mapped_column(String)  # vital | essential | desirable
    unit: Mapped[str] = mapped_column(String, default="nos")
    lot_size: Mapped[int] = mapped_column(default=1)  # recoupment quantities round to this many units
    unit_price: Mapped[float] = mapped_column(default=100.0)  # Round 4 R3: for ABC classification by issue value


class Depot(Base):
    __tablename__ = "depots"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    zone: Mapped[str] = mapped_column(String)
    type: Mapped[str] = mapped_column(String, default="wagon depot")
    lat: Mapped[float] = mapped_column(default=0.0)
    lng: Mapped[float] = mapped_column(default=0.0)


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    assumed_lead_time_days: Mapped[int] = mapped_column(default=45)


class StockPosition(Base):
    __tablename__ = "stock_positions"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    date: Mapped[dt.date] = mapped_column(Date)
    on_hand: Mapped[float]
    source_ref: Mapped[str] = mapped_column(String, default="iMMS")

    item: Mapped[Item] = relationship()
    depot: Mapped[Depot] = relationship()


class Issue(Base):
    __tablename__ = "issues"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    date: Mapped[dt.date] = mapped_column(Date)
    qty: Mapped[float]
    source_ref: Mapped[str] = mapped_column(String, default="UDM")
    # Ground truth only — ignored by every agent, read only by R5's detector-accuracy test.
    injected_fault: Mapped[str | None] = mapped_column(String, default=None)  # stockout_gap | wrong_entry

    item: Mapped[Item] = relationship()
    depot: Mapped[Depot] = relationship()


class Receipt(Base):
    __tablename__ = "receipts"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    date: Mapped[dt.date] = mapped_column(Date)
    qty: Mapped[float]
    source_ref: Mapped[str] = mapped_column(String, default="iMMS")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    po_no: Mapped[str] = mapped_column(String, unique=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"))
    qty: Mapped[float]
    due_date: Mapped[dt.date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String, default="open")  # open | late | received

    item: Mapped[Item] = relationship()
    depot: Mapped[Depot] = relationship()
    vendor: Mapped[Vendor] = relationship()


class LeadTimeObservation(Base):
    __tablename__ = "lead_time_observations"

    id: Mapped[int] = mapped_column(primary_key=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"))
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    ordered: Mapped[dt.date] = mapped_column(Date)
    received: Mapped[dt.date] = mapped_column(Date)


class FleetPlan(Base):
    __tablename__ = "fleet_plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    month: Mapped[dt.date] = mapped_column(Date)
    holdings: Mapped[int]
    overhauls: Mapped[int]


class AacRecord(Base):
    """The AAC currently on record (3-year average) — not the agent's proposal."""

    __tablename__ = "aac_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    year: Mapped[int]
    on_record_qty: Mapped[float]


# --------------------------------------------------------------------------
# Agent outputs
# --------------------------------------------------------------------------


class ItemProfile(Base):
    __tablename__ = "item_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    pattern: Mapped[str] = mapped_column(String)  # steady | seasonal | lumpy | new
    demand_class: Mapped[str] = mapped_column(String)
    drivers: Mapped[str] = mapped_column(String, default="")
    abc_class: Mapped[str] = mapped_column(String, default="D")  # A | B | C | D (Round 4 R3)
    annual_issue_value: Mapped[float] = mapped_column(default=0.0)  # unit_price x last-12-months issues


class Forecast(Base):
    __tablename__ = "forecasts"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    model: Mapped[str] = mapped_column(String)
    version: Mapped[int] = mapped_column(default=1)
    month: Mapped[dt.date] = mapped_column(Date)
    p50: Mapped[float]
    p10: Mapped[float]
    p90: Mapped[float]
    backtest_error: Mapped[float]
    confidence: Mapped[str] = mapped_column(String, default="normal")  # normal | low
    candidate_scores: Mapped[dict] = mapped_column(JSON, default=dict)  # {model: {"mase", "wape"}} — Round 4 R6

    item: Mapped[Item] = relationship()
    depot: Mapped[Depot] = relationship()


class Policy(Base):
    __tablename__ = "policies"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    service_level: Mapped[float]
    safety_stock: Mapped[float]
    reorder_point: Mapped[float]
    max_qty: Mapped[float]
    proposed_aac: Mapped[float]
    reason: Mapped[str] = mapped_column(String, default="")
    rule_ids: Mapped[list] = mapped_column(JSON, default=list)  # rulebook rule ids used to compute this policy
    lead_time_mean_days: Mapped[float] = mapped_column(default=45.0)  # stored so A05 can read it on daily-only runs

    item: Mapped[Item] = relationship()
    depot: Mapped[Depot] = relationship()


class Exception_(Base):
    """`Exception` shadows the builtin, hence the trailing underscore; table name is unaffected."""

    __tablename__ = "exceptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    days_left: Mapped[float]
    reason: Mapped[str] = mapped_column(String)
    priority: Mapped[str] = mapped_column(String)  # critical | warning | info
    status: Mapped[str] = mapped_column(String, default="open")  # open | in_progress | resolved
    assignee: Mapped[str | None] = mapped_column(String, default=None)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=_utcnow)

    item: Mapped[Item] = relationship()
    depot: Mapped[Depot] = relationship()


class Proposal(Base):
    __tablename__ = "proposals"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String)  # transfer | demand
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    qty: Mapped[float]
    land_by: Mapped[dt.date] = mapped_column(Date)
    source_depot_id: Mapped[int | None] = mapped_column(ForeignKey("depots.id"), default=None)
    reasons: Mapped[str] = mapped_column(String, default="")
    sources: Mapped[str] = mapped_column(String, default="")
    scenarios: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String, default="pending")  # pending | approved | changed | rejected
    officer_decision: Mapped[str | None] = mapped_column(String, default=None)
    decided_at: Mapped[dt.datetime | None] = mapped_column(DateTime, default=None)
    rule_ids: Mapped[list] = mapped_column(JSON, default=list)  # rulebook rule ids used to compute this proposal
    npq_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)  # demand proposals only — see compute_npq

    item: Mapped[Item] = relationship(foreign_keys=[item_id])
    depot: Mapped[Depot] = relationship(foreign_keys=[depot_id])
    source_depot: Mapped[Depot | None] = relationship(foreign_keys=[source_depot_id])


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String, index=True)
    agent: Mapped[str] = mapped_column(String)
    trigger: Mapped[str] = mapped_column(String)  # weekly | daily
    status: Mapped[str] = mapped_column(String, default="running")  # running | success | failed
    started_at: Mapped[dt.datetime] = mapped_column(DateTime, default=_utcnow)
    ended_at: Mapped[dt.datetime | None] = mapped_column(DateTime, default=None)
    notes: Mapped[str] = mapped_column(String, default="")


class NodeRun(Base):
    __tablename__ = "node_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String, index=True)
    agent: Mapped[str] = mapped_column(String)
    node: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="running")  # running | success | failed
    started_at: Mapped[dt.datetime] = mapped_column(DateTime, default=_utcnow)
    ended_at: Mapped[dt.datetime | None] = mapped_column(DateTime, default=None)
    rows_in: Mapped[int] = mapped_column(default=0)
    rows_out: Mapped[int] = mapped_column(default=0)
    notes: Mapped[str] = mapped_column(String, default="")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor: Mapped[str] = mapped_column(String, default="stores officer")
    action: Mapped[str] = mapped_column(String)
    entity_type: Mapped[str] = mapped_column(String)
    entity_id: Mapped[int]
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=_utcnow)
