"""Stock policy formulas (Board 3 · The numbers, S5.01-S5.09): daily
rate, days of cover, safety stock, reorder point, proposed AAC, net
need, demand quantity, donor surplus, and transfer quantity. One
formula per function, each independently testable against a
hand-worked value.
"""

from __future__ import annotations

import datetime as dt
import math

LATE_BUFFER_DAYS = 14

DAYS_PER_MONTH = 30

# Standard normal inverse CDF at each criticality's own service level
# (policy.json: safety 99%, vital 97%, essential 95%, desirable 90%) -
# a static table rather than adding scipy as a dependency for four
# fixed lookups (Section 0.5's allowed stack doesn't list it).
Z_BY_SERVICE_LEVEL = {0.99: 2.326, 0.97: 1.881, 0.95: 1.645, 0.90: 1.282}


def daily_rate(next_month_forecast: float) -> float:
    """The next 30 days' expected issues, as a daily rate - the next
    forecasted month's q50, divided by 30 (Board 3: "forecast for the
    next 30 days / 30")."""
    return next_month_forecast / DAYS_PER_MONTH


def days_of_cover(on_hand: float, rate: float) -> float:
    """How many days the current on-hand stock lasts at the current
    daily rate - infinite if nothing is moving, so a zero-demand item
    never looks like it's about to run out."""
    if rate <= 0:
        return math.inf
    return on_hand / rate


def z_for_criticality(criticality: str, policy: dict) -> float:
    """The service-level z-score policy.json's own service level maps
    to for this criticality class."""
    service_level = policy["service_level_by_criticality"][criticality]["value"]
    return Z_BY_SERVICE_LEVEL[service_level]


def safety_stock(z: float, lead_time_days: float, sd_daily: float, rate: float, sd_lead_time_days: float) -> float:
    """z x sqrt(L x sd_daily^2 + daily_rate^2 x sd_L^2) - the standard
    safety-stock formula under both demand and lead-time variability."""
    return z * math.sqrt(lead_time_days * sd_daily**2 + rate**2 * sd_lead_time_days**2)


def max_cover_days_for_criticality(criticality: str, policy: dict) -> float:
    return policy["max_cover_days_by_criticality"][criticality]["value"]


REVIEW_DAYS_BY_PERIOD = {"weekly": 7, "every two weeks": 14, "monthly": 30}


def review_days_for_criticality(criticality: str, policy: dict) -> int:
    period = policy["review_period_by_criticality"][criticality]["value"]
    return REVIEW_DAYS_BY_PERIOD[period]


def reorder_point(rate: float, lead_time_days: float, stock_safety: float, max_cover_days: float) -> float:
    """daily_rate x L + safety_stock, capped so the reorder point never
    implies more than this criticality's own max cover days (Board 3:
    "the reorder point never exceeds max cover for the class")."""
    uncapped = rate * lead_time_days + stock_safety
    return min(uncapped, max_cover_days * rate)


def aac_proposed(forecast_next_12_months: list[float], pack_size: int) -> float:
    """Sum of the next 12 months' forecast, rounded to the nearest
    whole pack (Board 3: "sum of next 12 months of forecast, rounded
    to pack size")."""
    total = sum(forecast_next_12_months)
    if pack_size <= 0:
        return total
    return round(total / pack_size) * pack_size


def net_need(forecast_over_window: float, stock_safety: float, on_hand: float, dues_on_time: float) -> float:
    """forecast over (L + review_days) + safety_stock - on_hand -
    dues_on_time - the true shortfall an order needs to cover, net of
    what's already coming (Board 3's "net_need")."""
    return forecast_over_window + stock_safety - on_hand - dues_on_time


def surplus_at_donor(on_hand: float, rop: float, rate: float, cover: float) -> float:
    """on_hand - (reorder_point + 30 days of its own forecast), only
    when this pair's own cover exceeds 120 days - a donor transfer
    should never be considered from a pair that isn't genuinely
    overstocked (Board 3: "only when cover > 120 days")."""
    if cover <= 120:
        return 0.0
    return max(0.0, on_hand - (rop + DAYS_PER_MONTH * rate))


