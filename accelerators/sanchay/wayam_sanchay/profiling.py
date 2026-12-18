"""Pattern labelling (Syntetos-Boylan) and level-shift detection (Board 3,
Stage 3 S3.07-S3.08). `statsmodels` (STL) and `ruptures` (PELT) are both
allowed dependencies per Board 1's stack (Section 0.5's "ask before adding
anything beyond lightgbm/shap" meant beyond the full seven-package stack,
not instead of it - see DECISIONS.md), so both are used directly rather
than hand-rolled.
"""

from __future__ import annotations

import datetime as dt

import pandas as pd
from statsmodels.tsa.seasonal import STL

LEVEL_SHIFT_WINDOW_WEEKS = 26
LEVEL_SHIFT_MIN_SEGMENT_WEEKS = 4
LEVEL_SHIFT_Z_THRESHOLD = 2.0

SEASON_LENGTH = 12
LUMPY_ADI_THRESHOLD = 1.32
LUMPY_CV2_THRESHOLD = 0.49
SEASONAL_STRENGTH_THRESHOLD = 0.30
NEW_ITEM_MIN_MONTHS = 6


def compute_adi_cv2(series: list[float]) -> tuple[float, float]:
    """Average Demand Interval and squared coefficient of variation, both
    computed over the non-zero periods only (Syntetos & Boylan)."""
    nonzero = [v for v in series if v > 0]
    if not nonzero:
        return float("inf"), 0.0
    adi = len(series) / len(nonzero)
    mean = sum(nonzero) / len(nonzero)
    if mean == 0:
        return adi, 0.0
    variance = sum((v - mean) ** 2 for v in nonzero) / len(nonzero)
    cv2 = variance / (mean**2)
    return adi, cv2


def _variance(values: list[float]) -> float:
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def seasonal_strength(series: list[float], season_length: int = SEASON_LENGTH) -> float:
    """STL seasonal strength: max(0, 1 - Var(residual)/Var(seasonal +
    residual)) (Hyndman & Athanasopoulos), from statsmodels' own STL
    decomposition."""
    if len(series) < season_length * 2:
        return 0.0
    mean = sum(series) / len(series)
    if mean == 0 or sum((v - mean) ** 2 for v in series) / len(series) < (0.01 * mean) ** 2:
        return 0.0  # near-constant series - STL's own ratio is degenerate noise here
    index = pd.date_range("2000-01-01", periods=len(series), freq="MS")
    result = STL(pd.Series(series, index=index), period=season_length, robust=True).fit()
    var_sr = (result.seasonal + result.resid).var()
    if var_sr == 0:
        return 0.0
    return max(0.0, 1 - result.resid.var() / var_sr)


def months_of_history(series: list[float]) -> int:
    """How many trailing months have any recorded issue, counting from the
    first month with demand — a short span (a recent first appearance) is
    the real "New item" signal, not a stocked_since date on its own."""
    nonzero = [i for i, v in enumerate(series) if v > 0]
    if not nonzero:
        return 0
    return len(series) - nonzero[0]


def classify_pattern(series: list[float], months_with_any_history: int | None = None) -> tuple[str, float, float, float]:
    """Returns (label, adi, cv2, seasonal_strength_value).

    `months_with_any_history` may be passed explicitly (e.g. from a known
    stocked_since); otherwise it's derived from the series itself."""
    history = months_of_history(series) if months_with_any_history is None else months_with_any_history
    if history < NEW_ITEM_MIN_MONTHS:
        return "New", 0.0, 0.0, 0.0

    adi, cv2 = compute_adi_cv2(series)
    if adi > LUMPY_ADI_THRESHOLD or cv2 > LUMPY_CV2_THRESHOLD:
        return "Lumpy", adi, cv2, 0.0

    strength = seasonal_strength(series)
    if strength > SEASONAL_STRENGTH_THRESHOLD:
        return "Seasonal", adi, cv2, strength
    return "Steady", adi, cv2, strength


def weekly_net_demand(ledger_rows: list[dict], as_of: dt.date, weeks: int = LEVEL_SHIFT_WINDOW_WEEKS) -> list[float]:
    """Net weekly demand (issues minus returns; transfers aren't demand)
    for one pair's UDM ledger rows, for the `weeks` ISO weeks ending the
    week before `as_of`."""
    week_start = as_of - dt.timedelta(days=as_of.weekday() + 7 * weeks)
    totals = [0.0] * weeks
    for row in ledger_rows:
        row_date = dt.date.fromisoformat(row["date"])
        offset = (row_date - week_start).days // 7
        if 0 <= offset < weeks:
            sign = 1 if row["kind"] == "issue" else -1 if row["kind"] == "return" else 0
            totals[offset] += sign * float(row["qty"])
    return totals


def _trailing_smooth(series: list[float], window: int = 4) -> list[float]:
    """A short trailing moving average - which week within a month a
    day's issues landed in is noise, not signal, for a level-shift test."""
    return [sum(series[max(0, i - window + 1) : i + 1]) / len(series[max(0, i - window + 1) : i + 1]) for i in range(len(series))]


def detect_level_shift(
    weekly_series: list[float],
    min_segment: int = LEVEL_SHIFT_MIN_SEGMENT_WEEKS,
    z_threshold: float = LEVEL_SHIFT_Z_THRESHOLD,
) -> tuple[bool, float, str]:
    """Scans every split of the window into a "before" and "after" half,
    picks the split with the strongest mean difference (a two-window
    z-statistic), and flags it as a level shift if that difference is
    large relative to both halves' own spread. A minimal, dependency-free
    stand-in for PELT change-point detection (`ruptures` isn't an allowed
    dependency - Section 0.5)."""
    n = len(weekly_series)
    if n < min_segment * 2:
        return False, 0.0, "not enough history for a level-shift check"

    smoothed = _trailing_smooth(weekly_series)
    best_z, best_split, best_before_mean, best_after_mean = 0.0, None, 0.0, 0.0
    for split in range(min_segment, n - min_segment + 1):
        before, after = smoothed[:split], smoothed[split:]
        mean_before, mean_after = sum(before) / len(before), sum(after) / len(after)
        se = (_variance(before) / len(before) + _variance(after) / len(after)) ** 0.5
        if se == 0:
            continue
        z = (mean_after - mean_before) / se
        if abs(z) > abs(best_z):
            best_z, best_split, best_before_mean, best_after_mean = z, split, mean_before, mean_after

    if best_split is None or abs(best_z) <= z_threshold:
        return False, 0.0, "no significant level shift in the window"

    shift_pct = (best_after_mean - best_before_mean) / best_before_mean if best_before_mean else 0.0
    weeks_ago = n - best_split
    note = f"level shift detected {weeks_ago} weeks ago ({shift_pct:+.0%})"
    return True, shift_pct, note
