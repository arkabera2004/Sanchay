from pathlib import Path

import pytest
from wayam_sanchay.decisions import decide_proposal
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import data_intake, demand_profiler, forecaster, recoupment_planner, stock_policy

from core import Workflow
from core.db import DB_PATH as CORE_DB_PATH
from core.db import get_connection as get_core_connection

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
PAIRS_LIMIT = 60


@pytest.fixture
def fresh_db():
    for path in (DB_PATH, CORE_DB_PATH):
        if path.exists():
            path.unlink()
    yield
    for path in (DB_PATH, CORE_DB_PATH):
        if path.exists():
            path.unlink()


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


def _seed_exception_row(conn) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO sanchay_items (pl_number, description, family, criticality, unit, pack_size, unit_rate_rs, wagon_use, vendor_group, introduced_on) "
        "VALUES ('PL1', 'Test item', 'Test family', 'safety', 'nos', 10, 50.0, 'BCN', 'VG1', '2020-01-01')",
    )
    conn.execute(
        "INSERT OR REPLACE INTO sanchay_stock_policy (pl_number, depot_code, daily_rate, days_of_cover, lead_time_days, "
        "sd_lead_time_days, lead_time_source, sd_daily, safety_stock, reorder_point, aac_proposed, on_hand, dues_on_time, "
        "is_exception, exception_tags, surplus_at_donor) VALUES ('PL1', 'WD-A', 5.0, 10.0, 20.0, 5.0, 'fallback', 1.0, 50.0, 150.0, "
        "1000.0, 50.0, 0.0, 1, 'under 30 days,safety', 0.0)",
    )
    conn.commit()


@pytest.fixture
def seeded_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    if CORE_DB_PATH.exists():
        CORE_DB_PATH.unlink()
    conn = get_connection()
    try:
        _seed_exception_row(conn)
    finally:
        conn.close()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()
    if CORE_DB_PATH.exists():
        CORE_DB_PATH.unlink()


class _FakeCtx:
    def __init__(self):
        self.run_id = "test-run"
        self.step_name = "recoupment_planner"

    def log(self, message, **counts):
        pass

    def needs_you(self, type, required_role, payload=None):
        from core.workflow import NeedsYou

        raise NeedsYou(type, required_role, payload or {})


def test_recoupment_planner_does_not_redraft_an_already_decided_proposal(seeded_db):
    from core.workflow import NeedsYou

    ctx = _FakeCtx()
    with pytest.raises(NeedsYou):
        recoupment_planner(ctx, data_dir="data/sanchay", as_of="2026-12-07")

    conn = get_connection()
    try:
        proposal = conn.execute("SELECT * FROM sanchay_proposal WHERE pl_number = 'PL1' AND depot_code = 'WD-A'").fetchone()
        assert proposal is not None
        proposal_id = proposal["id"]
    finally:
        conn.close()

    decide_proposal(proposal_id, "approve", reason="test", actor="officer1")

    # Resuming after a decision must not redraft the same exception.
    recoupment_planner(ctx, data_dir="data/sanchay", as_of="2026-12-07")  # should complete without raising

    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM sanchay_proposal WHERE pl_number = 'PL1' AND depot_code = 'WD-A'").fetchall()
    finally:
        conn.close()
    assert len(rows) == 1
    assert rows[0]["status"] == "approve"
