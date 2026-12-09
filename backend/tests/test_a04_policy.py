from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.agents.a04_policy import safety_stocks
from sanchay.node import current_run_id


def test_safety_stock_higher_for_vital_than_desirable():
    forecast = ForecastResult(key=(1, 1), model="AutoETS", p50=1000, p10=800, p90=1200, backtest_error=0.1, confidence="normal")
    lead_time_by_key = {(1, 1): (45.0, 5.0)}

    token = current_run_id.set("test")
    try:
        vital = safety_stocks({(1, 1): forecast}, lead_time_by_key, {1: "vital"})
        desirable = safety_stocks({(1, 1): forecast}, lead_time_by_key, {1: "desirable"})
    finally:
        current_run_id.reset(token)

    assert vital[(1, 1)] > desirable[(1, 1)]
    assert vital[(1, 1)] > 0
