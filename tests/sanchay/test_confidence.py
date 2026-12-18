from wayam_sanchay.confidence import confidence_band, conformal_margin, widen_to_margin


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
