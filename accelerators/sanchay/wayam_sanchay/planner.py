"""Recoupment planner (Board 3 S5.12-S5.13): net need, transfer sizing,
and Sankalp-priced options for each exception - Sankalp itself isn't
reachable in this build, so every cost/wagon figure here is the
fallback estimate Board 3 asks for, explicitly marked "estimate."
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class ProposalOption:
    label: str
    days_without_stock_low: float
    days_without_stock_high: float
    cost_now: float
    wagons_held_up: int
    risk: str
    recommended: bool = False
    source: str = "estimate"


@dataclass
class RecoupmentProposal:
    pl_number: str
    depot_code: str
    transfer_qty: float
    transfer_from_depot: str | None
    demand_qty: float
    options: list[ProposalOption] = field(default_factory=list)
    reasons: list[dict] = field(default_factory=list)


def estimate_cost_now(qty: float, unit_rate_rs: float) -> float:
    """qty x the item's own unit rate - the cost of ordering/holding
    that much more stock right now."""
    return qty * unit_rate_rs


TRANSFER_COST_FRACTION = 0.05  # an intra-network move's logistics cost as a share of the item's own value - an estimate, not a real freight rate.


def estimate_transfer_cost(transfer_qty: float, unit_rate_rs: float) -> float:
    """A rough logistics-cost stand-in for moving `transfer_qty` units
    between depots - Sankalp itself would price the actual route; this
    assumes a flat 5% of the stock's own value."""
    return transfer_qty * unit_rate_rs * TRANSFER_COST_FRACTION


def estimate_wagons_held_up(net_need: float, pack_size: int) -> int:
    """A rough stand-in for Sankalp's own wagons-held-up figure: the
    data contract has no per-wagon parts-consumption rate, so this
    assumes one wagon per pack of shortage - explicitly an estimate,
    not a real workshop count."""
    if net_need <= 0:
        return 0
    return max(1, math.ceil(net_need / max(pack_size, 1)))


def days_without_stock(cover: float, lead_time_days: float, sd_lead_time_days: float) -> tuple[float, float]:
    """(low, high) days the pair runs out before a new order could
    land, bracketing the lead time's own spread."""
    low = max(0.0, lead_time_days - sd_lead_time_days - cover)
    high = max(0.0, lead_time_days + sd_lead_time_days - cover)
    return low, high


TRANSFER_LEAD_DAYS = 3  # an intra-network transfer lands far faster than a fresh PO - an estimate, not measured.


def _risk_from_days(days_high: float) -> str:
    if days_high < 15:
        return "low"
    if days_high < 30:
        return "medium"
    return "high"


def build_options(
    transfer_qty: float, demand_qty: float, unit_rate_rs: float, pack_size: int,
    cover: float, lead_time_days: float, sd_lead_time_days: float,
    open_po_arrival_days: float | None = None,
) -> list[ProposalOption]:
    """Sankalp's 3 options (Board 3 S5.12): transfer + demand (only
    offered when a real donor surplus exists), demand only, and
    waiting for the already-open order - whichever has the lowest
    worst-case stockout window is marked recommended.

    `open_po_arrival_days` is days from as_of until the pair's own
    already-open PO is expected to land (None if it has no open
    order). When it's sooner than a brand-new order's own
    `lead_time_days`, "demand only"/"transfer + demand" size their
    window off it instead - a fresh order's full lead time
    overstates the real wait when stock is already on its way."""
    demand_window_days = lead_time_days if open_po_arrival_days is None else min(lead_time_days, open_po_arrival_days)
    low, high = days_without_stock(cover, demand_window_days, sd_lead_time_days)
    if open_po_arrival_days is None:
        wait_low, wait_high = low, high * 1.5
    else:
        wait_low = wait_high = max(0.0, open_po_arrival_days - cover)
    options = []

    if transfer_qty > 0:
        remaining_demand = max(0.0, demand_qty - transfer_qty)
        t_low, t_high = max(0.0, low - TRANSFER_LEAD_DAYS), max(0.0, high - TRANSFER_LEAD_DAYS)
        cost_now = estimate_transfer_cost(transfer_qty, unit_rate_rs) + estimate_cost_now(remaining_demand, unit_rate_rs)
        options.append(ProposalOption(
            label="transfer + demand", days_without_stock_low=t_low, days_without_stock_high=t_high,
            cost_now=cost_now,
            wagons_held_up=estimate_wagons_held_up(remaining_demand, pack_size), risk=_risk_from_days(t_high),
        ))

    options.append(ProposalOption(
        label="demand only", days_without_stock_low=low, days_without_stock_high=high,
        cost_now=estimate_cost_now(demand_qty, unit_rate_rs),
        wagons_held_up=estimate_wagons_held_up(demand_qty, pack_size), risk=_risk_from_days(high),
    ))

    options.append(ProposalOption(
        label="wait for the late order", days_without_stock_low=wait_low, days_without_stock_high=wait_high,
        cost_now=0.0, wagons_held_up=estimate_wagons_held_up(demand_qty, pack_size), risk="high",
    ))

    min(options, key=lambda o: o.days_without_stock_high).recommended = True
    return options


def build_reasons(
    pl_number: str, depot_code: str, on_hand: float, daily_rate_value: float,
    lead_time_days: float, lead_time_source: str, dues_on_time_value: float,
) -> list[dict]:
    """Every number behind a proposal, with where it came from - Board
    3: "every line has a source (UDM, iMMS, IREPS, Purti), text and
    record_ref." (The full Sources-tab persistence this feeds is
    S4R.20/Stage 6 work; this builds the reason list itself now.)"""
    key = f"{pl_number}|{depot_code}"
    return [
        {"source": "iMMS", "text": f"On-hand stock is {on_hand:.0f} units today.", "record_ref": f"imms_stock_today:{key}"},
        {"source": "UDM", "text": f"The current forecast model expects {daily_rate_value:.1f} units/day.", "record_ref": f"sanchay_forecast:{key}"},
        {
            "source": "Purti" if lead_time_source == "purti" else "Purti (fallback)",
            "text": f"Lead time is {lead_time_days:.0f} days ({'observed from closed POs' if lead_time_source == 'purti' else 'no Purti observations for this vendor group/family, using the fallback'}).",
            "record_ref": f"purti_lead_time:{key}",
        },
        {"source": "IREPS", "text": f"{dues_on_time_value:.0f} units are already on order and due inside the window.", "record_ref": f"sanchay_orders:{key}"},
    ]
