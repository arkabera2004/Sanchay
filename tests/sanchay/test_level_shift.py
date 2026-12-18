import csv
import datetime as dt
from pathlib import Path

from wayam_sanchay.profiling import detect_level_shift, weekly_net_demand

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
AS_OF = dt.date(2026, 12, 7)
HERO_KEY = ("3010 2217", "WD-A")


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


def test_hero_pair_level_shift_series_builds_from_real_ledger_data():
    """S3.G1 moved the weekly window back to anchor on `as_of` (not the
    ledger's own last row); S3.G3 deseasonalizes this series before
    running the real detection and restores a specific shift assertion -
    this just checks the 26-week series itself is well-formed in the
    meantime."""
    rows = _ledger_rows_for(*HERO_KEY)
    series = weekly_net_demand(rows, AS_OF)
    assert len(series) == 26
    assert sum(series) > 0
