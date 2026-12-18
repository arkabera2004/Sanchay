"""Pattern labelling (Syntetos-Boylan) and level-shift detection (Board 3,
Stage 3 S3.07-S3.08). `statsmodels` (STL) and `ruptures` (PELT) are both
allowed dependencies per Board 1's stack (Section 0.5's "ask before adding
anything beyond lightgbm/shap" meant beyond the full seven-package stack,
not instead of it - see DECISIONS.md), so both are used directly rather
than hand-rolled.
"""

from __future__ import annotations

import datetime as dt
from collections import Counter

import numpy as np
import pandas as pd
import ruptures as rpt
from scipy.stats import ttest_ind
from statsmodels.stats.oneway import anova_oneway
from statsmodels.tsa.seasonal import STL

from wayam_sanchay.cleaning import cap_outliers

LEVEL_SHIFT_WINDOW_WEEKS = 26
LEVEL_SHIFT_MIN_SEGMENT_WEEKS = 4
LEVEL_SHIFT_Z_THRESHOLD = 0.8

SEASON_LENGTH = 12
LUMPY_ADI_THRESHOLD = 1.32
LUMPY_CV2_THRESHOLD = 0.49
SEASONAL_STRENGTH_THRESHOLD = 0.30
NEW_ITEM_MIN_MONTHS = 6

# STL's "seasonal" smoother length (odd, >= 7) - chosen from {7, 13, 25, 35}
# on a random half of groundtruth_pairs.csv (seed 73), scored on the other
# half (S3.G4). 7 (statsmodels' own default) won; the others all scored a
# few points lower. See DECISIONS.md for the measured held-out accuracy
# and confusion matrix - this tuning doesn't fix Board 4's 0.30 threshold
# being miscalibrated for this generator's noise level.
SEASONAL_SMOOTHER = 7

# Fixed up front (S3.H1), not tuned against groundtruth: with only 36
# months (3 observations per calendar month), STL's F_s on pure noise
# lands around 0.33 - above Board 4's 0.30 - so Seasonal also requires
# this one-way ANOVA p-value (of the detrended series, grouped by
# calendar month) to be significant.
SEASONAL_ANOVA_P_THRESHOLD = 0.01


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


def _normalized_stl(series: list[float], season_length: int, seasonal_smoother: int):
    """statsmodels' STL(period=season_length, robust=True) on the series
    divided by its own mean (Board 4), or None for a too-short or
    near-constant series where the decomposition is degenerate."""
    n = len(series)
    if n < season_length * 2:
        return None
    mean = sum(series) / n
    if mean == 0 or sum((v - mean) ** 2 for v in series) / n < (0.01 * mean) ** 2:
        return None
    normalized = [v / mean for v in series]
    index = pd.date_range("2000-01-01", periods=n, freq="MS")
    return STL(pd.Series(normalized, index=index), period=season_length, seasonal=seasonal_smoother, robust=True).fit()


def seasonal_strength(series: list[float], season_length: int = SEASON_LENGTH, seasonal_smoother: int = SEASONAL_SMOOTHER) -> float:
    """F_s = max(0, 1 - Var(R)/Var(S+R)) (Hyndman & Athanasopoulos)."""
    result = _normalized_stl(series, season_length, seasonal_smoother)
    if result is None:
        return 0.0
    var_sr = (result.seasonal + result.resid).var()
    if var_sr == 0:
        return 0.0
    return max(0.0, 1 - result.resid.var() / var_sr)


def seasonal_anova_pvalue(series: list[float], season_length: int = SEASON_LENGTH, seasonal_smoother: int = SEASONAL_SMOOTHER) -> float:
    """One-way ANOVA p-value of the detrended (seasonal + residual)
    series, grouped by position-in-cycle (calendar month) - the
    significance gate F_s alone doesn't provide on a short series (S3.H1)."""
    result = _normalized_stl(series, season_length, seasonal_smoother)
    if result is None:
        return 1.0
    detrended = (result.seasonal + result.resid).to_numpy()
    groups = np.arange(len(detrended)) % season_length
    return float(anova_oneway(detrended, groups, use_var="equal").pvalue)


