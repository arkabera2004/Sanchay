from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.agents.a04_policy import safety_stocks, service_levels
from sanchay.models import Item
from sanchay.node import current_run_id
from sanchay.rules import get_rule


def test_service_levels_match_rule_book():
    item = Item(id=1, pl_number="PL-00000000", description="x", category="x", criticality="vital", unit="nos", lot_size=1)
    token = current_run_id.set("test")
    try:
        levels = service_levels({1: item})
    finally:
        current_run_id.reset(token)
    assert levels[1] == get_rule("service_level_vital").value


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
