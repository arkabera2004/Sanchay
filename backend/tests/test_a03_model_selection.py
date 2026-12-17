"""Round 4 R6: MASE/WAPE scoring and winner selection — pure-function tests,
no statsforecast cross_validation call needed (that's covered end-to-end by
test_golden_brake_block.py and test_api.py against the real seeded catalog)."""

from sanchay.agents.a03_forecaster import mase, pick_winner, wape


def test_mase_perfect_forecast_is_zero():
    history = [10.0 + 0.5 * i for i in range(24)]  # trending, so lag-12 differences are nonzero
    actual = [10.0, 11.0]
    forecast = [10.0, 11.0]
    assert mase(actual, forecast, history) == 0.0


def test_mase_none_when_history_too_short():
    history = [10.0] * 6  # <= season_length (12)
    assert mase([10.0], [12.0], history) is None


def test_mase_none_when_scale_is_zero():
    history = [5.0] * 24  # perfectly flat — seasonal-naive error is always 0
    assert mase([5.0], [6.0], history) is None


def test_mase_worse_than_naive_is_above_one():
    # Seasonal-naive in-sample error is tiny (slowly drifting history), but the
    # forecast is way off — MASE should clear 1.0.
    history = [10.0 + 0.01 * i for i in range(24)]
    assert mase([10.0], [50.0], history) > 1.0


def test_wape_zero_for_exact_match():
    assert wape([10.0, 20.0], [10.0, 20.0]) == 0.0


def test_wape_full_miss_is_one():
    assert wape([10.0, 10.0], [0.0, 0.0]) == 1.0


def test_pick_winner_lowest_mase_wins():
    scores = {"AutoETS": {"mase": 0.8, "wape": 0.3}, "SeasonalNaive": {"mase": 1.2, "wape": 0.4}}
    winner, low_confidence = pick_winner(scores)
    assert winner == "AutoETS"
    assert low_confidence is False


def test_pick_winner_flags_low_confidence_above_one():
    scores = {"SeasonalNaive": {"mase": 1.5, "wape": 0.5}}
    winner, low_confidence = pick_winner(scores)
    assert winner == "SeasonalNaive"
    assert low_confidence is True


def test_pick_winner_falls_back_to_wape_when_no_mase():
    scores = {"ADIDA": {"mase": None, "wape": 0.2}, "TSB": {"mase": None, "wape": 0.5}}
    winner, low_confidence = pick_winner(scores)
    assert winner == "ADIDA"
    assert low_confidence is True  # can't apply the MASE>1 rule, so default conservative


def test_pick_winner_empty_scores():
    winner, low_confidence = pick_winner({})
    assert winner is None
    assert low_confidence is True
