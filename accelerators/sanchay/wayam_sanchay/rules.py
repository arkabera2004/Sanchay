"""Output rules and a safe wrapper around forecast() (Board 4 S4.13):
non-negative, rounded to whole units, and a naive fallback if the real
model errors out on a pair rather than letting one bad pair fail a
whole run.
"""

from __future__ import annotations

import datetime as dt

from wayam_sanchay.models import ForecastResult, forecast, next_months

FALLBACK_TRAILING_MONTHS = 3


def apply_output_rules(result: ForecastResult) -> ForecastResult:
    """Clamps every quantile to non-negative whole units, and keeps
    q10 <= q50 <= q90 after rounding (rounding alone can occasionally
    flip a tight band)."""
    q10 = [round(max(0.0, v)) for v in result.q10]
    q50 = [round(max(0.0, v)) for v in result.q50]
    q90 = [round(max(0.0, v)) for v in result.q90]
    for i in range(len(q50)):
        q10[i] = min(q10[i], q50[i])
        q90[i] = max(q90[i], q50[i])
    result.q10, result.q50, result.q90 = q10, q50, q90
    return result


def _fallback_forecast(series: list[float], months: list[dt.date], horizon: int) -> ForecastResult:
    """A flat forecast at the trailing-3-month average, with a wide
    +-50% band - used only when the real model for this pair's pattern
    raises, so one bad pair's error doesn't fail the whole run."""
    recent = series[-FALLBACK_TRAILING_MONTHS:] if len(series) >= FALLBACK_TRAILING_MONTHS else series
    point = sum(recent) / len(recent) if recent else 0.0
    return ForecastResult(
        model="fallback (trailing average)",
        horizon_months=next_months(months, horizon),
        q10=[point * 0.5] * horizon,
        q50=[point] * horizon,
        q90=[point * 1.5] * horizon,
    )


def safe_forecast(series: list[float], months: list[dt.date], pattern_label: str, horizon: int = 12, **kwargs: object) -> ForecastResult:
    """forecast(), rule-applied, falling back to a naive trailing-average
    model if the real one raises for this pair."""
    try:
        result = forecast(series, months, pattern_label, horizon, **kwargs)
    except Exception:  # noqa: BLE001 - any model failure degrades to the fallback, never propagates
        result = _fallback_forecast(series, months, horizon)
    return apply_output_rules(result)
