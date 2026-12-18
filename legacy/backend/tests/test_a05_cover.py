import pytest

from sanchay.agents.a03_forecaster import ForecastResult
from sanchay.agents.a05_cover import classify_priority, days_of_cover, surplus_elsewhere
from sanchay.models import Policy
from sanchay.node import current_run_id
from sanchay.rules import get_rule


def test_days_of_cover_uses_p50_daily_rate():
    forecast = ForecastResult(key=(1, 1), model="AutoETS", p50=300, p10=250, p90=350, backtest_error=0.1, confidence="normal")

    token = current_run_id.set("test")
    try:
        result = days_of_cover({(1, 1): 300.0}, {(1, 1): forecast})
    finally:
        current_run_id.reset(token)

    assert result[(1, 1)] == 30  # 300 on hand / (300/30 per day) = 30 days


def test_priority_critical_when_cover_below_lead_time():
    # 20 days of cover vs a 45-day lead time: can't even make it to the next delivery.
    assert classify_priority(20, lead_time_mean_days=45, coverage_months=3, is_safety_item=False) == "critical"


def test_priority_critical_for_safety_item_under_30_days_even_with_short_lead_time():
    # 25 days of cover, a fast 10-day lead time (so the lead-time check alone wouldn't
    # fire) — still critical because it's a safety item under the 30-day NIL floor.
    assert classify_priority(25, lead_time_mean_days=10, coverage_months=3, is_safety_item=True) == "critical"


def test_priority_warning_between_lead_time_and_half_coverage():
    # lead time 45 + coverage(6mo)/2*30 = 45 + 90 = 135; 100 days falls in between.
    assert classify_priority(100, lead_time_mean_days=45, coverage_months=6, is_safety_item=False) == "warning"


def test_priority_info_well_beyond_lead_time_and_coverage():
    assert classify_priority(300, lead_time_mean_days=45, coverage_months=3, is_safety_item=False) == "info"


def test_priority_golden_brake_block():
    # PL-00231 @ DPO-WAG-01: 38 days of cover, vital (safety item), ~65-day lead time
    # (the slow vendor). Below the lead time outright, so critical either way.
    assert classify_priority(38, lead_time_mean_days=65, coverage_months=3, is_safety_item=True) == "critical"


def _policy(reorder_point: float) -> Policy:
    return Policy(item_id=1, depot_id=1, service_level=0.95, safety_stock=0.0, reorder_point=reorder_point, max_qty=0.0, proposed_aac=0.0)


def test_surplus_elsewhere_keeps_rop_plus_donor_margin():
    """Round 4 R9: a donor must retain ROP + transfer_donor_margin (months of its
    own p50 demand), not just bare ROP."""
    forecast = ForecastResult(key=(1, 1), model="AutoETS", p50=300.0, p10=250, p90=350, backtest_error=0.1, confidence="normal")
    policy = _policy(reorder_point=500.0)
    margin_qty = get_rule("transfer_donor_margin").value * 300.0  # 0.5 months * 300/mo = 150

    token = current_run_id.set("test")
    try:
        # 500 (ROP) + 150 (margin) + 100 (real surplus) = 750 on hand.
        surplus = surplus_elsewhere({(1, 1): 750.0}, {(1, 1): policy}, {(1, 1): forecast})
    finally:
        current_run_id.reset(token)

    assert surplus[(1, 1)] == pytest.approx(100.0)
    assert margin_qty == 150.0


def test_surplus_elsewhere_excludes_depot_that_would_dip_below_margin():
    forecast = ForecastResult(key=(1, 1), model="AutoETS", p50=300.0, p10=250, p90=350, backtest_error=0.1, confidence="normal")
    policy = _policy(reorder_point=500.0)

    token = current_run_id.set("test")
    try:
        # 500 (ROP) + 150 (margin) = 650 exactly — nothing left to give away.
        surplus = surplus_elsewhere({(1, 1): 650.0}, {(1, 1): policy}, {(1, 1): forecast})
    finally:
        current_run_id.reset(token)

    assert (1, 1) not in surplus
