import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.forecasters.seasonal import forecast_seasonal, grouped_shap_drivers
from wayam_sanchay.forecasters.seasonal_features import build_features, build_future_features, month_cycle
from wayam_sanchay.models import forecast

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_month_cycle_wraps_december_to_january_smoothly():
    dec = month_cycle(dt.date(2026, 12, 1))
    jan = month_cycle(dt.date(2027, 1, 1))
    # adjacent months should be close in (sin, cos) space, not at opposite ends
    distance = ((dec[0] - jan[0]) ** 2 + (dec[1] - jan[1]) ** 2) ** 0.5
    assert distance < 0.6


def test_build_features_lag_12_is_zero_in_the_first_year():
    months = _history_months(AS_OF)
    series = list(range(36))
    rows = build_features(months, series)
    assert rows[0][3] == 0.0
    assert rows[12][3] == series[0]


def test_build_future_features_lag_12_reads_from_the_last_year_of_history():
    months = _history_months(AS_OF)
    series = list(range(36))
    future_months = months[-12:]  # stand-in horizon, just to exercise the lookup
    rows = build_future_features(future_months, months, series)
    assert rows[0][3] == series[36 - 12]


def test_forecast_seasonal_quantiles_are_ordered_and_non_negative():
    months = _history_months(AS_OF)
    series = [100 + 80 * (m.month in (7, 8, 9)) + (i % 3) for i, m in enumerate(months)]
    result = forecast_seasonal(series, months, horizon=6)
    assert result.model == "LightGBM quantile"
    assert len(result.q50) == 6
    for lo, mid, hi in zip(result.q10, result.q50, result.q90, strict=True):
        assert 0 <= lo <= mid <= hi
    assert "sarima_challenger_aic" in result.drivers
    assert "seasonality" in result.drivers
    assert "trend" in result.drivers
    assert "year_ago_level" in result.drivers


def test_grouped_shap_drivers_sums_month_sin_and_cos_into_seasonality():
    import lightgbm as lgb

    months = _history_months(AS_OF)
    series = [100 + 80 * (m.month in (7, 8, 9)) + (i % 3) for i, m in enumerate(months)]
    features = build_features(months, series)
    model = lgb.LGBMRegressor(objective="quantile", alpha=0.5, n_estimators=30, max_depth=3, min_child_samples=3, verbosity=-1)
    model.fit(features, series)
    drivers = grouped_shap_drivers(model, features)
    assert set(drivers) == {"seasonality", "trend", "year_ago_level"}
    assert all(v >= 0 for v in drivers.values())


def test_forecast_dispatches_to_seasonal_by_pattern_label():
    months = _history_months(AS_OF)
    series = [100 + 80 * (m.month in (7, 8, 9)) for m in months]
    result = forecast(series, months, "Seasonal", horizon=3)
    assert len(result.q50) == 3


def test_forecast_seasonal_against_the_real_hero_pair():
    months = _history_months(AS_OF)
    with (DATA_DIR / "imms_issues.csv").open() as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)
    series = monthly_series_for_range(totals.get(("3010 2217", "WD-A"), {}), months)

    result = forecast_seasonal(series, months, horizon=12)
    assert len(result.q50) == 12
    assert all(v >= 0 for v in result.q10 + result.q50 + result.q90)
