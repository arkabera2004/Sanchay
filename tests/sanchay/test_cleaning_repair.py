from wayam_sanchay.cleaning import cap_outliers, repair_stockout_months


def test_repair_stockout_months_replaces_only_flagged_months():
    series = [100, 100, 0, 100, 100, 100, 100]
    days_at_zero = [0, 0, 30, 0, 0, 0, 0]
    repaired, flags = repair_stockout_months(series, days_at_zero, threshold_days=7, window=3)
    assert flags == [False, False, True, False, False, False, False]
    assert repaired[2] == 100  # surrounded entirely by 100s
    assert repaired[0] == 100 and repaired[3] == 100  # untouched months unchanged


def test_repair_stockout_months_leaves_short_zero_runs_alone():
    series = [100, 100, 0, 100, 100]
    days_at_zero = [0, 0, 3, 0, 0]  # below the 7-day threshold
    repaired, flags = repair_stockout_months(series, days_at_zero, threshold_days=7)
    assert flags == [False, False, False, False, False]
    assert repaired == series


def test_cap_outliers_caps_a_steady_series_spike():
    series = [100, 105, 95, 1000, 102, 98, 101]
    capped, flags = cap_outliers(series, pattern="Steady", window=3, multiplier=5.0)
    assert flags[3] is True
    assert capped[3] < 1000
    assert capped[0] == 100  # untouched values unchanged


def test_cap_outliers_never_touches_lumpy():
    series = [0, 0, 0, 1000, 0, 0, 0]
    capped, flags = cap_outliers(series, pattern="Lumpy")
    assert capped == series
    assert all(f is False for f in flags)
