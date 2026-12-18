import datetime as dt

from wayam_sanchay.forecasters.seasonal_global import (
    ALL_FEATURE_NAMES,
    SeasonalPairInput,
    build_training_frame,
    load_models,
    pair_scale,
    predict_quantiles,
    save_models,
    train_global_models,
)

AS_OF = dt.date(2026, 12, 7)


def _months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_pair_scale_is_the_mean_of_the_first_12_months():
    series = [10.0] * 12 + [999.0] * 24
    assert pair_scale(series) == 10.0


def test_pair_scale_floors_at_one():
    assert pair_scale([0.0] * 12) == 1.0


def test_build_training_frame_splits_by_calendar_month_not_randomly():
    months = _months(AS_OF)
    pairs = [SeasonalPairInput(pl_number="PL1", depot="WD-A", months=months, series=[10.0] * 36)]
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    assert len(frame) == 36
    assert (frame[frame["month_index"] < 24]["split"] == "train").all()
    assert (frame[(frame["month_index"] >= 24) & (frame["month_index"] < 30)]["split"] == "val").all()
    assert (frame[frame["month_index"] >= 30]["split"] == "backtest").all()


def test_build_training_frame_target_is_issues_over_pair_scale():
    months = _months(AS_OF)
    series = [10.0] * 12 + [20.0] * 24
    pairs = [SeasonalPairInput(pl_number="PL1", depot="WD-A", months=months, series=series)]
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    assert frame.iloc[0]["target"] == 1.0
    assert frame.iloc[12]["target"] == 2.0


def test_build_training_frame_has_every_board4_feature_column():
    months = _months(AS_OF)
    pairs = [SeasonalPairInput(pl_number="PL1", depot="WD-A", months=months, series=[10.0] * 36)]
    frame = build_training_frame(pairs, fleet={}, overhaul={}, items={})
    for name in ALL_FEATURE_NAMES:
        assert name in frame.columns


def _many_seasonal_pairs(n: int = 8) -> list[SeasonalPairInput]:
    months = _months(AS_OF)
    pairs = []
    for p in range(n):
        series = [100.0 + 80.0 * (m.month in (7, 8, 9)) + p * 5 + (i % 4) for i, m in enumerate(months)]
        pairs.append(SeasonalPairInput(pl_number=f"PL{p}", depot="WD-A", months=months, series=series))
    return pairs


def test_train_global_models_fits_three_quantiles():
    frame = build_training_frame(_many_seasonal_pairs(), fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    assert set(models) == {"q10", "q50", "q90"}


def test_predict_quantiles_are_sorted_low_to_high():
    frame = build_training_frame(_many_seasonal_pairs(), fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    backtest_rows = frame[frame["split"] == "backtest"]
    preds = predict_quantiles(models, backtest_rows)
    for lo, mid, hi in zip(preds["q10"], preds["q50"], preds["q90"], strict=True):
        assert lo <= mid <= hi


def test_load_models_returns_none_when_nothing_was_trained_yet(tmp_path):
    assert load_models(tmp_path) is None


def test_save_then_load_models_predicts_the_same_values(tmp_path):
    frame = build_training_frame(_many_seasonal_pairs(), fleet={}, overhaul={}, items={})
    models = train_global_models(frame)
    save_models(models, frame, out_dir=tmp_path)

    loaded = load_models(tmp_path)
    assert set(loaded) == {"q10", "q50", "q90"}

    backtest_rows = frame[frame["split"] == "backtest"]
    before = predict_quantiles(models, backtest_rows)
    after = predict_quantiles(loaded, backtest_rows)
    assert before["q50"] == after["q50"]
