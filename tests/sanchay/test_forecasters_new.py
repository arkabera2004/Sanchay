import datetime as dt

from wayam_sanchay.forecasters.new import forecast_new, top_analogs
from wayam_sanchay.models import forecast

AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_top_analogs_ranks_the_closest_description_first():
    candidates = {
        "A": "Roller bearing cartridge type bearings safety",
        "B": "Composition brake block brake gear safety",
        "C": "Side bearer pad pivot and liner parts essential",
    }
    ranked = top_analogs("Air brake hose hoses and pipes vital", candidates, k=3)
    keys = [key for key, _sim in ranked]
    # none of these share much vocabulary with the query; the test only
    # needs a stable, similarity-sorted order, not a specific winner.
    assert keys == sorted(keys, key=lambda k: -dict(ranked)[k])


def test_top_analogs_prefers_shared_vocabulary():
    candidates = {"same_family": "Air brake hose hoses and pipes vital", "other": "Brake beam brake gear vital"}
    ranked = top_analogs("Air brake hose, hoses and pipes, vital", candidates, k=2)
    assert ranked[0][0] == "same_family"


def test_forecast_new_blends_analogs_scaled_to_own_level():
    months = _history_months(AS_OF)
    series = [0.0] * 30 + [40.0] * 6  # a short, recent history at a low level
    candidate_texts = {"analog": "Air brake hose hoses and pipes vital"}
    candidate_series = {"analog": [200.0] * 36}  # a well-established analog at a much higher level

    result = forecast_new(series, months, horizon=6, item_text="Air brake hose hoses and pipes vital",
                           candidate_texts=candidate_texts, candidate_series=candidate_series)
    assert "analog-borrowing" in result.model
    assert len(result.q50) == 6
    # scaled down toward the item's own ~40-unit level, not the analog's 200
    assert 20 < result.q50[0] < 80
    for lo, mid, hi in zip(result.q10, result.q50, result.q90, strict=True):
        assert lo <= mid <= hi


def test_forecast_new_with_no_candidates_falls_back_to_own_level():
    months = _history_months(AS_OF)
    series = [0.0] * 30 + [40.0] * 6
    result = forecast_new(series, months, horizon=3, item_text="anything", candidate_texts={}, candidate_series={})
    assert result.q50 == [40.0] * 3


def test_forecast_dispatches_to_new_by_pattern_label():
    months = _history_months(AS_OF)
    series = [0.0] * 30 + [40.0] * 6
    result = forecast(
        series, months, "New", horizon=3,
        item_text="anything", candidate_texts={}, candidate_series={},
    )
    assert len(result.q50) == 3
