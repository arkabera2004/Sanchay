from pathlib import Path

import pytest
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import data_intake, demand_profiler

from core import Workflow

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"
HERO_KEY = ("3010 2217", "WD-A")


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_weekly_run_intake_and_profiler_steps(fresh_db):
    wf = Workflow([data_intake, demand_profiler], kind="weekly_run")
    result = wf.run(params={"data_dir": str(DATA_DIR), "as_of": "2026-12-07"})

    assert result["status"] == "done"

    conn = get_connection()
    try:
        item_depot_count = conn.execute("SELECT COUNT(*) AS n FROM sanchay_item_depot").fetchone()["n"]
        assert item_depot_count == 2840

        monthly_count = conn.execute("SELECT COUNT(*) AS n FROM sanchay_demand_monthly").fetchone()["n"]
        assert monthly_count == 2840 * 36

        profile_count = conn.execute("SELECT COUNT(*) AS n FROM sanchay_profile").fetchone()["n"]
        assert profile_count == 2840

        hero = conn.execute(
            "SELECT * FROM sanchay_profile WHERE pl_number = ? AND depot_code = ?", HERO_KEY,
        ).fetchone()
        # The hero's planted series (genlib/planted.py) is a flat baseline plus
        # a late level shift, not an actual calendar-seasonal shape, so its
        # pattern label isn't asserted here - see DECISIONS.md. The level
        # shift is the planted signal this integration test is really for.
        assert hero["level_shift_detected"] == 1
        assert hero["level_shift_pct"] > 0.10
    finally:
        conn.close()
