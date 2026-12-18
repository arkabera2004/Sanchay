import datetime as dt

from wayam_sanchay.models import ForecastResult
from wayam_sanchay.rules import apply_output_rules, safe_forecast

AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_apply_output_rules_clamps_negative_and_rounds():
    months = [dt.date(2027, 1, 1)]
    result = ForecastResult(model="x", horizon_months=months, q10=[-5.4], q50=[10.6], q90=[20.2])
    rule_applied = apply_output_rules(result)
    assert rule_applied.q10 == [0]
    assert rule_applied.q50 == [11]
    assert rule_applied.q90 == [20]


def test_apply_output_rules_keeps_quantiles_ordered_after_rounding():
    months = [dt.date(2027, 1, 1)]
    result = ForecastResult(model="x", horizon_months=months, q10=[9.6], q50=[9.6], q90=[9.6])
    rule_applied = apply_output_rules(result)
    assert rule_applied.q10[0] <= rule_applied.q50[0] <= rule_applied.q90[0]


def test_safe_forecast_falls_back_for_an_unknown_pattern():
    months = _history_months(AS_OF)
    series = [100.0] * 36
    result = safe_forecast(series, months, "NotAPattern", horizon=3)
    assert result.model == "fallback (trailing average)"
    assert len(result.q50) == 3
    assert all(v >= 0 for v in result.q10 + result.q50 + result.q90)


def test_safe_forecast_uses_the_real_model_when_it_succeeds():
    months = _history_months(AS_OF)
    series = [100.0 + i for i in range(36)]
    result = safe_forecast(series, months, "Steady", horizon=3)
    assert result.model != "fallback (trailing average)"
