import math

from wayam_sanchay.policy import daily_rate, days_of_cover, safety_stock, z_for_criticality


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
