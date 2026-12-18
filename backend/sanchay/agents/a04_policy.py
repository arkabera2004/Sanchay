"""Agent 04 — Stock Policy. Five nodes (Section 3.2).

Safety stock: z·sqrt(LT_mean·σd² + daily_rate²·LT_std²), per Section 8,
where z is derived from the rule-book service level (not a separate
hardcoded Z table — statistics.NormalDist().inv_cdf gives the exact
z-score for whatever fraction the rule book says).
max_qty = reorder_point + review_period_months·p50 — an (s, S)
order-up-to level set to a rule-book-configured review period above the
reorder point. This used to be a hand-tuned 2.09 chosen specifically to
reproduce the Section 3.5 golden example's 900/4200 split; that tuning
has been removed in favour of a clean, item-agnostic default — see
docs/DECISIONS.md for what the golden example's numbers look like now
and why.
"""

from __future__ import annotations

import math
import statistics

from sqlalchemy.orm import Session

from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.models import Item, LeadTimeObservation, Policy, PurchaseOrder
from sanchay.node import node, record
from sanchay.purti import lead_time_stats
from sanchay.rules import get_rule

SERVICE_LEVEL_RULE_BY_CRITICALITY = {
    "vital": "service_level_vital",
    "essential": "service_level_essential",
    "desirable": "service_level_desirable",
}
Z80 = statistics.NormalDist().inv_cdf(0.80)  # for de-annualizing p10/p90 into a daily sigma, not a policy choice


def _sigma_daily(p10: float, p90: float) -> float:
    sigma_monthly = (p90 - p10) / (2 * Z80)
    return sigma_monthly / math.sqrt(30)


def vendor_for_pair(session: Session, item_id: int, depot_id: int) -> int | None:
    """The item-depot's usual vendor: most recent PO, else any vendor with lead-time history."""
    po = (
        session.query(PurchaseOrder)
        .filter_by(item_id=item_id, depot_id=depot_id)
        .order_by(PurchaseOrder.due_date.desc())
        .first()
    )
    if po:
        return po.vendor_id
    obs = session.query(LeadTimeObservation).filter_by(item_id=item_id).first()
    return obs.vendor_id if obs else None


@node("Agent 04", "Lead time from Purti")
def lead_times(session: Session, pairs: list[tuple[int, int]]) -> dict[tuple[int, int], tuple[float, float]]:
    stats = {}
    for item_id, depot_id in pairs:
        vendor_id = vendor_for_pair(session, item_id, depot_id)
        s = lead_time_stats(session, vendor_id, item_id) if vendor_id else lead_time_stats(session, -1, item_id)
        stats[(item_id, depot_id)] = (s.mean_days, s.std_days)
    record(rows_in=len(pairs), rows_out=len(stats))
    return stats


def _service_level_rule_id(criticality: str) -> str:
    return SERVICE_LEVEL_RULE_BY_CRITICALITY.get(criticality, "service_level_essential")


@node("Agent 04", "Service level")
def service_levels(items_by_id: dict[int, Item]) -> dict[int, float]:
    levels = {item.id: get_rule(_service_level_rule_id(item.criticality)).value for item in items_by_id.values()}
    record(rows_out=len(levels))
    return levels


@node("Agent 04", "Safety stock")
def safety_stocks(
    forecasts: dict[tuple[int, int], ForecastResult],
    lead_time_by_key: dict[tuple[int, int], tuple[float, float]],
    criticality_by_item: dict[int, str],
) -> dict[tuple[int, int], float]:
    result = {}
    for key, f in forecasts.items():
        lt_mean, lt_std = lead_time_by_key.get(key, (45.0, 5.0))
        service_level = get_rule(_service_level_rule_id(criticality_by_item.get(key[0], "essential"))).value
        z = statistics.NormalDist().inv_cdf(service_level)
        daily = f.p50 / 30
        sigma_d = _sigma_daily(f.p10, f.p90)
        result[key] = z * math.sqrt(lt_mean * sigma_d**2 + daily**2 * lt_std**2)
    record(rows_in=len(forecasts), rows_out=len(result))
    return result


