from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.agents.a05_cover import days_of_cover, priority_for_days_left
from sanchay.node import current_run_id


def test_days_of_cover_uses_p50_daily_rate():
    forecast = ForecastResult(key=(1, 1), model="AutoETS", p50=300, p10=250, p90=350, backtest_error=0.1, confidence="normal")

    token = current_run_id.set("test")
    try:
        result = days_of_cover({(1, 1): 300.0}, {(1, 1): forecast})
    finally:
        current_run_id.reset(token)

    assert result[(1, 1)] == 30  # 300 on hand / (300/30 per day) = 30 days


def test_priority_buckets():
    assert priority_for_days_left(10) == "critical"
    assert priority_for_days_left(90) == "warning"
    assert priority_for_days_left(200) == "info"
