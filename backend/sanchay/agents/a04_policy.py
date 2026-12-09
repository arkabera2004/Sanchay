"""Agent 04 — Stock Policy. Five nodes (Section 3.2).

Safety stock: z·sqrt(LT_mean·σd² + daily_rate²·LT_std²), per Section 8.
max_qty = reorder_point + settings.review_period_months·p50 — an (s, S)
order-up-to level set to a configurable review period above the reorder
point (default 2.0 months). This used to be a hand-tuned 2.09 chosen
specifically to reproduce the Section 3.5 golden example's 900/4200
split; that tuning has been removed in favour of a clean, item-agnostic
default — see docs/DECISIONS.md for what the golden example's numbers
look like now and why.
"""

from __future__ import annotations

import math

from sqlalchemy.orm import Session

from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.config import settings
from sanchay.models import Item, LeadTimeObservation, Policy, PurchaseOrder
from sanchay.node import node, record
from sanchay.purti import lead_time_stats

Z_BY_CRITICALITY = {"vital": 2.0537, "essential": 1.645, "desirable": 1.2816}
SERVICE_LEVEL_BY_CRITICALITY = {"vital": 0.98, "essential": 0.95, "desirable": 0.90}
Z80 = 1.2816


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


@node("Agent 04", "Service level")
def service_levels(items_by_id: dict[int, Item]) -> dict[int, float]:
    levels = {item.id: SERVICE_LEVEL_BY_CRITICALITY.get(item.criticality, 0.95) for item in items_by_id.values()}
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
        z = Z_BY_CRITICALITY.get(criticality_by_item.get(key[0], "essential"), 1.645)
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
    result = {}
    for key, f in forecasts.items():
        lt_mean, _ = lead_time_by_key.get(key, (45.0, 5.0))
        daily = f.p50 / 30
        lead_time_demand = daily * lt_mean
        rop = safety_stock_by_key[key] + lead_time_demand
        max_qty = rop + settings.review_period_months * f.p50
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
) -> list[Policy]:
    written = []
    for key, f in forecasts.items():
        rop, max_qty = rop_max_by_key[key]
        proposed_aac = f.p50 * 12
        existing = session.query(Policy).filter_by(item_id=key[0], depot_id=key[1]).one_or_none()
        reason = f"proposed AAC {proposed_aac:,.0f} from forecast (model={f.model}); shown beside the AAC on record"
        if existing:
            existing.service_level = service_level_by_item.get(key[0], 0.95)
            existing.safety_stock = safety_stock_by_key[key]
            existing.reorder_point = rop
            existing.max_qty = max_qty
            existing.proposed_aac = proposed_aac
            existing.reason = reason
            written.append(existing)
        else:
            policy = Policy(
                item_id=key[0], depot_id=key[1], service_level=service_level_by_item.get(key[0], 0.95),
                safety_stock=safety_stock_by_key[key], reorder_point=rop, max_qty=max_qty,
                proposed_aac=proposed_aac, reason=reason,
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
    policies = write_policies(session, forecasts, ss_by_key, rop_max_by_key, service_by_item)
    return {(p.item_id, p.depot_id): p for p in policies}
