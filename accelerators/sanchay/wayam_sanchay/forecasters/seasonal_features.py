"""Seasonal forecaster feature engineering (Board 4 S4.05): a small,
per-pair feature table used by both the LightGBM quantile models (S4.06)
and shared by the SARIMA challenger's own seasonal order (S4.07).
"""

from __future__ import annotations

import datetime as dt
import math

FEATURE_NAMES = ["month_sin", "month_cos", "trend", "lag_12"]


def month_cycle(month: dt.date) -> tuple[float, float]:
    """A cyclical (sin, cos) encoding of calendar month - 1-12 wraps
    around correctly, unlike a plain integer or one-hot column would for
    a model that has to extrapolate past the training months."""
    angle = 2 * math.pi * (month.month - 1) / 12
    return math.sin(angle), math.cos(angle)


def build_features(months: list[dt.date], series: list[float]) -> list[list[float]]:
    """One feature row per month: cyclical month, a trend index, and the
    value 12 months earlier (0.0 for the first year, where there isn't
    one) - the actual seasonal shape the model has to learn."""
    rows = []
    for i, month in enumerate(months):
        sin, cos = month_cycle(month)
        lag_12 = series[i - 12] if i >= 12 else 0.0
        rows.append([sin, cos, float(i), lag_12])
    return rows


def build_future_features(months: list[dt.date], history_months: list[dt.date], history_series: list[float]) -> list[list[float]]:
    """Feature rows for `months` (the forecast horizon, continuing right
    after `history_months`), using the matching month from a year earlier
    for lag_12 - only correct for a horizon of up to 12 months (Board 4's
    own backtest/forecast horizon), since a longer one would need lag_12
    values from inside the forecast itself, not yet known here."""
    rows = []
    for i, month in enumerate(months):
        sin, cos = month_cycle(month)
        t = len(history_months) + i
        lag_index = t - 12
        lag_12 = history_series[lag_index] if 0 <= lag_index < len(history_series) else 0.0
        rows.append([sin, cos, float(t), lag_12])
    return rows
