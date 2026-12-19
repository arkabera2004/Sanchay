from pathlib import Path

import pytest
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import data_intake, demand_profiler, forecaster, recoupment_planner, stock_policy

from core import Workflow
from core.db import get_connection as get_core_connection

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
PAIRS_LIMIT = 60


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_recoupment_planner_drafts_a_proposal_per_exception_and_pauses(fresh_db):
    wf = Workflow([data_intake, demand_profiler, forecaster, stock_policy, recoupment_planner], kind="weekly_run")
    result = wf.run(params={"data_dir": str(DATA_DIR), "as_of": "2026-12-07", "pairs_limit": PAIRS_LIMIT})

    conn = get_connection()
    try:
        exception_count = conn.execute("SELECT COUNT(*) AS n FROM sanchay_stock_policy WHERE is_exception = 1").fetchone()["n"]
        proposals = conn.execute("SELECT * FROM sanchay_proposal").fetchall()

        if exception_count == 0:
            assert result["status"] == "done"
            assert len(proposals) == 0
            return

        assert result["status"] == "paused"
        assert result["step"] == "recoupment_planner"
        assert len(proposals) == exception_count

        for proposal in proposals:
            options = conn.execute("SELECT * FROM sanchay_proposal_option WHERE proposal_id = ?", (proposal["id"],)).fetchall()
            reasons = conn.execute("SELECT * FROM sanchay_proposal_reason WHERE proposal_id = ?", (proposal["id"],)).fetchall()
            assert len(options) in (2, 3)
            assert sum(o["recommended"] for o in options) == 1
            assert len(reasons) == 4
            assert proposal["demand_qty"] >= 0
            assert proposal["status"] == "pending"

    finally:
        conn.close()

    if exception_count > 0:
        core_conn = get_core_connection()
        try:
            inbox_rows = core_conn.execute("SELECT * FROM inbox WHERE type = 'consent'").fetchall()
            assert len(inbox_rows) == 1
            assert inbox_rows[0]["required_role"] == "stores_officer"
        finally:
            core_conn.close()
