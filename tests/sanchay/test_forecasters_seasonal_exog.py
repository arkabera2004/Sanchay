import datetime as dt
from pathlib import Path

from wayam_sanchay.forecasters.seasonal_exog import exog_row, load_fleet_holdings, load_overhaul_schedule

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"


def test_load_fleet_holdings_reads_the_real_file():
    fleet = load_fleet_holdings(DATA_DIR)
    assert fleet[("WD-A", dt.date(2023, 12, 1))] == 795.0


def test_load_overhaul_schedule_reads_the_real_file():
    overhaul = load_overhaul_schedule(DATA_DIR)
    assert overhaul[("WD-A", dt.date(2023, 12, 1))] == 16.0


def test_exog_row_hand_worked():
    fleet = {("WD-A", dt.date(2026, 1, 1)): 800.0}
    overhaul = {
        ("WD-A", dt.date(2026, 1, 1)): 10.0,
        ("WD-A", dt.date(2026, 2, 1)): 12.0,
        ("WD-A", dt.date(2026, 3, 1)): 5.0,
    }
    row = exog_row("WD-A", dt.date(2026, 1, 1), fleet, overhaul)
    assert row == [800.0, 10.0, 12.0, 5.0]


def test_exog_row_defaults_to_zero_outside_the_schedule():
    row = exog_row("WD-A", dt.date(2099, 1, 1), {}, {})
    assert row == [0.0, 0.0, 0.0, 0.0]
