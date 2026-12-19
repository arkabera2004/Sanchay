"""Stock policy formulas (Board 3 · The numbers, S5.01-S5.09): daily
rate, days of cover, safety stock, reorder point, proposed AAC, net
need, demand quantity, donor surplus, and transfer quantity. One
formula per function, each independently testable against a
hand-worked value.
"""

from __future__ import annotations

DAYS_PER_MONTH = 30


def daily_rate(next_month_forecast: float) -> float:
    """The next 30 days' expected issues, as a daily rate - the next
    forecasted month's q50, divided by 30 (Board 3: "forecast for the
    next 30 days / 30")."""
    return next_month_forecast / DAYS_PER_MONTH
