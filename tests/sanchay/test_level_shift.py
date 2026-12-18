import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range
from wayam_sanchay.profiling import detect_level_shift, monthly_seasonal_index, week_start_dates, weekly_net_demand

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)
HERO_KEY = ("3010 2217", "WD-A")


def _history_months(as_of: dt.date, n: int = 36) -> list[dt.date]:
    start = dt.date(as_of.year, as_of.month, 1)
    total = start.year * 12 + (start.month - 1)
    return [dt.date((total - k) // 12, (total - k) % 12 + 1, 1) for k in range(n, 0, -1)]


def _ledger_rows_for(pl: str, depot: str) -> list[dict]:
    with (DATA_DIR / "udm_ledger.csv").open() as f:
        return [r for r in csv.DictReader(f) if r["pl_number"] == pl and r["depot_code"] == depot]


def test_detect_level_shift_flags_an_obvious_step_up():
    series = [100.0] * 13 + [150.0] * 13
    detected, pct, _ = detect_level_shift(series)
    assert detected
    assert pct > 0.3


def test_detect_level_shift_ignores_a_flat_noisy_series():
    series = [100.0, 95.0, 105.0, 98.0, 102.0, 97.0] * 5
    detected, _, _ = detect_level_shift(series)
    assert not detected


def test_detect_level_shift_needs_minimum_history():
    detected, _, note = detect_level_shift([100.0, 110.0])
    assert not detected
    assert "not enough history" in note


def test_hero_pair_level_shift_is_detected_deseasonalized():
    months = _history_months(AS_OF)
    with (DATA_DIR / "imms_issues.csv").open() as f:
        deduped, _ = dedupe_issues(list(csv.DictReader(f)))
    totals = build_monthly_totals(deduped)
    hero_monthly = monthly_series_for_range(totals.get(HERO_KEY, {}), months)

    weekly = weekly_net_demand(_ledger_rows_for(*HERO_KEY), AS_OF)
    dates = week_start_dates(AS_OF)
    seasonal_index = monthly_seasonal_index(hero_monthly, months)

    detected, pct, note = detect_level_shift(weekly, dates, seasonal_index)
    assert detected
    assert 0.18 <= pct <= 0.26
    weeks_ago = int(note.split()[3])
    assert weeks_ago <= 8
