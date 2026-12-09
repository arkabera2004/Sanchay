"""Agent 05 — Cover Monitor (daily). Seven nodes (Section 3.2)."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from sqlalchemy.orm import Session

from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.models import Exception_, Policy, PurchaseOrder, StockPosition
from sanchay.node import node, record


@dataclass
class CoverStatus:
    key: tuple[int, int]
    on_hand: float
    dues_before_stockout: float
    days_left: int
    below_reorder_point: bool


def priority_for_days_left(days_left: int) -> str:
    if days_left < 60:
        return "critical"
    if days_left < 120:
        return "warning"
    return "info"


@node("Agent 05", "Daily stock position")
def daily_stock_position(session: Session) -> dict[tuple[int, int], float]:
    today = dt.date.today()
    positions = session.query(StockPosition).filter(StockPosition.date <= today).all()
    latest: dict[tuple[int, int], StockPosition] = {}
    for p in positions:
        key = (p.item_id, p.depot_id)
        if key not in latest or p.date > latest[key].date:
            latest[key] = p
    result = {key: p.on_hand for key, p in latest.items()}
    record(rows_in=len(positions), rows_out=len(result))
    return result


@node("Agent 05", "Dues and pipeline")
def dues_pipeline(session: Session, days_left_estimate: dict[tuple[int, int], int]) -> dict[tuple[int, int], float]:
    today = dt.date.today()
    pos = session.query(PurchaseOrder).filter(PurchaseOrder.status != "received").all()
    dues: dict[tuple[int, int], float] = {}
    for po in pos:
        key = (po.item_id, po.depot_id)
        horizon = days_left_estimate.get(key, 0)
        arrives_in = (po.due_date - today).days
        if po.status == "open" and 0 <= arrives_in <= horizon:
            dues[key] = dues.get(key, 0.0) + po.qty
    record(rows_in=len(pos), rows_out=len(dues))
    return dues


def _days_of_cover(
    on_hand_by_key: dict[tuple[int, int], float],
    forecasts: dict[tuple[int, int], ForecastResult],
) -> dict[tuple[int, int], int]:
    result = {}
    for key, on_hand in on_hand_by_key.items():
        f = forecasts.get(key)
        daily_rate = (f.p50 / 30) if f and f.p50 else 1.0
        result[key] = round(on_hand / daily_rate) if daily_rate else 9999
    return result


@node("Agent 05", "Days of cover")
def days_of_cover(
    on_hand_by_key: dict[tuple[int, int], float],
    forecasts: dict[tuple[int, int], ForecastResult],
) -> dict[tuple[int, int], int]:
    result = _days_of_cover(on_hand_by_key, forecasts)
    record(rows_in=len(on_hand_by_key), rows_out=len(result))
    return result


@node("Agent 05", "Below reorder point?")
def below_reorder_point(
    on_hand_by_key: dict[tuple[int, int], float],
    policies: dict[tuple[int, int], Policy],
) -> list[tuple[int, int]]:
    below = [key for key, on_hand in on_hand_by_key.items() if key in policies and on_hand < policies[key].reorder_point]
    record(rows_in=len(on_hand_by_key), rows_out=len(below))
    return below


@node("Agent 05", "Surplus elsewhere")
def surplus_elsewhere(
    on_hand_by_key: dict[tuple[int, int], float],
    policies: dict[tuple[int, int], Policy],
) -> dict[tuple[int, int], float]:
    surplus = {}
    for key, on_hand in on_hand_by_key.items():
        policy = policies.get(key)
        if policy and on_hand > policy.reorder_point:
            surplus[key] = on_hand - policy.reorder_point
    record(rows_in=len(on_hand_by_key), rows_out=len(surplus))
    return surplus


@node("Agent 05", "Raise exception")
def raise_exceptions(
    session: Session,
    below: list[tuple[int, int]],
    days_left_by_key: dict[tuple[int, int], int],
    policies: dict[tuple[int, int], Policy],
) -> list[Exception_]:
    raised = []
    for key in below:
        days_left = days_left_by_key.get(key, 0)
        policy = policies[key]
        reason = f"on hand below reorder point ({policy.reorder_point:,.0f}); {days_left} days of cover left"
        existing = session.query(Exception_).filter_by(item_id=key[0], depot_id=key[1], status="open").one_or_none()
        priority = priority_for_days_left(days_left)
        if existing:
            existing.days_left = days_left
            existing.reason = reason
            existing.priority = priority
            raised.append(existing)
        else:
            exc = Exception_(item_id=key[0], depot_id=key[1], days_left=days_left, reason=reason, priority=priority, status="open")
            session.add(exc)
            raised.append(exc)
    session.commit()
    record(rows_in=len(below), rows_out=len(raised))
    return raised


@node("Agent 05", "Exception queue")
def rank_exception_queue(exceptions: list[Exception_]) -> list[Exception_]:
    priority_rank = {"critical": 0, "warning": 1, "info": 2}
    ranked = sorted(exceptions, key=lambda e: (priority_rank.get(e.priority, 3), e.days_left))
    record(rows_in=len(exceptions), rows_out=len(ranked))
    return ranked


def run(
    session: Session,
    forecasts: dict[tuple[int, int], ForecastResult],
    policies: dict[tuple[int, int], Policy],
) -> tuple[list[Exception_], dict[tuple[int, int], int], dict[tuple[int, int], float]]:
    on_hand_by_key = daily_stock_position(session)
    days_left_estimate = days_of_cover(on_hand_by_key, forecasts)
    dues = dues_pipeline(session, days_left_estimate)
    on_hand_with_dues = {key: on_hand + dues.get(key, 0.0) for key, on_hand in on_hand_by_key.items()}
    days_left_by_key = _days_of_cover(on_hand_with_dues, forecasts)
    below = below_reorder_point(on_hand_by_key, policies)
    surplus = surplus_elsewhere(on_hand_by_key, policies)
    raised = raise_exceptions(session, below, days_left_by_key, policies)
    queue = rank_exception_queue(raised)
    return queue, days_left_by_key, surplus
