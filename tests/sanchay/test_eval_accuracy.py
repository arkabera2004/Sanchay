import datetime as dt

from accelerators.sanchay.eval.accuracy import (
    aac_baseline_rows,
    bias,
    pair_accuracy,
    pooled_accuracy,
    range_coverage,
    score_pairs,
)

MONTH = dt.date(2026, 1, 1)


def _row(actual, forecast, q10=None, q90=None, aac_baseline=0.0):
    return {
        "month": MONTH, "actual": actual, "forecast": forecast,
        "q10": q10 if q10 is not None else forecast, "q90": q90 if q90 is not None else forecast,
        "aac_baseline": aac_baseline,
    }


def test_pair_accuracy_floors_at_zero_not_negative():
    """A forecast wildly off (WAPE > 1) floors to 0, not a negative number."""
    rows = [_row(10.0, 100.0)]
    assert pair_accuracy(rows) == 0.0


def test_pooled_accuracy_is_not_the_mean_of_pair_accuracies():
    """Pair A: perfect (acc 1.0). Pair B: WAPE 1 -> floored acc 0.0 but
    pooled WAPE over both pairs' rows differs from the mean of 0.5."""
    pair_a = [_row(100.0, 100.0)]
    pair_b = [_row(10.0, 20.0)]
    pooled = pooled_accuracy([pair_a, pair_b])
    # pooled WAPE = |0| + |10| over 110 = 0.0909 -> acc 0.909, not mean(1.0, 0.0)=0.5
    assert abs(pooled - (1 - 10 / 110)) < 1e-9
    assert pooled != 0.5


def test_bias_sign_matches_overforecasting():
    rows = [_row(100.0, 120.0)]
    assert abs(bias([rows]) - 0.2) < 1e-9


def test_range_coverage_counts_inside_rows_only():
    rows = [_row(100.0, 100.0, q10=90.0, q90=110.0), _row(100.0, 100.0, q10=200.0, q90=300.0)]
    assert range_coverage([rows]) == 0.5


def test_aac_baseline_rows_replaces_forecast_only():
    rows = [_row(100.0, 50.0, aac_baseline=80.0)]
    replaced = aac_baseline_rows(rows)
    assert replaced[0]["forecast"] == 80.0
    assert replaced[0]["actual"] == 100.0


def test_score_pairs_skips_aac_baseline_for_new():
    pairs = [{"pattern": "New", "rows": [_row(10.0, 10.0, aac_baseline=5.0)], "real_months": 5}]
    out = score_pairs(pairs)
    assert "aac_baseline_accuracy" not in out["by_pattern"]["New"]


def test_score_pairs_drops_new_pairs_below_min_real_months():
    pairs = [{"pattern": "New", "rows": [_row(10.0, 10.0)], "real_months": 1}]
    out = score_pairs(pairs)
    assert "New" not in out["by_pattern"]
    assert out["overall"]["n"] == 0
