from pathlib import Path

import pytest
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import data_intake, demand_profiler, forecaster, nightly_cover_check, stock_policy, weekly_run

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
PAIRS_LIMIT = 20


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_weekly_run_has_the_full_6_step_chain():
    names = [getattr(fn, "_step_name", fn.__name__) for fn in weekly_run.steps]
    assert names == ["data_intake", "demand_profiler", "forecaster", "stock_policy", "cover_monitor", "recoupment_planner"]


def test_nightly_cover_check_skips_the_forecaster_profiler_and_stock_policy():
    names = [getattr(fn, "_step_name", fn.__name__) for fn in nightly_cover_check.steps]
    assert names == ["data_intake", "cover_monitor", "recoupment_planner"]


def test_nightly_cover_check_reuses_the_weekly_runs_own_forecast(fresh_db):
    from core import Workflow

    Workflow([data_intake, demand_profiler, forecaster, stock_policy], kind="weekly_run").run(
        params={"data_dir": str(DATA_DIR), "as_of": "2026-12-07", "pairs_limit": PAIRS_LIMIT},
    )

    conn = get_connection()
    try:
        forecast_rows_before = conn.execute("SELECT COUNT(*) AS n FROM sanchay_forecast").fetchone()["n"]
    finally:
        conn.close()
    assert forecast_rows_before > 0

    nightly_cover_check.run(params={"data_dir": str(DATA_DIR), "as_of": "2026-12-08", "pairs_limit": PAIRS_LIMIT})

    conn = get_connection()
    try:
        forecast_rows_after = conn.execute("SELECT COUNT(*) AS n FROM sanchay_forecast").fetchone()["n"]
    finally:
        conn.close()
    assert forecast_rows_after == forecast_rows_before  # untouched - no re-forecast happened
