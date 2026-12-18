import datetime as dt

from wayam_sanchay.forecasters.new import forecast_new, top_analogs, weighted_similarity
from wayam_sanchay.models import forecast

AS_OF = dt.date(2026, 12, 7)

ITEM_META = {"depot": "WD-A", "wagon_use": "BCN", "family": "Hoses and pipes", "vendor_group": "VG1"}


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_weighted_similarity_is_zero_for_a_different_depot():
    other_depot = {**ITEM_META, "depot": "WD-B"}
    assert weighted_similarity(ITEM_META, other_depot, tfidf_similarity=1.0) == 0.0


def test_weighted_similarity_hand_worked_full_match():
    """Same depot, wagon use, family, vendor group, tfidf=1.0:
    0.4+0.3+0.15+0.15 = 1.0."""
    assert weighted_similarity(ITEM_META, ITEM_META, tfidf_similarity=1.0) == 1.0


def test_weighted_similarity_hand_worked_partial_match():
    """Same depot and wagon use only, tfidf=0.0: just the 0.4 weight."""
    partial = {**ITEM_META, "family": "other", "vendor_group": "other"}
    assert abs(weighted_similarity(ITEM_META, partial, tfidf_similarity=0.0) - 0.4) < 1e-9


def test_top_analogs_excludes_other_depot_candidates():
    candidate_texts = {"same_depot": "Air brake hose hoses and pipes vital", "other_depot": "Air brake hose hoses and pipes vital"}
    candidate_meta = {
        "same_depot": {**ITEM_META},
        "other_depot": {**ITEM_META, "depot": "WD-B"},
    }
    ranked = top_analogs("Air brake hose hoses and pipes vital", ITEM_META, candidate_texts, candidate_meta, k=5)
    keys = [key for key, _sim in ranked]
    assert "other_depot" not in keys
    assert "same_depot" in keys


def test_top_analogs_prefers_shared_vocabulary_among_same_depot_candidates():
    candidate_texts = {
        "same_family": "Air brake hose hoses and pipes vital",
        "other": "Brake beam brake gear vital",
    }
    candidate_meta = {"same_family": {**ITEM_META}, "other": {**ITEM_META, "family": "Brake gear"}}
    ranked = top_analogs("Air brake hose, hoses and pipes, vital", ITEM_META, candidate_texts, candidate_meta, k=2)
    assert ranked[0][0] == "same_family"


def test_forecast_new_blends_analogs_scaled_to_own_first_real_value():
    months = _history_months(AS_OF)
    series = [0.0] * 30 + [40.0] * 6  # a short, recent history at a low level
    candidate_texts = {"analog": "Air brake hose hoses and pipes vital"}
    candidate_meta = {"analog": {**ITEM_META}}
    candidate_series = {"analog": [200.0] * 36}  # a well-established analog at a much higher level

    result = forecast_new(
        series, months, horizon=6, item_text="Air brake hose hoses and pipes vital", item_meta=ITEM_META,
        candidate_texts=candidate_texts, candidate_meta=candidate_meta, candidate_series=candidate_series,
    )
    assert "analog-borrowing" in result.model
    assert len(result.q50) == 6
    # scaled down toward the item's own ~40-unit level, not the analog's 200
    assert 20 < result.q50[0] < 80
    for lo, mid, hi in zip(result.q10, result.q50, result.q90, strict=True):
        assert lo <= mid <= hi


def test_forecast_new_with_no_candidates_falls_back_to_own_level():
    months = _history_months(AS_OF)
    series = [0.0] * 30 + [40.0] * 6
    result = forecast_new(
        series, months, horizon=3, item_text="anything", item_meta=ITEM_META,
        candidate_texts={}, candidate_meta={}, candidate_series={},
    )
    assert result.q50 == [40.0] * 3


def test_forecast_dispatches_to_new_by_pattern_label():
    months = _history_months(AS_OF)
    series = [0.0] * 30 + [40.0] * 6
    result = forecast(
        series, months, "New", horizon=3,
        item_text="anything", item_meta=ITEM_META, candidate_texts={}, candidate_meta={}, candidate_series={},
    )
    assert len(result.q50) == 3
