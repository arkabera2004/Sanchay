"""Stock policy formulas (Board 3 · The numbers, S5.01-S5.09): daily
rate, days of cover, safety stock, reorder point, proposed AAC, net
need, demand quantity, donor surplus, and transfer quantity. One
formula per function, each independently testable against a
hand-worked value.
"""

from __future__ import annotations

import math

DAYS_PER_MONTH = 30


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
