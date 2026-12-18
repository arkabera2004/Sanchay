"""Sankalp stub: prices 2-3 recoupment scenarios on cost and days of cover."""

from __future__ import annotations


def price_scenarios(
    *,
    transfer_qty: float,
    demand_qty: float,
    unit_cost: float,
    days_covered_by_transfer: float,
    po_due_in_days: float,
) -> list[dict]:
    scenarios = []
    if transfer_qty > 0:
        scenarios.append(
            {
                "option": "transfer",
                "qty": transfer_qty,
                "cost": round(transfer_qty * unit_cost * 0.1, 2),  # transfer is cheap — handling only
                "days_of_cover_gained": days_covered_by_transfer,
            }
        )
    if demand_qty > 0:
        scenarios.append(
            {
                "option": "new_demand",
                "qty": demand_qty,
                "cost": round(demand_qty * unit_cost, 2),
                "days_of_cover_gained": None,
            }
        )
    scenarios.append(
        {
            "option": "wait_for_late_po",
            "qty": 0,
            "cost": 0,
            "risk_days": po_due_in_days,
        }
    )
    return scenarios
