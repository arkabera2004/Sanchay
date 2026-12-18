"""Cross-cutting forecaster properties (Board 4 S4.15): determinism, no
negatives, and the conformal band's empirical coverage - run against
real generated series for every pattern, not just synthetic ones.
"""

import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.backtest import rolling_origin_forecasts
from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.confidence import conformal_margin, widen_to_margin
from wayam_sanchay.models import forecast

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)
PATTERNS_TO_CHECK = ["Steady", "Seasonal", "Lumpy"]  # New needs extra kwargs - covered separately


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def _one_series_per_pattern() -> dict[str, list[float]]:
    months = _history_months(AS_OF)
    with (DATA_DIR / "item_depot.csv").open() as f:
        pairs = list(csv.DictReader(f))
    with (DATA_DIR / "imms_issues.csv").open() as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)

    series_by_pattern = {}
    for pattern in PATTERNS_TO_CHECK:
        key = next((p["pl_number"], p["depot_code"]) for p in pairs if p["pattern"] == pattern)
        series_by_pattern[pattern] = monthly_series_for_range(totals.get(key, {}), months)
    return series_by_pattern


def test_forecasts_are_deterministic_for_every_pattern():
    months = _history_months(AS_OF)
    for pattern, series in _one_series_per_pattern().items():
        first = forecast(series, months, pattern, horizon=6)
        second = forecast(series, months, pattern, horizon=6)
        assert first.q50 == second.q50, f"{pattern} forecast was not deterministic"


def test_forecasts_are_never_negative_for_every_pattern():
    months = _history_months(AS_OF)
    for series in _one_series_per_pattern().values():
        for pattern in PATTERNS_TO_CHECK:
            result = forecast(series, months, pattern, horizon=12)
            assert all(v >= 0 for v in result.q10 + result.q50 + result.q90)


def test_conformal_widened_band_improves_backtest_coverage():
    """Over a real Steady pair's own 12-origin backtest, widening the
    model's own band to the conformal margin should cover at least as
    many origins as the raw, unwidened band did - conformal calibration
    is meant to be a floor on coverage, not make it worse."""
    months = _history_months(AS_OF)
    series = _one_series_per_pattern()["Steady"]

    rows = rolling_origin_forecasts(series, months, "Steady", n_origins=12)
    margin = conformal_margin(rows, coverage=0.80)

    raw_covered = 0
    widened_covered = 0
    for row in rows:
        result = forecast(series[: months.index(row["month"])], months[: months.index(row["month"])], "Steady", horizon=1)
        q10, q90 = widen_to_margin(result.q10, result.q90, margin)
        raw_covered += int(result.q10[0] <= row["actual"] <= result.q90[0])
        widened_covered += int(q10[0] <= row["actual"] <= q90[0])

    assert widened_covered >= raw_covered
