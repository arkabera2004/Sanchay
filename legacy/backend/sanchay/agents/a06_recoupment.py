"""Agent 06 — Recoupment Planner. Nine nodes (Section 3.2).

Proposal quantities round to each item's own lot size (Item.lot_size,
default 1 unit — no coarsening unless the seed data says otherwise,
e.g. a component bought in packs of 100). This replaces a flat
round-to-nearest-100 that existed only to force the Section 3.5 golden
example's exact 900/4200 numbers — see docs/DECISIONS.md.
"""

from __future__ import annotations

import datetime as dt
from collections import defaultdict

from sqlalchemy.orm import Session

from sanchay.agents.a02_profiler import coverage_months_for_abc
from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.config import settings
from sanchay.models import Exception_, Issue, Item, ItemProfile, Policy, Proposal, PurchaseOrder
from sanchay.node import node, record
from sanchay.rules import get_rule
from sanchay.sankalp import price_scenarios


def _round_qty(qty: float, lot_size: int = 1) -> float:
    lot_size = max(lot_size, 1)
    return round(qty / lot_size) * lot_size


def _max_annual_consumption_last_3fy(session: Session, item_depot_keys: set[tuple[int, int]]) -> dict[tuple[int, int], float]:
    """Max of up to 3 trailing 12-month issue totals — what npq_cap_AB/C (ECR SI
    136: "AAC capped at max consumption (last 3 FYs) +50%/+100%") are measured
    against."""
    if not item_depot_keys:
        return {}
    item_ids = {k[0] for k in item_depot_keys}
    depot_ids = {k[1] for k in item_depot_keys}
    by_key: dict[tuple[int, int], list[float]] = defaultdict(list)
    for i in session.query(Issue).filter(Issue.item_id.in_(item_ids), Issue.depot_id.in_(depot_ids)).order_by(Issue.date).all():
        key = (i.item_id, i.depot_id)
        if key in item_depot_keys:
            by_key[key].append(i.qty)

    result = {}
    for key, values in by_key.items():
        buckets = [values[i : i + 12] for i in range(0, len(values), 12)]
        annual_totals = [sum(b) for b in buckets if len(b) == 12]
        result[key] = max(annual_totals) if annual_totals else sum(values)
    return result


def _abc_and_criticality(session: Session, item_depot_keys: set[tuple[int, int]]) -> dict[tuple[int, int], tuple[str, str]]:
    if not item_depot_keys:
        return {}
    item_ids = {k[0] for k in item_depot_keys}
    depot_ids = {k[1] for k in item_depot_keys}
    items_by_id = {i.id: i for i in session.query(Item).filter(Item.id.in_(item_ids)).all()}
    result = {}
    for p in session.query(ItemProfile).filter(ItemProfile.item_id.in_(item_ids), ItemProfile.depot_id.in_(depot_ids)).all():
        key = (p.item_id, p.depot_id)
        if key in item_depot_keys:
            item = items_by_id.get(p.item_id)
            result[key] = (p.abc_class, item.criticality if item else "essential")
    return result


