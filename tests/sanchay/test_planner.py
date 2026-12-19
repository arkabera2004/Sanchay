from wayam_sanchay.planner import days_without_stock, estimate_cost_now, estimate_wagons_held_up


def test_estimate_cost_now_hand_worked():
    assert estimate_cost_now(qty=100.0, unit_rate_rs=50.0) == 5000.0


def test_estimate_wagons_held_up_hand_worked():
    """net_need=250, pack_size=100 -> ceil(250/100) = 3."""
    assert estimate_wagons_held_up(net_need=250.0, pack_size=100) == 3


def test_estimate_wagons_held_up_is_zero_for_no_shortage():
    assert estimate_wagons_held_up(net_need=0.0, pack_size=100) == 0


def test_estimate_wagons_held_up_floors_at_one_for_any_real_shortage():
    assert estimate_wagons_held_up(net_need=1.0, pack_size=1000) == 1


def test_days_without_stock_hand_worked():
    """cover=10, L=20, sd_L=5 -> low = 20-5-10=5, high = 20+5-10=15."""
    low, high = days_without_stock(cover=10.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    assert low == 5.0
    assert high == 15.0


def test_days_without_stock_floors_at_zero_when_cover_exceeds_lead_time():
    low, high = days_without_stock(cover=100.0, lead_time_days=20.0, sd_lead_time_days=5.0)
    assert low == 0.0
    assert high == 0.0