def sd_daily_from_residuals(rows: list[dict], days_per_row: float = DAYS_PER_MONTH) -> float:
    """The backtest's own actual-minus-forecast spread, converted to a
    daily figure (Board 3: "sd_daily = backtest-error spread as a daily
    figure, not raw history") - each row is one month's error, so its
    variance is divided by `days_per_row` rather than taking its
    square root directly, since daily errors are assumed independent
    within the month."""
    if len(rows) < 2:
        return 0.0
    residuals = [r["actual"] - r["forecast"] for r in rows]
    mean = sum(residuals) / len(residuals)
    variance = sum((r - mean) ** 2 for r in residuals) / (len(residuals) - 1)
    return math.sqrt(variance / days_per_row)


def expected_arrival(promised_on: dt.date, late_share: float, late_buffer_days: int = LATE_BUFFER_DAYS) -> dt.date:
    """promised_on, pushed later in proportion to how often this
    vendor/family combination runs late (Purti's own late_share) -
    `ireps_orders.csv`'s own `due_on` column is the generator's actual-
    arrival answer key (see CONTRACT-GAPS.md), not something a real
    planner knows in advance, so only `promised_on` is read here."""
    return promised_on + dt.timedelta(days=round(late_share * late_buffer_days))


def dues_on_time(open_orders: list[dict], as_of: dt.date, window_days: float, late_share: float) -> float:
    """Total qty of open orders whose Purti-adjusted expected arrival
    falls inside [as_of, as_of + window_days] (Board 3: "counts an
    open order only if its expected arrival... is inside the window")."""
    window_end = as_of + dt.timedelta(days=window_days)
    total = 0.0
    for order in open_orders:
        arrival = expected_arrival(order["promised_on"], late_share)
        if as_of <= arrival <= window_end:
            total += order["qty"]
    return total


def is_exception(on_hand: float, dues: float, rop: float) -> bool:
    """Board 3's trigger: on_hand + dues_on_time <= reorder_point."""
    return (on_hand + dues) <= rop


def exception_tags(cover: float, criticality: str, dues: float, transfer_possible: bool, confidence_band: str) -> list[str]:
    """Every reason this exception deserves attention, not just one -
    a pair can be both under 30 days of cover AND safety-critical."""
    tags = []
    if cover < 30:
        tags.append("under 30 days")
    if criticality in ("safety", "vital"):
        tags.append("safety")
    if transfer_possible:
        tags.append("transfer possible")
    if dues > 0:
        tags.append("waiting on order")
    if confidence_band == "Low":
        tags.append("low confidence")
    return tags


def transfer_qty(surplus: float, need_until_order_lands: float, pack_size: int = 0) -> float:
    """min(surplus at the donor, what the receiving pair needs before
    its own new order lands), floored at 0 (Board 3's "transfer_qty"),
    then rounded DOWN to a whole pack - a transfer can't move more
    than the donor's own surplus just because the receiving pair's
    need isn't a clean multiple of the pack size."""
    qty = max(0.0, min(surplus, need_until_order_lands))
    if pack_size <= 0:
        return qty
    return math.floor(qty / pack_size) * pack_size


def demand_qty(need: float, pack_size: int, aac: float, min_pct_of_aac: float = 0.10) -> float:
    """net_need rounded UP to a whole pack, or 0 if there's no real
    shortfall or it's too small to be worth raising (Board 3: skip
    below `smallest_change_worth_raising_pct_of_aac` of AAC, 10% by
    policy.json's default)."""
    if need <= 0 or need < min_pct_of_aac * aac:
        return 0.0
    if pack_size <= 0:
        return need
    return math.ceil(need / pack_size) * pack_size
