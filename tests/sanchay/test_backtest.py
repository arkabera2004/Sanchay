import datetime as dt

from wayam_sanchay.backtest import accuracy, accuracy_from_wape, aggregate_quarterly, rolling_origin_forecasts, wape

AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_wape_hand_worked_value():
    """|90-100| + |120-100| = 30 over 200 actual = 0.15."""
    assert abs(wape([100.0, 100.0], [90.0, 120.0]) - 0.15) < 1e-9


def test_wape_is_zero_for_a_perfect_forecast():
    assert wape([50.0, 80.0], [50.0, 80.0]) == 0.0


def test_accuracy_is_one_minus_wape():
    assert abs(accuracy([100.0, 100.0], [90.0, 120.0]) - 0.85) < 1e-9


def test_accuracy_is_floored_at_zero_not_negative():
    """X1: a WAPE over 100% (a bad Lumpy-pattern forecast badly
    over/under-shooting) must read as 0% accuracy on screen, never a
    negative percentage - Board 4's rule."""
    assert accuracy([10.0, 10.0], [1000.0, 1000.0]) == 0.0
    assert accuracy_from_wape(1.5) == 0.0
    assert accuracy_from_wape(3.1) == 0.0


def test_accuracy_never_exceeds_one():
    assert accuracy([100.0, 100.0], [100.0, 100.0]) == 1.0
    assert accuracy_from_wape(0.0) == 1.0


def test_rolling_origin_forecasts_never_sees_the_future():
    months = _history_months(AS_OF)
    series = [100.0] * 36
    rows = rolling_origin_forecasts(series, months, "Steady", n_origins=12)
    assert len(rows) == 12
    for row in rows:
        assert row["month"] in months[24:]
        assert row["forecast"] >= 0


def test_aggregate_quarterly_groups_in_threes():
    rows = [
        {"month": dt.date(2026, m, 1), "actual": 10.0, "forecast": 8.0, "q10": 6.0, "q90": 11.0, "aac_baseline": 9.0}
        for m in range(1, 13)
    ]
    quarters = aggregate_quarterly(rows)
    assert len(quarters) == 4
    assert quarters[0]["actual"] == 30.0
    assert quarters[0]["forecast"] == 24.0
