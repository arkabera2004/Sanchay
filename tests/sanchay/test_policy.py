import datetime as dt
import math

from wayam_sanchay.policy import (
    aac_proposed,
    daily_rate,
    days_of_cover,
    demand_qty,
    dues_on_time,
    exception_tags,
    expected_arrival,
    is_exception,
    max_cover_days_for_criticality,
    net_need,
    reorder_point,
    review_days_for_criticality,
    safety_stock,
    sd_daily_from_residuals,
    surplus_at_donor,
    transfer_qty,
    z_for_criticality,
)


def test_daily_rate_hand_worked():
    """900 units forecast for the next month -> 900/30 = 30/day."""
    assert daily_rate(900.0) == 30.0


def test_daily_rate_is_zero_for_no_forecast():
    assert daily_rate(0.0) == 0.0


def test_days_of_cover_hand_worked():
    """600 on hand at 30/day -> 20 days of cover."""
    assert days_of_cover(600.0, 30.0) == 20.0


def test_days_of_cover_is_infinite_at_zero_rate():
    assert days_of_cover(100.0, 0.0) == math.inf


def test_z_for_criticality_hand_worked():
    policy = {"service_level_by_criticality": {"safety": {"value": 0.99}, "desirable": {"value": 0.90}}}
    assert z_for_criticality("safety", policy) == 2.326
    assert z_for_criticality("desirable", policy) == 1.282


def test_safety_stock_hand_worked():
    """z=2, L=4, sd_daily=3, rate=5, sd_L=1:
    sqrt(4*9 + 25*1) = sqrt(61) = 7.810249...; *2 = 15.620499..."""
    assert abs(safety_stock(z=2.0, lead_time_days=4.0, sd_daily=3.0, rate=5.0, sd_lead_time_days=1.0) - 15.620499351813308) < 1e-9


def test_safety_stock_is_zero_with_no_variability():
    assert safety_stock(z=2.0, lead_time_days=4.0, sd_daily=0.0, rate=5.0, sd_lead_time_days=0.0) == 0.0


def test_max_cover_days_for_criticality_hand_worked():
    policy = {"max_cover_days_by_criticality": {"safety": {"value": 180}}}
    assert max_cover_days_for_criticality("safety", policy) == 180


def test_reorder_point_hand_worked_uncapped():
    """rate=10, L=5, safety=20 -> 10*5+20 = 70; cap = 100*10 = 1000, not binding."""
    assert reorder_point(rate=10.0, lead_time_days=5.0, stock_safety=20.0, max_cover_days=100.0) == 70.0


def test_reorder_point_hand_worked_capped():
    """rate=10, L=5, safety=2000 -> uncapped 2050; cap = 50*10 = 500 wins."""
    assert reorder_point(rate=10.0, lead_time_days=5.0, stock_safety=2000.0, max_cover_days=50.0) == 500.0


def test_aac_proposed_hand_worked():
    """12 months summing to 1000, pack size 30 -> 1000/30 = 33.33 ->
    round to 33 -> 990."""
    forecast = [100.0] * 9 + [25.0, 25.0, 50.0]  # sums to 1000
    assert aac_proposed(forecast, pack_size=30) == 990


def test_aac_proposed_with_no_pack_size_is_the_raw_sum():
    assert aac_proposed([10.0, 20.0], pack_size=0) == 30.0


def test_net_need_hand_worked():
    """200 forecast + 30 safety - 150 on hand - 20 due = 60."""
    assert net_need(forecast_over_window=200.0, stock_safety=30.0, on_hand=150.0, dues_on_time=20.0) == 60.0


def test_net_need_is_negative_when_well_stocked():
    assert net_need(forecast_over_window=50.0, stock_safety=10.0, on_hand=200.0, dues_on_time=0.0) == -140.0


def test_demand_qty_hand_worked_rounds_up_to_pack_size():
    """need=100, pack=30, aac=500 (10% floor = 50, 100 clears it) ->
    ceil(100/30) = 4 packs -> 120."""
    assert demand_qty(need=100.0, pack_size=30, aac=500.0) == 120


def test_demand_qty_skips_a_change_too_small_to_raise():
    """need=40 < 10% of aac=500 (50) -> skipped."""
    assert demand_qty(need=40.0, pack_size=30, aac=500.0) == 0.0


def test_demand_qty_skips_a_non_positive_need():
    assert demand_qty(need=-10.0, pack_size=30, aac=500.0) == 0.0


