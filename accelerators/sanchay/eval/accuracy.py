"""Board 4 accuracy measurement (S4R.01-S4R.02). Eval-only: this module
reads groundtruth_pairs.csv and item_depot.csv, which the forecaster
itself never does.
"""

from __future__ import annotations

import datetime as dt

from wayam_sanchay.backtest import aggregate_quarterly, rolling_origin_forecasts

NEW_MIN_REAL_MONTHS = 3


def pair_accuracy(rows: list[dict]) -> float:
    """1 - WAPE over a single pair's backtest rows, floored at 0."""
    total_actual = sum(r["actual"] for r in rows)
    if total_actual == 0:
        return 1.0 if all(r["forecast"] == 0 for r in rows) else 0.0
    wape = sum(abs(r["actual"] - r["forecast"]) for r in rows) / total_actual
    return max(0.0, 1 - wape)


def pooled_accuracy(rows_by_pair: list[list[dict]]) -> float:
    """Board 4's overall/per-pattern accuracy: pooled WAPE across every
    row of every pair in the group, floored at 0 (not the mean of each
    pair's own accuracy)."""
    all_rows = [r for rows in rows_by_pair for r in rows]
    if not all_rows:
        return 0.0
    total_actual = sum(r["actual"] for r in all_rows)
    if total_actual == 0:
        return 1.0 if all(r["forecast"] == 0 for r in all_rows) else 0.0
    wape = sum(abs(r["actual"] - r["forecast"]) for r in all_rows) / total_actual
    return max(0.0, 1 - wape)


def bias(rows_by_pair: list[list[dict]]) -> float:
    """sum(forecast - actual) / sum(actual) across every row."""
    all_rows = [r for rows in rows_by_pair for r in rows]
    total_actual = sum(r["actual"] for r in all_rows)
    if total_actual == 0:
        return 0.0
    return sum(r["forecast"] - r["actual"] for r in all_rows) / total_actual


def range_coverage(rows_by_pair: list[list[dict]]) -> float:
    """Share of actuals that fall inside [q10, q90]."""
    all_rows = [r for rows in rows_by_pair for r in rows]
    if not all_rows:
        return 0.0
    inside = sum(1 for r in all_rows if r["q10"] <= r["actual"] <= r["q90"])
    return inside / len(all_rows)


def aac_baseline_rows(rows: list[dict]) -> list[dict]:
    """Replaces each row's forecast with its own aac_baseline figure, so
    the AAC-method comparison is scored with the same accuracy function."""
    return [{**r, "forecast": r["aac_baseline"]} for r in rows]


def backtest_rows_for_pair(
    series: list[float], months: list[dt.date], pattern_label: str, **kwargs: object,
) -> list[dict]:
    """A pair's scored backtest rows, Lumpy aggregated to 3-month totals
    (Board 4); everything else stays monthly."""
    rows = rolling_origin_forecasts(series, months, pattern_label, **kwargs)
    if pattern_label == "Lumpy":
        return aggregate_quarterly(rows)
    return rows


def score_pairs(pairs: list[dict]) -> dict:
    """pairs: [{"pattern": str, "rows": list[dict], "real_months": int}].
    Returns per-pattern and overall pooled accuracy, bias, coverage, and
    the per-pair mean (for explaining the old number). New pairs with
    fewer than NEW_MIN_REAL_MONTHS real issue months are scored, but
    AAC-baseline comparison is skipped for New (Board 4: no AAC baseline
    for New)."""
    by_pattern: dict[str, list[list[dict]]] = {}
    per_pair_accuracy: dict[str, list[float]] = {}
    baseline_by_pattern: dict[str, list[list[dict]]] = {}

    for pair in pairs:
        pattern = pair["pattern"]
        if pattern == "New" and pair.get("real_months", 0) < NEW_MIN_REAL_MONTHS:
            continue
        rows = pair["rows"]
        by_pattern.setdefault(pattern, []).append(rows)
        per_pair_accuracy.setdefault(pattern, []).append(pair_accuracy(rows))
        if pattern != "New":
            baseline_by_pattern.setdefault(pattern, []).append(rows)

    result: dict = {"by_pattern": {}}
    all_rows_by_pair: list[list[dict]] = []
    for pattern, rows_by_pair in by_pattern.items():
        all_rows_by_pair.extend(rows_by_pair)
        entry = {
            "n": len(rows_by_pair),
            "pooled_accuracy": pooled_accuracy(rows_by_pair),
            "mean_of_pairs": sum(per_pair_accuracy[pattern]) / len(per_pair_accuracy[pattern]),
            "bias": bias(rows_by_pair),
            "range_coverage": range_coverage(rows_by_pair),
        }
        if pattern in baseline_by_pattern:
            entry["aac_baseline_accuracy"] = pooled_accuracy([aac_baseline_rows(r) for r in baseline_by_pattern[pattern]])
        result["by_pattern"][pattern] = entry

    result["overall"] = {
        "n": len(all_rows_by_pair),
        "pooled_accuracy": pooled_accuracy(all_rows_by_pair),
        "bias": bias(all_rows_by_pair),
        "range_coverage": range_coverage(all_rows_by_pair),
    }
    return result