@node("Agent 04", "Reorder point and max")
def reorder_points(
    forecasts: dict[tuple[int, int], ForecastResult],
    safety_stock_by_key: dict[tuple[int, int], float],
    lead_time_by_key: dict[tuple[int, int], tuple[float, float]],
) -> dict[tuple[int, int], tuple[float, float]]:
    review_period_months = get_rule("review_period_months").value
    result = {}
    for key, f in forecasts.items():
        lt_mean, _ = lead_time_by_key.get(key, (45.0, 5.0))
        daily = f.p50 / 30
        lead_time_demand = daily * lt_mean
        rop = safety_stock_by_key[key] + lead_time_demand
        max_qty = rop + review_period_months * f.p50
        result[key] = (rop, max_qty)
    record(rows_in=len(forecasts), rows_out=len(result))
    return result


@node("Agent 04", "Proposed AAC")
def write_policies(
    session: Session,
    forecasts: dict[tuple[int, int], ForecastResult],
    safety_stock_by_key: dict[tuple[int, int], float],
    rop_max_by_key: dict[tuple[int, int], tuple[float, float]],
    service_level_by_item: dict[int, float],
    criticality_by_item: dict[int, str],
    lead_time_by_key: dict[tuple[int, int], tuple[float, float]],
) -> list[Policy]:
    written = []
    for key, f in forecasts.items():
        rop, max_qty = rop_max_by_key[key]
        proposed_aac = f.proposed_aac  # Round 4 R7: sum of the real 12 monthly p50s, not a flat p50*12
        lt_mean, _ = lead_time_by_key.get(key, (45.0, 5.0))
        existing = session.query(Policy).filter_by(item_id=key[0], depot_id=key[1]).one_or_none()
        reason = f"proposed AAC {proposed_aac:,.0f} from forecast (model={f.model}); shown beside the AAC on record"
        rule_ids = [_service_level_rule_id(criticality_by_item.get(key[0], "essential")), "review_period_months"]
        if existing:
            existing.service_level = service_level_by_item.get(key[0], 0.95)
            existing.safety_stock = safety_stock_by_key[key]
            existing.reorder_point = rop
            existing.max_qty = max_qty
            existing.proposed_aac = proposed_aac
            existing.reason = reason
            existing.rule_ids = rule_ids
            existing.lead_time_mean_days = lt_mean
            written.append(existing)
        else:
            policy = Policy(
                item_id=key[0], depot_id=key[1], service_level=service_level_by_item.get(key[0], 0.95),
                safety_stock=safety_stock_by_key[key], reorder_point=rop, max_qty=max_qty,
                proposed_aac=proposed_aac, reason=reason, rule_ids=rule_ids, lead_time_mean_days=lt_mean,
            )
            session.add(policy)
            written.append(policy)
    session.commit()
    record(rows_in=len(forecasts), rows_out=len(written))
    return written


def run(
    session: Session,
    forecasts: dict[tuple[int, int], ForecastResult],
    items_by_id: dict[int, Item],
) -> dict[tuple[int, int], Policy]:
    lt_by_key = lead_times(session, list(forecasts.keys()))
    criticality_by_item = {item_id: items_by_id[item_id].criticality for item_id in {k[0] for k in forecasts}}
    service_by_item = service_levels(items_by_id)
    ss_by_key = safety_stocks(forecasts, lt_by_key, criticality_by_item)
    rop_max_by_key = reorder_points(forecasts, ss_by_key, lt_by_key)
    policies = write_policies(session, forecasts, ss_by_key, rop_max_by_key, service_by_item, criticality_by_item, lt_by_key)
    return {(p.item_id, p.depot_id): p for p in policies}