def monsoon_pvalue(series: list[float], months: list[dt.date], season_length: int = SEASON_LENGTH, seasonal_smoother: int = SEASONAL_SMOOTHER) -> float:
    """Welch t-test p-value of the detrended series' July-September
    values against the rest of the year (Board 5's monsoon-peak Seasonal
    shape). A 12-group ANOVA has too little power with 3 observations per
    group for a shape concentrated in just 3 of those groups (S3.I1) - a
    two-group test over the same months has more."""
    result = _normalized_stl(series, season_length, seasonal_smoother)
    if result is None:
        return 1.0
    detrended = (result.seasonal + result.resid).to_numpy()
    monsoon_positions = {i % season_length for i, m in enumerate(months[:season_length]) if m.month in (7, 8, 9)}
    monsoon = [v for i, v in enumerate(detrended) if (i % season_length) in monsoon_positions]
    other = [v for i, v in enumerate(detrended) if (i % season_length) not in monsoon_positions]
    if len(monsoon) < 2 or len(other) < 2:
        return 1.0
    return float(ttest_ind(monsoon, other, equal_var=False).pvalue)


def months_of_history(series: list[float]) -> int:
    """How many trailing months have any recorded issue, counting from the
    first month with demand — a short span (a recent first appearance) is
    the real "New item" signal, not a stocked_since date on its own."""
    nonzero = [i for i, v in enumerate(series) if v > 0]
    if not nonzero:
        return 0
    return len(series) - nonzero[0]


def classify_pattern(
    series: list[float], months_with_any_history: int | None = None, months: list[dt.date] | None = None,
) -> tuple[str, float, float, float]:
    """Returns (label, adi, cv2, seasonal_strength_value).

    `months_with_any_history` may be passed explicitly (e.g. from a known
    stocked_since); otherwise it's derived from the series itself.
    `months` (the series' own calendar dates) enables the monsoon test
    (S3.I1) alongside the 12-group ANOVA; without it, only the ANOVA
    gates Seasonal."""
    history = months_of_history(series) if months_with_any_history is None else months_with_any_history
    if history < NEW_ITEM_MIN_MONTHS:
        return "New", 0.0, 0.0, 0.0

    adi, cv2 = compute_adi_cv2(series)
    if adi > LUMPY_ADI_THRESHOLD or cv2 > LUMPY_CV2_THRESHOLD:
        return "Lumpy", adi, cv2, 0.0

    strength = seasonal_strength(series)
    if strength > SEASONAL_STRENGTH_THRESHOLD:
        significant = seasonal_anova_pvalue(series) < SEASONAL_ANOVA_P_THRESHOLD
        if not significant and months is not None:
            significant = monsoon_pvalue(series, months) < SEASONAL_ANOVA_P_THRESHOLD
        if significant:
            return "Seasonal", adi, cv2, strength
    return "Steady", adi, cv2, strength


def monthly_seasonal_index(series: list[float], months: list[dt.date]) -> dict[int, float]:
    """A multiplicative seasonal factor per calendar month (1-12) from the
    pair's own 36-month STL decomposition - used to deseasonalize its
    weekly UDM series before level-shift detection, so a real monsoon
    swing isn't mistaken for a level shift (or vice versa)."""
    index = pd.DatetimeIndex([dt.datetime(m.year, m.month, m.day) for m in months])
    result = STL(pd.Series(series, index=index), period=SEASON_LENGTH, robust=True).fit()
    level = sum(series) / len(series)
    by_month: dict[int, list[float]] = {}
    for month, value in zip(months, result.seasonal, strict=True):
        by_month.setdefault(month.month, []).append(value)
    return {m: 1 + (sum(vals) / len(vals)) / level for m, vals in by_month.items()} if level else {}


def week_start_dates(as_of: dt.date, weeks: int = LEVEL_SHIFT_WINDOW_WEEKS) -> list[dt.date]:
    """The same week boundaries weekly_net_demand buckets into."""
    window_start = as_of - dt.timedelta(days=7 * weeks)
    return [window_start + dt.timedelta(days=7 * i) for i in range(weeks)]


