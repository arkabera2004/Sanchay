"""Rolling-origin backtest and accuracy scoring (Board 4 S4.08-S4.09).
Each origin trains only on data strictly before it, forecasts one month
ahead, and compares to what actually happened - the same discipline a
real weekly forecast run has to follow (no peeking at the future).
"""

from __future__ import annotations

import datetime as dt

from wayam_sanchay.models import forecast

BACKTEST_ORIGINS = 12
MIN_TRAIN_MONTHS = 24


def rolling_origin_forecasts(
    series: list[float], months: list[dt.date], pattern_label: str, n_origins: int = BACKTEST_ORIGINS, **kwargs: object,
) -> list[dict]:
    """One row per origin month in the last `n_origins` months with at
    least MIN_TRAIN_MONTHS of history before it: {month, actual,
    forecast, aac_baseline}."""
    rows = []
    n = len(series)
    for origin in range(max(MIN_TRAIN_MONTHS, n - n_origins), n):
        train_series, train_months = series[:origin], months[:origin]
        result = forecast(train_series, train_months, pattern_label, horizon=1, **kwargs)
        aac_baseline = sum(train_series[-24:]) / min(24, len(train_series))
        rows.append({
            "month": months[origin], "actual": series[origin], "forecast": result.q50[0],
            "q10": result.q10[0], "q90": result.q90[0], "aac_baseline": aac_baseline,
        })
    return rows


def aggregate_quarterly(rows: list[dict]) -> list[dict]:
    """Groups consecutive backtest rows into non-overlapping 3-month
    totals (Board 4: Lumpy is scored on 3-month totals, not single
    months - a single month's demand for a Lumpy item is mostly which
    week the one order landed in, not a real forecast error)."""
    quarters = []
    for i in range(0, len(rows) - 2, 3):
        chunk = rows[i : i + 3]
        if len(chunk) < 3:
            break
        quarters.append({
            "month": chunk[-1]["month"],
            "actual": sum(r["actual"] for r in chunk),
            "forecast": sum(r["forecast"] for r in chunk),
            "q10": sum(r["q10"] for r in chunk),
            "q90": sum(r["q90"] for r in chunk),
            "aac_baseline": sum(r["aac_baseline"] for r in chunk),
        })
    return quarters


def wape(actuals: list[float], forecasts: list[float]) -> float:
    """Weighted Absolute Percentage Error: sum(|actual - forecast|) /
    sum(actual)."""
    total_actual = sum(actuals)
    if total_actual == 0:
        return 0.0 if all(f == 0 for f in forecasts) else 1.0
    return sum(abs(a - f) for a, f in zip(actuals, forecasts, strict=True)) / total_actual


def accuracy_from_wape(w: float) -> float:
    """1 - WAPE, floored at 0 (Board 4's rule) - a volatile/Lumpy
    pattern's pooled WAPE can exceed 100%, which would otherwise show
    as a negative accuracy percentage on screen. WAPE is never
    negative, so 1 - WAPE can't exceed 1 and needs no upper cap. The
    one function every accuracy figure in the app goes through
    (directly here, or via `accuracy()` below) - home, items, the
    accuracy page, and analytics' impact page all end up calling this,
    so a demo never shows a negative or over-100% accuracy."""
    return max(0.0, 1 - w)


def accuracy(actuals: list[float], forecasts: list[float]) -> float:
    """1 - WAPE (Board 4's accuracy definition), floored at 0."""
    return accuracy_from_wape(wape(actuals, forecasts))
