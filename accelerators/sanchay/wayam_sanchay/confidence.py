"""Calibrated ranges and confidence bands (Board 4 S4.10-S4.11)."""

from __future__ import annotations

import math

CONFIDENCE_HIGH_ACCURACY = 0.85
CONFIDENCE_MEDIUM_ACCURACY = 0.65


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