def test_surplus_at_donor_hand_worked():
    """on_hand=1000, rop=200, rate=5 -> 200 + 30*5 = 350; 1000-350=650."""
    assert surplus_at_donor(on_hand=1000.0, rop=200.0, rate=5.0, cover=130.0) == 650.0


def test_surplus_at_donor_is_zero_below_the_120_day_cover_gate():
    assert surplus_at_donor(on_hand=1000.0, rop=200.0, rate=5.0, cover=100.0) == 0.0


def test_surplus_at_donor_floors_at_zero():
    assert surplus_at_donor(on_hand=100.0, rop=200.0, rate=5.0, cover=130.0) == 0.0


def test_transfer_qty_capped_by_need():
    assert transfer_qty(surplus=650.0, need_until_order_lands=400.0) == 400.0


def test_transfer_qty_capped_by_surplus():
    assert transfer_qty(surplus=200.0, need_until_order_lands=400.0) == 200.0


def test_transfer_qty_floors_at_zero():
    assert transfer_qty(surplus=200.0, need_until_order_lands=-50.0) == 0.0


def test_transfer_qty_rounds_down_to_pack_size():
    """min(650, 420) = 420; floor(420/25)=16 packs -> 400."""
    assert transfer_qty(surplus=650.0, need_until_order_lands=420.0, pack_size=25) == 400.0


def test_transfer_qty_with_no_pack_size_is_unrounded():
    assert transfer_qty(surplus=650.0, need_until_order_lands=420.0) == 420.0


def test_expected_arrival_hand_worked():
    """promised Jan 1, late_share=0.5, buffer=14 -> +7 days -> Jan 8."""
    assert expected_arrival(dt.date(2026, 1, 1), late_share=0.5) == dt.date(2026, 1, 8)


def test_expected_arrival_is_unchanged_for_a_reliable_vendor():
    assert expected_arrival(dt.date(2026, 1, 1), late_share=0.0) == dt.date(2026, 1, 1)


def test_dues_on_time_hand_worked():
    as_of = dt.date(2026, 1, 1)
    orders = [
        {"promised_on": dt.date(2026, 1, 10), "qty": 100.0},  # arrival Jan 17 (late_share 0.5 -> +7) - inside
        {"promised_on": dt.date(2026, 2, 20), "qty": 50.0},  # arrival Feb 27 - outside a 20-day window
    ]
    assert dues_on_time(orders, as_of, window_days=20, late_share=0.5) == 100.0


def test_dues_on_time_is_zero_with_no_open_orders():
    assert dues_on_time([], dt.date(2026, 1, 1), window_days=20, late_share=0.1) == 0.0


def test_is_exception_hand_worked():
    assert is_exception(on_hand=50.0, dues=10.0, rop=60.0) is True
    assert is_exception(on_hand=50.0, dues=20.0, rop=60.0) is False


def test_exception_tags_can_be_several_at_once():
    tags = exception_tags(cover=20.0, criticality="safety", dues=5.0, transfer_possible=True, confidence_band="Low")
    assert tags == ["under 30 days", "safety", "transfer possible", "waiting on order", "low confidence"]


def test_exception_tags_empty_when_nothing_applies():
    assert exception_tags(cover=100.0, criticality="desirable", dues=0.0, transfer_possible=False, confidence_band="High") == []


def test_sd_daily_from_residuals_hand_worked():
    """Residuals [10, -10, 10, -10]: mean 0, variance = sum(100*4)/3 =
    133.33; /30 days = 4.444; sqrt = 2.1082..."""
    rows = [{"actual": 10.0, "forecast": 0.0}, {"actual": -10.0, "forecast": 0.0}, {"actual": 10.0, "forecast": 0.0}, {"actual": -10.0, "forecast": 0.0}]
    assert abs(sd_daily_from_residuals(rows) - 2.108185106778919) < 1e-9


def test_sd_daily_from_residuals_needs_at_least_two_rows():
    assert sd_daily_from_residuals([{"actual": 10.0, "forecast": 0.0}]) == 0.0


def test_review_days_for_criticality_hand_worked():
    policy = {"review_period_by_criticality": {"safety": {"value": "weekly"}, "essential": {"value": "every two weeks"}, "desirable": {"value": "monthly"}}}
    assert review_days_for_criticality("safety", policy) == 7
    assert review_days_for_criticality("essential", policy) == 14
    assert review_days_for_criticality("desirable", policy) == 30