def dedupe_ledger_rows(rows: list[dict]) -> list[dict]:
    """Exact full-row duplicates (same pl/depot/date/kind/qty) are the same
    UDM transaction recorded twice - keep one copy, same approach as
    cleaning.dedupe_issues for imms_issues.csv's own schema."""
    seen: Counter[tuple] = Counter()
    deduped = []
    for r in rows:
        sig = (r["pl_number"], r["depot_code"], r["date"], r["kind"], r["qty"])
        seen[sig] += 1
        if seen[sig] == 1:
            deduped.append(r)
    return deduped


def weekly_net_demand(ledger_rows: list[dict], as_of: dt.date, weeks: int = LEVEL_SHIFT_WINDOW_WEEKS) -> list[float]:
    """Net weekly demand (issues minus returns - already the "negative
    correction" for a return; transfers aren't demand) for one pair's UDM
    ledger rows, deduped first, for the `weeks` weeks ending the day
    before `as_of` (Board 5: UDM history runs through `as_of`'s eve, via
    the generator's own partial-current-month extension)."""
    window_start = as_of - dt.timedelta(days=7 * weeks)
    totals = [0.0] * weeks
    for row in dedupe_ledger_rows(ledger_rows):
        row_date = dt.date.fromisoformat(row["date"])
        offset = (row_date - window_start).days // 7
        if 0 <= offset < weeks:
            sign = 1 if row["kind"] == "issue" else -1 if row["kind"] == "return" else 0
            totals[offset] += sign * float(row["qty"])
    return totals


# Chosen once by hand and left fixed (Board 4 asks for a penalty chosen
# once, logged, rather than searched per series), tested against a flat
# noisy series, an obvious step, and the hero's own real deseasonalized
# series - the candidate change points were identical across 0.5-8 on
# all three, so 3.0 was picked as a round middle value. The real
# significance gate is LEVEL_SHIFT_Z_THRESHOLD (0.8, not the usual 2):
# a 6-8 week "after" segment is short enough that even a real,
# correctly-placed shift's own z rarely clears 2.
LEVEL_SHIFT_PELT_PENALTY = 3.0


def detect_level_shift(
    weekly_series: list[float],
    week_dates: list[dt.date] | None = None,
    seasonal_index: dict[int, float] | None = None,
    min_segment: int = LEVEL_SHIFT_MIN_SEGMENT_WEEKS,
    z_threshold: float = LEVEL_SHIFT_Z_THRESHOLD,
) -> tuple[bool, float, str]:
    """Outlier-guards the weekly series (5x rolling median cap), optionally
    deseasonalizes it first (dividing each week by its own calendar
    month's seasonal index - pass `week_dates`/`seasonal_index` together
    to enable this), then finds every change point with ruptures' PELT
    (Board 4) at a fixed penalty and reports the LAST (most recent) one as
    a level shift, if its before/after means differ by more than
    `z_threshold` pooled standard errors."""
    n = len(weekly_series)
    if n < min_segment * 2:
        return False, 0.0, "not enough history for a level-shift check"

    cleaned, _ = cap_outliers(weekly_series, pattern="Steady")
    if week_dates is not None and seasonal_index is not None:
        adjusted = [cleaned[i] / seasonal_index.get(week_dates[i].month, 1.0) for i in range(n)]
    else:
        adjusted = cleaned

    signal = np.array(adjusted, dtype=float).reshape(-1, 1)
    algo = rpt.Pelt(model="l2", min_size=min_segment).fit(signal)
    change_points = [bp for bp in algo.predict(pen=LEVEL_SHIFT_PELT_PENALTY) if bp < n]
    if not change_points:
        return False, 0.0, "no change point found in the window"
    split = change_points[-1]

    before, after = adjusted[:split], adjusted[split:]
    mean_before, mean_after = sum(before) / len(before), sum(after) / len(after)
    se = (_variance(before) / len(before) + _variance(after) / len(after)) ** 0.5
    z = (mean_after - mean_before) / se if se else 0.0

    if abs(z) <= z_threshold:
        return False, 0.0, "no significant level shift in the window"

    shift_pct = (mean_after - mean_before) / mean_before if mean_before else 0.0
    weeks_ago = n - split
    note = f"level shift detected {weeks_ago} weeks ago ({shift_pct:+.0%})"
    return True, shift_pct, note
