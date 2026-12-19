from pathlib import Path

import pytest
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import cover_monitor, data_intake, demand_profiler, forecaster, stock_policy

from core import Workflow

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
PAIRS_LIMIT = 30


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_stock_policy_then_cover_monitor_compute_every_pair_and_flag_exceptions(fresh_db):
    wf = Workflow([data_intake, demand_profiler, forecaster, stock_policy, cover_monitor], kind="weekly_run")
    result = wf.run(params={"data_dir": str(DATA_DIR), "as_of": "2026-12-07", "pairs_limit": PAIRS_LIMIT})

    assert result["status"] == "done"

    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM sanchay_stock_policy").fetchall()
        assert len(rows) == PAIRS_LIMIT
        for row in rows:
            assert row["daily_rate"] >= 0
            assert row["safety_stock"] >= 0
            assert row["reorder_point"] >= 0
            assert row["lead_time_source"] in ("purti", "purti_vendor_group", "fallback")
            assert row["is_exception"] in (0, 1)
            assert row["days_of_cover"] >= 0
    finally:
        conn.close()


def test_stock_policy_alone_leaves_cover_and_exceptions_at_their_defaults(fresh_db):
    """stock_policy on its own (before cover_monitor runs) only knows
    the numbers Purti/the forecast/policy.json give it - cover and
    exceptions are cover_monitor's own job."""
    wf = Workflow([data_intake, demand_profiler, forecaster, stock_policy], kind="weekly_run")
    result = wf.run(params={"data_dir": str(DATA_DIR), "as_of": "2026-12-07", "pairs_limit": PAIRS_LIMIT})
    assert result["status"] == "done"

    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM sanchay_stock_policy").fetchall()
        assert len(rows) == PAIRS_LIMIT
        assert all(row["is_exception"] == 0 for row in rows)
        assert all(row["days_of_cover"] == 0 for row in rows)
        assert all(row["safety_stock"] >= 0 for row in rows)
    finally:
        conn.close()
