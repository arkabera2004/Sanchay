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
from statsmodels.tsa.seasonal import STL

from wayam_sanchay.cleaning import cap_outliers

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
    ledger rows, deduped first, for the `weeks` weeks ending at the ledger's
    own latest row (not `as_of` directly - the generator's own ledger ends
    at the last complete month before `as_of`'s month, so anchoring to
    `as_of` would leave the final week(s) partially empty and artificially
    low)."""
    deduped = dedupe_ledger_rows(ledger_rows)
    dates = [dt.date.fromisoformat(row["date"]) for row in deduped]
    window_end = max(dates) if dates else as_of - dt.timedelta(days=1)
    window_start = window_end - dt.timedelta(days=7 * weeks - 1)

    totals = [0.0] * weeks
    for row, row_date in zip(deduped, dates, strict=True):
        offset = (row_date - window_start).days // 7
        if 0 <= offset < weeks:
            sign = 1 if row["kind"] == "issue" else -1 if row["kind"] == "return" else 0
            totals[offset] += sign * float(row["qty"])
    return totals


def detect_level_shift(
    weekly_series: list[float],
    min_segment: int = LEVEL_SHIFT_MIN_SEGMENT_WEEKS,
    z_threshold: float = LEVEL_SHIFT_Z_THRESHOLD,
) -> tuple[bool, float, str]:
    """Outlier-guards the weekly series (5x rolling median cap, same rule
    as cleaning.cap_outliers), then finds the single strongest change
    point with ruptures' PELT-family binary segmentation (Board 4), and
    reports it as a level shift if the before/after means differ by more
    than `z_threshold` pooled standard errors."""
    n = len(weekly_series)
    if n < min_segment * 2:
        return False, 0.0, "not enough history for a level-shift check"

    cleaned, _ = cap_outliers(weekly_series, pattern="Steady")
    signal = np.array(cleaned, dtype=float).reshape(-1, 1)
    algo = rpt.Binseg(model="l2", min_size=min_segment).fit(signal)
    split = algo.predict(n_bkps=1)[0]

    before, after = cleaned[:split], cleaned[split:]
    mean_before, mean_after = sum(before) / len(before), sum(after) / len(after)
    se = (_variance(before) / len(before) + _variance(after) / len(after)) ** 0.5
    z = (mean_after - mean_before) / se if se else 0.0

    if abs(z) <= z_threshold:
        return False, 0.0, "no significant level shift in the window"

    shift_pct = (mean_after - mean_before) / mean_before if mean_before else 0.0
    weeks_ago = n - split
    note = f"level shift detected {weeks_ago} weeks ago ({shift_pct:+.0%})"
    return True, shift_pct, note
