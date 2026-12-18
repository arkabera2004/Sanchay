import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.forecasters.steady import forecast_steady
from wayam_sanchay.models import forecast

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_next_months_continues_right_after_the_history():
    months = _history_months(AS_OF)
    from wayam_sanchay.models import next_months

    future = next_months(months, 12)
    assert len(future) == 12
    assert future[0] == dt.date(2026, 12, 1)
    assert future[-1] == dt.date(2027, 11, 1)


def test_forecast_steady_on_a_flat_series_returns_a_flat_forecast():
    series = [100.0] * 36
    months = _history_months(AS_OF)
    result = forecast_steady(series, months, horizon=6)
    assert len(result.q50) == len(result.q10) == len(result.q90) == 6
    for q50 in result.q50:
        assert 90 <= q50 <= 110
    for lo, mid, hi in zip(result.q10, result.q50, result.q90, strict=True):
        assert lo <= mid <= hi


def test_forecast_steady_picks_damped_trend_for_a_real_trend():
    series = [100.0 + 20.0 * i for i in range(36)]
    months = _history_months(AS_OF)
    result = forecast_steady(series, months, horizon=3)
    assert result.model == "damped-trend ETS"
    assert result.q50[0] > series[-1]


def test_forecast_dispatches_to_steady_by_pattern_label():
    series = [100.0] * 36
    months = _history_months(AS_OF)
    result = forecast(series, months, "Steady", horizon=3)
    assert len(result.q50) == 3


def test_forecast_steady_against_a_real_generated_steady_pair():
    months = _history_months(AS_OF)
    with (DATA_DIR / "item_depot.csv").open() as f:
        steady_key = next(
            (r["pl_number"], r["depot_code"]) for r in csv.DictReader(f) if r["pattern"] == "Steady"
        )
    with (DATA_DIR / "imms_issues.csv").open() as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)
    series = monthly_series_for_range(totals.get(steady_key, {}), months)

    result = forecast_steady(series, months, horizon=12)
    assert result.model in ("SES", "damped-trend ETS")
    assert len(result.q50) == 12
    assert all(v >= 0 for v in result.q10 + result.q50 + result.q90)
