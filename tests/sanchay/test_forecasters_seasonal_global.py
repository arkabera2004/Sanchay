import datetime as dt

from wayam_sanchay.forecasters.seasonal_global import (
    ALL_FEATURE_NAMES,
    SeasonalPairInput,
    build_training_frame,
    pair_scale,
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
