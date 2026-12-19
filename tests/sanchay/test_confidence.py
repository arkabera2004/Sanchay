from wayam_sanchay.confidence import backtest_residuals, confidence_band, conformal_margin, split_conformal_range, widen_to_margin


def test_conformal_margin_hand_worked_value():
    """Residuals [1,2,3,4,5] (sorted), 80% coverage, n=5:
    rank = ceil(0.8*6)-1 = ceil(4.8)-1 = 5-1 = 4 -> residuals[4] = 5."""
    rows = [{"actual": 10.0, "forecast": 10.0 - r} for r in [3, 1, 5, 2, 4]]
    assert conformal_margin(rows, coverage=0.80) == 5.0


def test_conformal_margin_is_zero_with_no_history():
    assert conformal_margin([]) == 0.0


def test_widen_to_margin_widens_a_narrow_band_to_the_margin():
    q10, q90 = widen_to_margin([100.0], [104.0], margin=10.0)
    assert q90[0] - q10[0] == 10.0


def test_widen_to_margin_leaves_an_already_wide_band_alone():
    q10, q90 = widen_to_margin([80.0], [120.0], margin=10.0)
    assert q10[0] == 80.0
    assert q90[0] == 120.0


def test_confidence_band_thresholds():
    assert confidence_band(0.90, "Steady") == "High"
    assert confidence_band(0.70, "Steady") == "Medium"
    assert confidence_band(0.50, "Steady") == "Low"


def test_confidence_band_caps_new_at_medium():
    assert confidence_band(0.95, "New") == "Medium"
    assert confidence_band(0.50, "New") == "Low"


def test_backtest_residuals_is_signed_actual_minus_forecast():
    series = [10.0] * 36
    residuals = backtest_residuals(series, point_forecast=lambda s: s[-1] - 2)
    assert len(residuals) == 12
    assert all(abs(r - 2.0) < 1e-9 for r in residuals)


def test_split_conformal_range_hand_worked():
    """Residuals [-4,-2,0,2,4], point=10, 1 month ahead (sqrt(1)=1):
    10th pct of 5 sorted values by linear interpolation = -4 + 0.4*(-2-(-4))*... see _percentile;
    just check the band straddles point and widens with sqrt(months)."""
    residuals = [-4.0, -2.0, 0.0, 2.0, 4.0]
    lo1, hi1 = split_conformal_range(residuals, point=10.0, months_ahead=1)
    lo4, hi4 = split_conformal_range(residuals, point=10.0, months_ahead=4)
    assert lo1 <= 10.0 <= hi1
    assert (hi4 - lo4) > (hi1 - lo1)
    # sqrt(4)/sqrt(1) = 2, so the 4-month band should be ~2x the 1-month band
    assert abs((hi4 - lo4) - 2 * (hi1 - lo1)) < 1e-6


def test_split_conformal_range_floors_at_zero():
    residuals = [-100.0, -50.0, 0.0, 50.0, 100.0]
    lo, _hi = split_conformal_range(residuals, point=10.0, months_ahead=1)
    assert lo >= 0.0


def test_split_conformal_range_with_no_residuals_is_a_point():
    assert split_conformal_range([], point=5.0, months_ahead=3) == (5.0, 5.0)
