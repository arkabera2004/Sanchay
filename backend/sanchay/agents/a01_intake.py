"""Agent 01 — Data Intake. Six nodes (Section 3.2).

Stands in for nightly extracts from iMMS/UDM/IREPS/fleet systems — reads
from the tables seed.py populates, never a live transaction table.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from sqlalchemy.orm import Session

from sanchay.models import AacRecord, FleetPlan, Issue, PurchaseOrder, Receipt, StockPosition
from sanchay.node import node, record


@dataclass
class ItemDepotPair:
    item_id: int
    depot_id: int


@node("Agent 01", "Weekly trigger")
def weekly_trigger(trigger: str) -> dt.date:
    today = dt.date.today()
    record(rows_in=0, rows_out=1, notes=f"trigger={trigger}")
    return today


@node("Agent 01", "iMMS (stock, AAC, receipts, issues)")
def pull_imms(session: Session) -> dict:
    stock = session.query(StockPosition).all()
    aac = session.query(AacRecord).all()
    receipts = session.query(Receipt).all()
    record(rows_out=len(stock) + len(aac) + len(receipts))
    return {"stock": stock, "aac": aac, "receipts": receipts}


@node("Agent 01", "UDM (issues at point of use)")
def pull_udm(session: Session) -> list[Issue]:
    issues = session.query(Issue).all()
    record(rows_out=len(issues))
    return issues


@node("Agent 01", "IREPS (orders, dues, delivery dates)")
def pull_ireps(session: Session) -> list[PurchaseOrder]:
    pos = session.query(PurchaseOrder).all()
    record(rows_out=len(pos))
    return pos


@node("Agent 01", "Fleet and schedules (holdings, overhaul plans)")
def pull_fleet(session: Session) -> list[FleetPlan]:
    plans = session.query(FleetPlan).all()
    record(rows_out=len(plans))
    return plans


@node("Agent 01", "Item and depot model")
def build_item_depot_model(session: Session) -> list[ItemDepotPair]:
    """One record per PL number and depot — the working set every later agent iterates."""
    rows = session.query(StockPosition.item_id, StockPosition.depot_id).distinct().all()
    pairs = [ItemDepotPair(item_id=r[0], depot_id=r[1]) for r in rows]
    record(rows_in=len(rows), rows_out=len(pairs))
    return pairs


def run(session: Session, trigger: str = "weekly") -> list[ItemDepotPair]:
    weekly_trigger(trigger)
    pull_imms(session)
    pull_udm(session)
    pull_ireps(session)
    pull_fleet(session)
    return build_item_depot_model(session)
