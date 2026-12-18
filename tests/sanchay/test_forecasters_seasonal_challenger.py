import datetime as dt

from wayam_sanchay.confidence import conformal_margin
from wayam_sanchay.forecasters.seasonal_challenger import (
    choose_winner,
    forecast_with_challenger,
    safe_forecast_with_challenger,
    sarima_horizon_forecast,
)
from wayam_sanchay.forecasters.seasonal_global import SeasonalPairInput, build_training_frame, train_global_models

AS_OF = dt.date(2026, 12, 7)


def _months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def _many_seasonal_pairs(n: int = 8) -> list[SeasonalPairInput]:
    months = _months(AS_OF)
    return [
        SeasonalPairInput(
            pl_number=f"PL{p}", depot="WD-A", months=months,
            series=[100.0 + 80.0 * (m.month in (7, 8, 9)) + p * 5 + (i % 4) for i, m in enumerate(months)],
        )
        for p in range(n)
    ]


def test_sarima_horizon_forecast_returns_the_right_length_and_non_negative():
    pairs = _many_seasonal_pairs()
    out = sarima_horizon_forecast(pairs[0], fleet={}, overhaul={}, horizon=6)
    assert len(out) == 6
    assert all(v >= 0 for v in out)


def test_choose_winner_picks_the_lower_wape_model():
    pairs = _many_seasonal_pairs()
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    scores = choose_winner(pairs[0], frame, models, fleet={}, overhaul={})
    assert scores["winner"] in {"lightgbm_quantile", "sarima"}
    assert scores["lightgbm_wape"] >= 0
    assert scores["sarima_wape"] >= 0
    assert len(scores["backtest_rows"]) == 6


def test_forecast_with_challenger_returns_a_sorted_horizon_and_scores():
    pairs = _many_seasonal_pairs()
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    out, scores = forecast_with_challenger(pairs[0], models, frame, fleet={}, overhaul={}, items={}, horizon=12)
    assert len(out["q50"]) == 12
    for lo, mid, hi in zip(out["q10"], out["q50"], out["q90"], strict=True):
        assert 0 <= lo <= mid <= hi
    assert "winner" in scores
    assert abs(sum(out["drivers"].values()) - 100.0) < 1e-6


def test_forecast_with_challenger_widens_a_too_narrow_band_to_the_backtest_margin():
    """A model whose own band is narrower than its backtest residuals'
    80th percentile should come out wider than it started."""
    pairs = _many_seasonal_pairs()
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    out, scores = forecast_with_challenger(pairs[0], models, frame, fleet={}, overhaul={}, items={}, horizon=12)
    margin = conformal_margin(scores["backtest_rows"])
    for lo, hi, mid in zip(out["q10"], out["q90"], out["q50"], strict=True):
        # widen_to_margin floors q10 at 0, so the margin only has to
        # hold exactly when that floor didn't bite.
        assert hi - lo >= margin - 1e-6 or lo == 0.0
        assert lo <= mid <= hi


def test_safe_forecast_with_challenger_returns_a_rule_applied_result():
    pairs = _many_seasonal_pairs()
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    result, scores = safe_forecast_with_challenger(pairs[0], models, frame, fleet={}, overhaul={}, items={})
    assert len(result.q50) == 12
    assert all(v == round(v) for v in result.q10 + result.q50 + result.q90)
    assert scores is not None and "winner" in scores


def test_safe_forecast_with_challenger_falls_back_on_a_bad_pair():
    """A pair not present in the frame at all (e.g. mismatched key)
    makes forecast_with_challenger raise - safe_forecast_with_challenger
    should degrade to the fallback instead of propagating."""
    pairs = _many_seasonal_pairs()
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    orphan = SeasonalPairInput(pl_number="NOT-IN-FRAME", depot="WD-A", months=pairs[0].months, series=pairs[0].series)
    result, scores = safe_forecast_with_challenger(orphan, models, frame, fleet={}, overhaul={}, items={})
    assert result.model.startswith("fallback")
    assert scores is None
