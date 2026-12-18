import csv
import datetime as dt
import time
from pathlib import Path

from wayam_sanchay.cleaning import build_monthly_totals, dedupe_issues, monthly_series_for_range

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"


def _read_issues() -> list[dict]:
    with (DATA_DIR / "imms_issues.csv").open() as f:
        return list(csv.DictReader(f))


def test_dedupe_removes_exact_duplicate_rows():
    rows = [
        {"pl_number": "X", "depot_code": "WD-A", "date": "2026-01-05", "qty": "10", "unit": "nos", "late_posting": "False", "posted_on": "2026-01-05"},
        {"pl_number": "X", "depot_code": "WD-A", "date": "2026-01-05", "qty": "10", "unit": "nos", "late_posting": "False", "posted_on": "2026-01-05"},
        {"pl_number": "X", "depot_code": "WD-A", "date": "2026-01-06", "qty": "5", "unit": "nos", "late_posting": "False", "posted_on": "2026-01-06"},
    ]
    deduped, n_dropped = dedupe_issues(rows)
    assert n_dropped == 1
    assert len(deduped) == 2


def test_build_monthly_totals_nets_negative_corrections():
    rows = [
        {"pl_number": "X", "depot_code": "WD-A", "date": "2026-01-05", "qty": "50"},
        {"pl_number": "X", "depot_code": "WD-A", "date": "2026-01-20", "qty": "-10"},
    ]
    totals = build_monthly_totals(rows)
    assert totals[("X", "WD-A")]["2026-01"] == 40


def test_monthly_series_for_range_fills_zero_for_no_demand_months():
    months = [dt.date(2026, 1, 1), dt.date(2026, 2, 1), dt.date(2026, 3, 1)]
    series = monthly_series_for_range({"2026-01": 50.0, "2026-03": 20.0}, months)
    assert series == [50.0, 0.0, 20.0]


def test_real_dataset_cleaning_runs_fast_and_reconciles():
    rows = _read_issues()
    start = time.time()
    deduped, n_dropped = dedupe_issues(rows)
    totals = build_monthly_totals(deduped)
    elapsed = time.time() - start

    assert elapsed < 20, f"cleaning 1.2M rows took {elapsed:.1f}s"
    assert n_dropped > 0  # the generator's mess.py plants real duplicates
    assert len(totals) > 2000  # most pairs have at least one month of issues
