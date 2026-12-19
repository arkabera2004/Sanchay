import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.forecasters.lumpy import choose_method, croston_sbc, forecast_lumpy, tsb
from wayam_sanchay.models import forecast

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def test_croston_sbc_hand_worked_value():
    """Demands of 10, 20, 30 at intervals 3, 3, 4 (counting from the
    start), alpha=0.1: size SES -> 10, 11, 12.9; interval SES -> 3, 3,
    3.1; Croston = 12.9/3.1 = 4.1613; SBC = x(1 - 0.1/2) = 3.9532."""
    series = [0, 0, 10, 0, 0, 20, 0, 0, 0, 30]
    assert abs(croston_sbc(series, alpha=0.1) - 3.9532258064516124) < 1e-9


def test_tsb_hand_worked_value():
    """[10, 0, 20] with alpha=beta=0.1: prob 1 -> 0.9 (no demand) -> 0.91
    (demand); size 10 -> 10 (unchanged, no demand) -> 11 (0.1*20+0.9*10).
    Forecast = 0.91 * 11 = 10.01."""
    series = [10, 0, 20]
    value = tsb(series, alpha=0.1, beta=0.1)
    assert abs(value - 10.01) < 1e-9


def test_tsb_is_zero_for_an_all_zero_series():
    assert tsb([0, 0, 0, 0]) == 0.0


def test_forecast_lumpy_quantiles_are_ordered_and_non_negative():
    series = [0, 0, 0, 500, 0, 0, 0, 0, 300, 0, 0, 0] * 3
    months = _history_months(AS_OF)
    result = forecast_lumpy(series, months, horizon=6)
    assert result.model in ("TSB", "Croston-SBC")
    for lo, mid, hi in zip(result.q10, result.q50, result.q90, strict=True):
        assert 0 <= lo <= mid <= hi


def test_forecast_dispatches_to_lumpy_by_pattern_label():
    series = [0, 0, 0, 500, 0, 0, 0, 0, 300, 0, 0, 0] * 3
    months = _history_months(AS_OF)
    result = forecast(series, months, "Lumpy", horizon=3)
    assert result.model in ("TSB", "Croston-SBC")
    assert len(result.q50) == 3


def test_choose_method_returns_both_scores_and_a_winner():
    series = [0, 0, 0, 500, 0, 0, 0, 0, 300, 0, 0, 0] * 3
    scores = choose_method(series)
    assert scores["winner"] in ("croston_sbc", "tsb")
    assert scores["croston_wape"] >= 0
    assert scores["tsb_wape"] >= 0


def test_choose_method_picks_the_lower_wape_on_a_regular_pattern():
    """A perfectly regular 12-month cycle with the same two demand
    months every year gives Croston-SBC's size/interval estimate a real
    edge over TSB's smoothed probability - this pins down which model
    Board 4's "better backtest wins" rule should pick here."""
    series = [0, 0, 0, 500, 0, 0, 0, 0, 300, 0, 0, 0] * 3
    scores = choose_method(series)
    assert scores["winner"] == "croston_sbc"
    assert scores["croston_wape"] < scores["tsb_wape"]


def test_forecast_lumpy_against_a_real_generated_lumpy_pair():
    months = _history_months(AS_OF)
    with (DATA_DIR / "item_depot.csv").open() as f:
        lumpy_key = next(
            (r["pl_number"], r["depot_code"]) for r in csv.DictReader(f) if r["pattern"] == "Lumpy"
        )
    with (DATA_DIR / "imms_issues.csv").open() as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)
    series = monthly_series_for_range(totals.get(lumpy_key, {}), months)

    result = forecast_lumpy(series, months, horizon=12)
    assert len(result.q50) == 12
    assert all(v >= 0 for v in result.q10 + result.q50 + result.q90)
