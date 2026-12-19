from pathlib import Path

import pytest
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import data_intake, demand_profiler, forecaster, stock_policy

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


def test_stock_policy_step_computes_every_pair_and_flags_exceptions(fresh_db):
    wf = Workflow([data_intake, demand_profiler, forecaster, stock_policy], kind="weekly_run")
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
    finally:
        conn.close()
