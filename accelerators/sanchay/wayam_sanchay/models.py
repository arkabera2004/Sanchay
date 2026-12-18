"""Forecasters (Steady/Seasonal/Lumpy/New) - Board 4 steps 3-4. Each
pattern gets its own model (S4.02-S4.07); `forecast()` dispatches to the
right one by the pair's own pattern_label, under one common result shape
so the rest of the pipeline (backtest, API, UI) doesn't need to know
which model produced a number.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field


@dataclass
class ForecastResult:
    model: str
    horizon_months: list[dt.date]
    q10: list[float]
    q50: list[float]
    q90: list[float]
    drivers: dict[str, float] = field(default_factory=dict)


def next_months(months: list[dt.date], horizon: int) -> list[dt.date]:
    """The `horizon` calendar months immediately after the last month in
    `months` (which `forecast()` is being asked to predict)."""
    last = months[-1]
    total = last.year * 12 + (last.month - 1)
    return [dt.date((total + k) // 12, (total + k) % 12 + 1, 1) for k in range(1, horizon + 1)]


def forecast(series: list[float], months: list[dt.date], pattern_label: str, horizon: int = 12, **kwargs: object) -> ForecastResult:
    """Dispatches to the forecaster for `pattern_label` (Steady, Seasonal,
    Lumpy, or New). Each one is filled in as its own Stage 4 subtask."""
    if pattern_label == "Steady":
        from wayam_sanchay.forecasters.steady import forecast_steady

        return forecast_steady(series, months, horizon)
    if pattern_label == "Lumpy":
        from wayam_sanchay.forecasters.lumpy import forecast_lumpy

        return forecast_lumpy(series, months, horizon)
    if pattern_label == "New":
        from wayam_sanchay.forecasters.new import forecast_new

        return forecast_new(series, months, horizon, **kwargs)
    if pattern_label == "Seasonal":
        from wayam_sanchay.forecasters.seasonal import forecast_seasonal

        return forecast_seasonal(series, months, horizon)
    raise NotImplementedError(f"no forecaster yet for pattern_label={pattern_label!r}")