def compute_npq(
    forecast: ForecastResult | None,
    policy: Policy,
    on_hand: float,
    dues: float,
    abc_class: str,
    criticality: str,
    max_annual_consumption: float,
) -> tuple[float, list[str], dict]:
    """Net Procurable Quantity — derived from ECR SI 136 (the instruction gives
    the rules, not one formula): requirement for (lead time + coverage period)
    plus safety stock, less stock on hand and dues, capped by the item's class.

    SI 136 also describes UDM stock above 2 months of requirement as netted
    off, but this schema has no field distinguishing UDM-held stock from iMMS
    on-hand stock (both are just `stock_positions.on_hand`) — that term isn't
    separately modelled here; see docs/DECISIONS.md.
    """
    rule_ids = ["udm_stock_counted"]  # rule considered; see docstring for why it isn't separately applied
    daily_rate = (forecast.p50 / 30) if forecast and forecast.p50 else 0.0
    coverage_rule = {"A": "coverage_A", "B": "coverage_B"}.get(abc_class, "coverage_C")
    coverage_days = coverage_months_for_abc(abc_class) * 30
    rule_ids.append(coverage_rule)
    requirement = (policy.lead_time_mean_days + coverage_days) * daily_rate
    pre_cap_npq = max(requirement + policy.safety_stock - on_hand - dues, 0.0)
    npq = pre_cap_npq

    cap_value = None
    is_new_item = forecast is None or forecast.model == "analog"
    if is_new_item:
        cap_days = 360 if criticality == "vital" else get_rule("new_item_first_buy").value * 30
        cap_value = cap_days * daily_rate if daily_rate else None
        if cap_value is not None:
            npq = min(npq, cap_value)
        rule_ids.append("new_item_first_buy")
    elif max_annual_consumption > 0:
        cap_rule = "npq_cap_AB" if abc_class in ("A", "B") else "npq_cap_C"
        cap_value = max_annual_consumption * get_rule(cap_rule).value
        npq = min(npq, cap_value)
        rule_ids.append(cap_rule)

    breakdown = {
        "lead_time_days": policy.lead_time_mean_days,
        "coverage_days": coverage_days,
        "daily_rate": round(daily_rate, 2),
        "requirement": round(requirement, 2),
        "safety_stock": round(policy.safety_stock, 2),
        "on_hand": round(on_hand, 2),
        "dues": round(dues, 2),
        "pre_cap_npq": round(pre_cap_npq, 2),
        "cap_value": round(cap_value, 2) if cap_value is not None else None,
        "final_npq": round(npq, 2),
    }
    return npq, rule_ids, breakdown


def _supersede_existing_pending(session: Session, item_id: int, depot_id: int, proposal_type: str) -> None:
    """Run idempotency: a second run_weekly() for the same item-depot-type must not
    pile up duplicate pending proposals. Mark the prior pending one(s) superseded
    instead of leaving them open forever."""
    stale = (
        session.query(Proposal)
        .filter_by(item_id=item_id, depot_id=depot_id, type=proposal_type, status="pending")
        .all()
    )
    for p in stale:
        p.status = "superseded"


@node("Agent 06", "Net requirement")
def net_requirements(
    exceptions: list[Exception_],
    policies: dict[tuple[int, int], Policy],
    on_hand_by_key: dict[tuple[int, int], float],
    dues_by_key: dict[tuple[int, int], float],
) -> dict[tuple[int, int], float]:
    """Forecast need (max_qty) less stock on hand less dues (open POs landing before cover ends)."""
    result = {}
    for exc in exceptions:
        key = (exc.item_id, exc.depot_id)
        policy = policies.get(key)
        if not policy:
            continue
        on_hand = on_hand_by_key.get(key, 0.0)
        dues = dues_by_key.get(key, 0.0)
        result[key] = max(policy.max_qty - on_hand - dues, 0.0)
    record(rows_in=len(exceptions), rows_out=len(result))
    return result


@node("Agent 06", "Quantity and timing")
def quantities_and_timing(
    net_req_by_key: dict[tuple[int, int], float],
    days_left_by_key: dict[tuple[int, int], int],
) -> dict[tuple[int, int], tuple[float, dt.date]]:
    today = dt.date.today()
    result = {
        key: (qty, today + dt.timedelta(days=max(days_left_by_key.get(key, 0), 0)))
        for key, qty in net_req_by_key.items()
    }
    record(rows_in=len(net_req_by_key), rows_out=len(result))
    return result


@node("Agent 06", "Transfer possible?")
def find_transfer_sources(
    net_req_by_key: dict[tuple[int, int], float],
    surplus_by_key: dict[tuple[int, int], float],
) -> dict[tuple[int, int], tuple[tuple[int, int], float]]:
    """For each deficit item-depot, find the best-surplus depot holding the same item."""
    result = {}
    for key in net_req_by_key:
        item_id = key[0]
        candidates = [
            (other_key, surplus)
            for other_key, surplus in surplus_by_key.items()
            if other_key[0] == item_id and other_key[1] != key[1] and surplus > 0
        ]
        if candidates:
            best = max(candidates, key=lambda c: c[1])
            result[key] = best
    record(rows_in=len(net_req_by_key), rows_out=len(result))
    return result


