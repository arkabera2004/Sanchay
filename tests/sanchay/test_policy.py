from wayam_sanchay.policy import daily_rate


def test_daily_rate_hand_worked():
    """900 units forecast for the next month -> 900/30 = 30/day."""
    assert daily_rate(900.0) == 30.0


def test_daily_rate_is_zero_for_no_forecast():
    assert daily_rate(0.0) == 0.0
