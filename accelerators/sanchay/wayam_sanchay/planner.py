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