@node("Agent 06", "Transfer proposal")
def build_transfer_proposals(
    session: Session,
    net_req_by_key: dict[tuple[int, int], float],
    sources_by_key: dict[tuple[int, int], tuple[tuple[int, int], float]],
    timing_by_key: dict[tuple[int, int], tuple[float, dt.date]],
    lot_size_by_item: dict[int, int],
) -> dict[tuple[int, int], float]:
    """Returns the transfer qty actually used per key, so the demand node can net it off."""
    transfer_qty_by_key: dict[tuple[int, int], float] = {}
    for key, net_req in net_req_by_key.items():
        source = sources_by_key.get(key)
        if not source:
            continue
        (source_depot_item, source_depot_depot), surplus = source
        transfer_qty = _round_qty(min(net_req, surplus), lot_size_by_item.get(key[0], 1))
        if transfer_qty <= 0:
            continue
        _, land_by = timing_by_key[key]
        _supersede_existing_pending(session, key[0], key[1], "transfer")
        proposal = Proposal(
            type="transfer", item_id=key[0], depot_id=key[1], qty=transfer_qty, land_by=land_by,
            source_depot_id=source_depot_depot, reasons="covers the gap without a fresh purchase",
            sources="UDM issue ledger, iMMS stock", status="pending",
        )
        session.add(proposal)
        transfer_qty_by_key[key] = transfer_qty
    session.commit()
    record(rows_in=len(net_req_by_key), rows_out=len(transfer_qty_by_key))
    return transfer_qty_by_key


@node("Agent 06", "Demand proposal")
def build_demand_proposals(
    session: Session,
    net_req_by_key: dict[tuple[int, int], float],
    transfer_qty_by_key: dict[tuple[int, int], float],
    timing_by_key: dict[tuple[int, int], tuple[float, dt.date]],
    lot_size_by_item: dict[int, int],
    forecasts: dict[tuple[int, int], ForecastResult],
    policies: dict[tuple[int, int], Policy],
    on_hand_by_key: dict[tuple[int, int], float],
    dues_by_key: dict[tuple[int, int], float],
) -> list[Proposal]:
    """Round 4 R8: demand qty is the NPQ (Net Procurable Quantity, derived from
    ECR SI 136 — see compute_npq) less whatever the transfer already covers,
    not a flat `net_req - transfer`."""
    keys = set(net_req_by_key.keys())
    max_annual_by_key = _max_annual_consumption_last_3fy(session, keys)
    abc_crit_by_key = _abc_and_criticality(session, keys)

    created = []
    for key in net_req_by_key:
        policy = policies.get(key)
        if not policy:
            continue
        abc_class, criticality = abc_crit_by_key.get(key, ("D", "essential"))
        npq, rule_ids, breakdown = compute_npq(
            forecast=forecasts.get(key), policy=policy, on_hand=on_hand_by_key.get(key, 0.0),
            dues=dues_by_key.get(key, 0.0), abc_class=abc_class, criticality=criticality,
            max_annual_consumption=max_annual_by_key.get(key, 0.0),
        )
        remaining = npq - transfer_qty_by_key.get(key, 0.0)
        demand_qty = _round_qty(remaining, lot_size_by_item.get(key[0], 1))
        if demand_qty <= 0:
            continue
        _, land_by = timing_by_key[key]
        _supersede_existing_pending(session, key[0], key[1], "demand")
        proposal = Proposal(
            type="demand", item_id=key[0], depot_id=key[1], qty=demand_qty, land_by=land_by,
            reasons="NPQ (derived from ECR SI 136) exceeds what transfers can cover",
            sources="UDM issue ledger, iMMS stock and dues, IREPS delivery history", status="pending",
            rule_ids=rule_ids, npq_breakdown=breakdown,
        )
        session.add(proposal)
        created.append(proposal)
    session.commit()
    record(rows_in=len(net_req_by_key), rows_out=len(created))
    return created


