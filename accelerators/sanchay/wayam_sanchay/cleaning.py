"""Cleans the raw imms_issues.csv extract and builds the monthly demand
series each pair's forecaster will read (Board 4 step 1, S3.03-S3.04).

Dedupe: an exact full-row match (same pl/depot/date/qty/unit/late_posting/
posted_on) is treated as the same transaction recorded twice — only one
copy is kept. Negative corrections net straight into the month's total
(they're already negative in the source). Missing units are a data-quality
flag only; they don't change the quantity math.
"""

from __future__ import annotations

import datetime as dt
from collections import Counter, defaultdict


def dedupe_issues(rows: list[dict]) -> tuple[list[dict], int]:
    seen: Counter[tuple] = Counter()
    deduped = []
    for r in rows:
        sig = (r["pl_number"], r["depot_code"], r["date"], r["qty"], r["unit"], r["late_posting"], r["posted_on"])
        seen[sig] += 1
        if seen[sig] == 1:
            deduped.append(r)
    n_dropped = len(rows) - len(deduped)
    return deduped, n_dropped


def build_monthly_totals(rows: list[dict]) -> dict[tuple[str, str], dict[str, float]]:
    """{(pl, depot): {"YYYY-MM": net_qty}} — the actual transaction date
    (not posted_on) decides which month a figure belongs to, since that's
    the real demand signal; posted_on only matters for lateness reporting."""
    totals: dict[tuple[str, str], dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for r in rows:
        key = (r["pl_number"], r["depot_code"])
        month = r["date"][:7]
        totals[key][month] += int(r["qty"])
    return {k: dict(v) for k, v in totals.items()}


def monthly_series_for_range(monthly_totals: dict[str, float], months: list[dt.date]) -> list[float]:
    """Aligns a pair's {month: qty} dict to an explicit month list, filling
    any month with no issue rows as 0 (not missing — genuinely no demand)."""
    return [max(0.0, monthly_totals.get(m.strftime("%Y-%m"), 0.0)) for m in months]


def _rolling_median(series: list[float], center: int, window: int, exclude: set[int]) -> float | None:
    lo, hi = max(0, center - window), min(len(series), center + window + 1)
    values = sorted(series[i] for i in range(lo, hi) if i != center and i not in exclude)
    if not values:
        return None
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2


def repair_stockout_months(
    series: list[float], days_at_zero: list[int], threshold_days: int = 7, window: int = 6,
) -> tuple[list[float], list[bool]]:
    """A month with > threshold_days at zero stock couldn't show its real
    demand (nothing was left to issue) — repairs it with a rolling-median
    "fitted" estimate from nearby non-flagged months, flags it, and keeps
    the raw value available separately (callers already have `series` for
    that — this returns the repaired series + a parallel flag list)."""
    flagged = {i for i, d in enumerate(days_at_zero) if d > threshold_days}
    repaired = list(series)
    was_repaired = [False] * len(series)
    for i in flagged:
        estimate = _rolling_median(series, i, window, flagged)
        if estimate is not None:
            repaired[i] = estimate
            was_repaired[i] = True
    return repaired, was_repaired


def cap_outliers(series: list[float], pattern: str, window: int = 6, multiplier: float = 5.0) -> tuple[list[float], list[bool]]:
    """Caps any point more than `multiplier`x its rolling median — for
    fitting purposes only, never applied to Lumpy series (an occasional
    huge lot is the real signal there, not noise)."""
    if pattern == "Lumpy":
        return list(series), [False] * len(series)
    capped = list(series)
    was_capped = [False] * len(series)
    for i, value in enumerate(series):
        median = _rolling_median(series, i, window, set())
        if median and median > 0 and value > multiplier * median:
            capped[i] = multiplier * median
            was_capped[i] = True
    return capped, was_capped
