"""Calibrated ranges and confidence bands (Board 4 S4.10-S4.11,
S4R.17)."""

from __future__ import annotations

import math
from collections.abc import Callable

SPLIT_CONFORMAL_ORIGINS = 12
# 12, not 24 (S5R.07): the outer accuracy backtest's own MIN_TRAIN_MONTHS
# (24) already guards the series length this calibration call ever
# receives, so requiring another 24 months *inside* it only starved the
# earliest outer-backtest origins of residuals (origin 24's inner call
# got 0, origin 25 got 1, ... - never the full 12 until origin 36).
# Those near-empty calibration sets produced near-zero-width bands,
# driving measured coverage far below the 80% nominal target.
SPLIT_CONFORMAL_MIN_TRAIN = 12

CONFIDENCE_HIGH_ACCURACY = 0.80
CONFIDENCE_MEDIUM_ACCURACY = 0.60


def conformal_margin(backtest_rows: list[dict], coverage: float = 0.80) -> float:
    """Split-conformal margin: the `coverage`-quantile of the backtest's
    own |actual - forecast| residuals (Board 4's "split conformal"). 0.0
    with no backtest history (nothing to calibrate from yet)."""
    residuals = sorted(abs(row["actual"] - row["forecast"]) for row in backtest_rows)
    if not residuals:
        return 0.0
    rank = math.ceil(coverage * (len(residuals) + 1)) - 1
    return residuals[min(rank, len(residuals) - 1)]


def widen_to_margin(q10: list[float], q90: list[float], margin: float) -> tuple[list[float], list[float]]:
    """Widens an existing [q10, q90] band outward by the conformal
    margin wherever the model's own band is narrower than it - the
    model's quantiles stay if they already cover more than the margin,
    since conformal calibration is a floor on width, not a replacement
    for a model that's already appropriately uncertain."""
    widened_q10 = [lo - max(0.0, margin / 2 - (hi - lo) / 2) for lo, hi in zip(q10, q90, strict=True)]
    widened_q90 = [hi + max(0.0, margin / 2 - (hi - lo) / 2) for lo, hi in zip(q10, q90, strict=True)]
    return [max(0.0, v) for v in widened_q10], widened_q90


def backtest_residuals(
    series: list[float], point_forecast: Callable[[list[float]], float],
    n_origins: int = SPLIT_CONFORMAL_ORIGINS, min_train: int = SPLIT_CONFORMAL_MIN_TRAIN,
) -> list[float]:
    """Signed one-month-ahead residuals (actual - forecast) from
    `point_forecast` over the last `n_origins` months with at least
    `min_train` months of history before them - the raw material for a
    split-conformal range (Board 4 S4R.17: "10th/90th percentile of
    backtest errors")."""
    n = len(series)
    residuals = []
    for origin in range(max(min_train, n - n_origins), n):
        residuals.append(series[origin] - point_forecast(series[:origin]))
    return residuals


def _conformal_quantile(sorted_values: list[float], fraction: float) -> float:
    """Split-conformal order-statistic quantile (the same rank formula
    as `conformal_margin`: ceil(fraction * (n+1)) - 1, not naive
    percentile interpolation). With only ~12 backtest residuals to
    calibrate from, interpolated percentiles are a biased-narrow
    estimate of the true 10th/90th percentile (S5R.07: measured
    coverage of 51% against an 80% target) - the +1 in the rank
    formula is exactly the finite-sample correction split-conformal
    prediction needs for its coverage guarantee to hold at small n."""
    n = len(sorted_values)
    if n == 0:
        return 0.0
    rank = math.ceil(fraction * (n + 1)) - 1
    return sorted_values[min(max(rank, 0), n - 1)]


def split_conformal_range(residuals: list[float], point: float, months_ahead: int) -> tuple[float, float]:
    """[q10, q90] = point + the 10th/90th split-conformal quantile of
    backtest residuals, scaled by sqrt(months_ahead) (Board 4:
    uncertainty grows with the square root of the horizon, same as a
    random walk's variance). Floored at 0 and ordered even if `point`
    itself is outside the band (a model forecasting far from its own
    past errors' range shouldn't produce q10 > q50 or q90 < q50)."""
    if not residuals:
        return point, point
    ordered = sorted(residuals)
    scale = math.sqrt(max(months_ahead, 1))
    lo = point + _conformal_quantile(ordered, 0.10) * scale
    hi = point + _conformal_quantile(ordered, 0.90) * scale
    lo, hi = min(lo, point), max(hi, point)
    return max(0.0, lo), max(0.0, hi)


def confidence_band(accuracy: float, pattern_label: str) -> str:
    """High/Medium/Low from the pair's own backtest accuracy - New is
    always capped at Medium (Board 4), even if a short, lucky backtest
    history makes its accuracy look artificially high."""
    if accuracy >= CONFIDENCE_HIGH_ACCURACY:
        band = "High"
    elif accuracy >= CONFIDENCE_MEDIUM_ACCURACY:
        band = "Medium"
    else:
        band = "Low"
    if pattern_label == "New" and band == "High":
        return "Medium"
    return band