@node("Agent 06", "Sankalp scenarios")
def price_proposal_scenarios(
    session: Session,
    transfer_qty_by_key: dict[tuple[int, int], float],
    net_req_by_key: dict[tuple[int, int], float],
    days_left_by_key: dict[tuple[int, int], int],
    unit_cost: float = 500.0,
) -> int:
    priced = 0
    proposals = session.query(Proposal).filter(Proposal.status == "pending").all()
    for key in net_req_by_key:
        transfer_qty = transfer_qty_by_key.get(key, 0.0)
        demand_qty = max(net_req_by_key[key] - transfer_qty, 0.0)
        open_po = session.query(PurchaseOrder).filter_by(item_id=key[0], depot_id=key[1], status="late").first()
        scenarios = price_scenarios(
            transfer_qty=transfer_qty, demand_qty=demand_qty, unit_cost=unit_cost,
            days_covered_by_transfer=days_left_by_key.get(key, 0),
            po_due_in_days=(open_po.due_date - dt.date.today()).days if open_po else 9999,
        )
        for p in proposals:
            if (p.item_id, p.depot_id) == key:
                p.scenarios = {"options": scenarios}
                priced += 1
    session.commit()
    record(rows_out=priced)
    return priced


@node("Agent 06", "Officer approval")
def await_officer_approval(session: Session) -> int:
    """The gate itself is a human action via POST /proposals/{id}/decision — this node just
    records how many proposals from this run are sitting at that gate."""
    pending = session.query(Proposal).filter(Proposal.status == "pending").count()
    record(rows_out=pending, notes="awaiting approve/change/reject via the API")
    return pending


@node("Agent 06", "iMMS draft demand")
def draft_demand_in_imms(approved_demand_proposals: list[Proposal]) -> int:
    """Phase 2 only, behind a feature flag — phase 1 writes nothing back to iMMS."""
    if not settings.demand_proposal_write_enabled:
        record(notes="feature flag off — phase 1 is read-only, no draft created")
        return 0
    record(rows_out=len(approved_demand_proposals), notes="would create draft demand in iMMS")
    return len(approved_demand_proposals)


@node("Agent 06", "Outcome tracker")
def track_outcomes(session: Session) -> int:
    decided = session.query(Proposal).filter(Proposal.status != "pending").count()
    record(rows_out=decided, notes="forecast vs actual issues comparison lands in Phase 9 UI")
    return decided


def run(
    session: Session,
    exceptions: list[Exception_],
    policies: dict[tuple[int, int], Policy],
    on_hand_by_key: dict[tuple[int, int], float],
    surplus_by_key: dict[tuple[int, int], float],
    days_left_by_key: dict[tuple[int, int], int],
    dues_by_key: dict[tuple[int, int], float] | None = None,
    forecasts: dict[tuple[int, int], ForecastResult] | None = None,
) -> list[Proposal]:
    item_ids = {e.item_id for e in exceptions}
    lot_size_by_item = {item.id: item.lot_size for item in session.query(Item).filter(Item.id.in_(item_ids)).all()}
    dues_by_key = dues_by_key or {}
    forecasts = forecasts or {}

    net_req_by_key = net_requirements(exceptions, policies, on_hand_by_key, dues_by_key)
    timing_by_key = quantities_and_timing(net_req_by_key, days_left_by_key)
    sources_by_key = find_transfer_sources(net_req_by_key, surplus_by_key)
    transfer_qty_by_key = build_transfer_proposals(session, net_req_by_key, sources_by_key, timing_by_key, lot_size_by_item)
    build_demand_proposals(
        session, net_req_by_key, transfer_qty_by_key, timing_by_key, lot_size_by_item,
        forecasts, policies, on_hand_by_key, dues_by_key,
    )
    price_proposal_scenarios(session, transfer_qty_by_key, net_req_by_key, days_left_by_key)
    await_officer_approval(session)
    draft_demand_in_imms([])
    track_outcomes(session)
    return session.query(Proposal).filter(Proposal.status == "pending").all()
