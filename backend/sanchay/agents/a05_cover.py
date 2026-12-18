"""Agent 05 — Cover Monitor (daily). Seven nodes (Section 3.2)."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from sqlalchemy.orm import Session

from sanchay.agents.a02_profiler import coverage_months_for_abc
from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.models import Exception_, Item, ItemProfile, Policy, PurchaseOrder
from sanchay.node import node, record
from sanchay.queries import latest_stock_positions
from sanchay.rules import get_rule


@dataclass
class CoverStatus:
    key: tuple[int, int]
    on_hand: float
    dues_before_stockout: float
    days_left: int
    below_reorder_point: bool


def classify_priority(days_left: int, lead_time_mean_days: float, coverage_months: float, is_safety_item: bool) -> str:
    """Round 4 R4: priority from real lead-time/coverage math, not fixed 60/120-day cutoffs.

    `is_safety_item` means vital-criticality — the rulebook doesn't define "safety item"
    beyond the `safety_item_nil_rule` threshold itself, so vital is the working definition
    here (vital items are the ones a railway would call safety-critical), logged in
    docs/DECISIONS.md.
    """
    safety_floor_days = get_rule("safety_item_nil_rule").value * 30
    if days_left < lead_time_mean_days or (is_safety_item and days_left < safety_floor_days):
        return "critical"
    if days_left < lead_time_mean_days + (coverage_months * 30) / 2:
        return "warning"
    return "info"


@node("Agent 05", "Daily stock position")
def daily_stock_position(session: Session) -> dict[tuple[int, int], float]:
    result = latest_stock_positions(session)
    record(rows_out=len(result))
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
    forecasts: dict[tuple[int, int], ForecastResult],
) -> dict[tuple[int, int], float]:
    """Round 4 R9: a donor depot must keep at least ROP + transfer_donor_margin
    (months of its own p50 demand) after sourcing a transfer — surplus is only
    what's left above that floor, not just above the bare reorder point."""
    margin_months = get_rule("transfer_donor_margin").value
    surplus = {}
    for key, on_hand in on_hand_by_key.items():
        policy = policies.get(key)
        if not policy:
            continue
        forecast = forecasts.get(key)
        margin_qty = margin_months * (forecast.p50 if forecast else 0.0)
        available = on_hand - policy.reorder_point - margin_qty
        if available > 0:
            surplus[key] = available
    record(rows_in=len(on_hand_by_key), rows_out=len(surplus))
    return surplus


@node("Agent 05", "Raise exception")
def raise_exceptions(
    session: Session,
    below: list[tuple[int, int]],
    days_left_by_key: dict[tuple[int, int], int],
    policies: dict[tuple[int, int], Policy],
) -> list[Exception_]:
    item_ids = {key[0] for key in below}
    criticality_by_item = {i.id: i.criticality for i in session.query(Item).filter(Item.id.in_(item_ids)).all()}
    abc_by_key = {
        (p.item_id, p.depot_id): p.abc_class
        for p in session.query(ItemProfile).filter(ItemProfile.item_id.in_(item_ids)).all()
    }

    raised = []
    for key in below:
        days_left = days_left_by_key.get(key, 0)
        policy = policies[key]
        lt_mean = policy.lead_time_mean_days
        coverage_months = coverage_months_for_abc(abc_by_key.get(key, "D"))
        is_safety_item = criticality_by_item.get(key[0]) == "vital"
        priority = classify_priority(days_left, lt_mean, coverage_months, is_safety_item)
        reason = f"cover {days_left} days vs lead time {lt_mean:.0f} days; on hand below reorder point ({policy.reorder_point:,.0f})"
        existing = session.query(Exception_).filter_by(item_id=key[0], depot_id=key[1], status="open").one_or_none()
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
) -> tuple[list[Exception_], dict[tuple[int, int], int], dict[tuple[int, int], float], dict[tuple[int, int], float]]:
    on_hand_by_key = daily_stock_position(session)
    days_left_estimate = days_of_cover(on_hand_by_key, forecasts)
    dues = dues_pipeline(session, days_left_estimate)
    on_hand_with_dues = {key: on_hand + dues.get(key, 0.0) for key, on_hand in on_hand_by_key.items()}
    days_left_by_key = _days_of_cover(on_hand_with_dues, forecasts)
    below = below_reorder_point(on_hand_by_key, policies)
    surplus = surplus_elsewhere(on_hand_by_key, policies, forecasts)
    raised = raise_exceptions(session, below, days_left_by_key, policies)
    queue = rank_exception_queue(raised)
    return queue, days_left_by_key, surplus, dues
