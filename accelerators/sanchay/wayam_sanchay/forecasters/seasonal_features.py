"""Seasonal forecaster feature engineering (Board 4 S4R.05): lags 1, 2,
3, 6, 12; rolling means over 3 and 12 months; the calendar month; and a
monsoon (Jul-Sep) flag - the feature set Board 4 asks the one global
Seasonal model to use, shared by both the LightGBM quantile models and
the SARIMA challenger's own seasonal order.
"""

from __future__ import annotations

import datetime as dt

LAGS = [1, 2, 3, 6, 12]
ROLLING_WINDOWS = [3, 12]
MONSOON_MONTHS = (7, 8, 9)

FEATURE_NAMES = [f"lag_{k}" for k in LAGS] + [f"roll_mean_{w}" for w in ROLLING_WINDOWS] + ["month", "monsoon"]


def monsoon_flag(month: dt.date) -> float:
    return 1.0 if month.month in MONSOON_MONTHS else 0.0


def _lag(series: list[float], i: int, k: int) -> float:
    return series[i - k] if i - k >= 0 else 0.0


def _rolling_mean(series: list[float], i: int, window: int) -> float:
    """Mean of the `window` months strictly before index i (no peeking
    at i itself); 0.0 before any history exists."""
    if i <= 0:
        return 0.0
    lo = max(0, i - window)
    chunk = series[lo:i]
    return sum(chunk) / len(chunk) if chunk else 0.0


def _row(month: dt.date, i: int, series: list[float]) -> list[float]:
    lags = [_lag(series, i, k) for k in LAGS]
    rolling = [_rolling_mean(series, i, w) for w in ROLLING_WINDOWS]
    return [*lags, *rolling, float(month.month), monsoon_flag(month)]


def build_features(months: list[dt.date], series: list[float]) -> list[list[float]]:
    """One feature row per month in `months`/`series` (same index)."""
    return [_row(month, i, series) for i, month in enumerate(months)]


def build_future_features(months: list[dt.date], history_months: list[dt.date], history_series: list[float]) -> list[list[float]]:
    """Feature rows for `months` (the forecast horizon, continuing right
    after `history_months`). Only correct for a horizon of up to 12
    months (Board 4's own backtest/forecast horizon): lags/rolling means
    beyond that would need forecast values that aren't known yet, so
    they're read from `history_series` as if it extended into the
    horizon with its own last-known tail (a flat continuation), which is
    exact for any lag/window that still falls inside real history."""
    extended = list(history_series)
    rows = []
    for i, month in enumerate(months):
        t = len(history_months) + i
        rows.append(_row(month, t, extended))
        # Each future month's own series value isn't known - approximate
        # it with the most recent rolling mean so later lags in the same
        # horizon aren't built against a hole.
        extended.append(_rolling_mean(extended, t, ROLLING_WINDOWS[0]) or (extended[-1] if extended else 0.0))
    return rows
