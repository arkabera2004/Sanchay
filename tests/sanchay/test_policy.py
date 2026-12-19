import math

from wayam_sanchay.policy import daily_rate, days_of_cover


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
