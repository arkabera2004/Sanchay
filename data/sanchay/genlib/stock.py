"""Stock simulation under an old-style AAC reorder rule (Board 5 S2.11-S2.13).

Month by month: opening stock + receipts - issues = closing stock. Issues
stop at zero (lost demand goes to groundtruth_events, ~4% of pair-months).
Orders are raised once stock drops to the old reorder point (a flat multiple
of AAC/12, not the new safety-stock formula) and received after the
assigned vendor's own lead-time distribution, including its late share.
"""

from __future__ import annotations

import calendar
import datetime as dt
import random
from dataclasses import dataclass, field


@dataclass
class Order:
    po_no: str
    pl_number: str
    depot_code: str
    vendor_name: str
    qty: float
    ordered_on: dt.date
    promised_on: dt.date
    due_on: dt.date  # actual/expected arrival after the vendor's own lead time
    received_on: dt.date | None = None
    received_qty: float = 0.0
    status: str = "open"


@dataclass
class StockSim:
    monthend: dict[tuple[str, str], list[float]] = field(default_factory=dict)
    days_at_zero: dict[tuple[str, str], list[int]] = field(default_factory=dict)
    orders: list[Order] = field(default_factory=list)
    receipts: list[dict] = field(default_factory=list)
    groundtruth_events: list[dict] = field(default_factory=list)
    stock_today: dict[tuple[str, str], float] = field(default_factory=dict)


def _days_at_zero_in_month(opening: float, daily_rate: float, days_in_month: int, receipt_day: int | None, receipt_qty: float) -> int:
    """How many of this month's days the running balance sat at zero,
    given a uniform daily depletion rate and (if any) one receipt landing
    on `receipt_day`. A day-level approximation over the month-level sim's
    own opening/receipt/demand numbers, not a full daily re-simulation."""
    if daily_rate <= 0:
        return 0
    balance = opening
    zero_days = 0
    for day in range(days_in_month):
        if receipt_day == day:
            balance += receipt_qty
        balance -= daily_rate
        if balance <= 0:
            zero_days += 1
            balance = 0.0
    return zero_days


def _vendor_for_item(rng: random.Random, item, vendors_by_group: dict) -> object:
    candidates = vendors_by_group.get(item.vendor_group) or []
    if not candidates:
        return None
    # Deterministic per item: pick by a stable hash-like index, not a fresh draw,
    # so the same item always orders from the same vendor.
    idx = sum(ord(c) for c in item.pl_number) % len(candidates)
    return candidates[idx]


def simulate_stock(
    pairs: list,
    series: dict[tuple[str, str], list[float]],
    months: list[dt.date],
    items_by_pl: dict,
    vendors_by_group: dict,
    rng: random.Random,
) -> StockSim:
    sim = StockSim()
    po_counter = 0

    for pair in pairs:
        key = (pair.pl_number, pair.depot_code)
        item = items_by_pl[pair.pl_number]
        vendor = _vendor_for_item(rng, item, vendors_by_group)
        monthly_aac = max(pair.aac_on_record / 12, 1.0)
        lead_time_months = (vendor.mean_lead_time_days / 30) if vendor else 2.0
        # Old-style flat buffer, but it has to at least cover the vendor's own
        # lead time plus margin, or every pair with a slow vendor stocks out
        # on nearly every cycle.
        reorder_point = monthly_aac * (lead_time_months * rng.uniform(0.95, 1.3) + rng.uniform(0.3, 1.0))
        order_qty = monthly_aac * (lead_time_months + rng.uniform(7, 11))

        stock = reorder_point * rng.uniform(1.0, 2.0)
        pending: Order | None = None
        monthend_values = []
        days_at_zero_values = []

        for month, demand in zip(months, series[key], strict=True):
            opening = stock
            days_in_month = calendar.monthrange(month.year, month.month)[1]
            receipt_day, receipt_qty = None, 0.0

            if pending and month >= pending.due_on:
                received_qty = pending.qty * rng.uniform(0.97, 1.0)
                receipt_day = max(0, min(days_in_month - 1, (pending.due_on - month).days))
                receipt_qty = received_qty
                stock += received_qty
                pending.received_on = pending.due_on
                pending.received_qty = round(received_qty)
                pending.status = "closed"
                # ~55% of orders arrive as two part-deliveries (common for
                # bulk orders) rather than one lot — this is what brings
                # imms_receipts.csv up to roughly 2x the order count.
                n_parts = 3 if rng.random() < 0.3 else 2
                shares = [rng.random() for _ in range(n_parts)]
                total_share = sum(shares)
                remaining = pending.received_qty
                for i, share in enumerate(shares):
                    part_qty = round(pending.received_qty * share / total_share) if i < n_parts - 1 else remaining
                    remaining -= part_qty
                    sim.receipts.append({
                        "po_no": pending.po_no, "pl_number": pair.pl_number, "depot_code": pair.depot_code,
                        "received_on": (pending.due_on + dt.timedelta(days=rng.randint(0, 12))).isoformat(),
                        "qty": part_qty,
                    })
                pending = None

            available = stock
            issued = min(demand, available)
            if demand > available:
                sim.groundtruth_events.append({
                    "pl_number": pair.pl_number, "depot_code": pair.depot_code, "month": month.isoformat(),
                    "type": "lost_demand", "lost_qty": round(demand - available, 1),
                })
            stock = max(0.0, stock - issued)
            monthend_values.append(round(stock))
            days_at_zero_values.append(
                _days_at_zero_in_month(opening, demand / days_in_month, days_in_month, receipt_day, receipt_qty)
            )

            if stock <= reorder_point and pending is None and vendor is not None:
                po_counter += 1
                po_no = f"PO-{po_counter:05d}"
                lead = max(5, rng.gauss(vendor.mean_lead_time_days, vendor.lead_time_spread_days))
                is_late = rng.random() < vendor.late_share
                overrun = rng.uniform(5, 35) if is_late else 0
                ordered_on = month
                promised_on = ordered_on + dt.timedelta(days=round(lead))
                due_on = promised_on + dt.timedelta(days=round(overrun))
                pending = Order(
                    po_no=po_no, pl_number=pair.pl_number, depot_code=pair.depot_code,
                    vendor_name=vendor.name, qty=order_qty, ordered_on=ordered_on,
                    promised_on=promised_on, due_on=due_on,
                )
                sim.orders.append(pending)

        sim.monthend[key] = monthend_values
        sim.days_at_zero[key] = days_at_zero_values
        sim.stock_today[key] = monthend_values[-1] if monthend_values else 0.0

        if pending is not None and pending.status == "open":
            pending.status = "open" if pending.due_on > months[-1] else "overdue"

    return sim
