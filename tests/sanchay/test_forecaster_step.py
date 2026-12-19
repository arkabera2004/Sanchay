from pathlib import Path

import pytest
from wayam_sanchay.store import DB_PATH, get_connection
from wayam_sanchay.workflow import data_intake, demand_profiler, forecaster

from core import Workflow

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "sanchay"

# A full 2,840-pair forecast run takes several minutes (Seasonal alone
# fits LightGBM x3 + SARIMA + SHAP per pair) - too slow for the routine
# test suite, so this test limits itself to a small slice via
# `pairs_limit`, which a real run never passes.
PAIRS_LIMIT = 30


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_forecaster_step_persists_forecasts_for_every_pair(fresh_db):
    wf = Workflow([data_intake, demand_profiler, forecaster], kind="weekly_run")
    result = wf.run(params={"data_dir": str(DATA_DIR), "as_of": "2026-12-07", "pairs_limit": PAIRS_LIMIT})

    assert result["status"] == "done"

    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM sanchay_forecast").fetchall()
        pairs = {(r["pl_number"], r["depot_code"]) for r in rows}
        assert len(pairs) == PAIRS_LIMIT
        for pair in pairs:
            months = conn.execute(
                "SELECT COUNT(*) AS n FROM sanchay_forecast WHERE pl_number = ? AND depot_code = ?", pair,
            ).fetchone()["n"]
            assert months == 12

        for row in rows:
            assert row["q10"] <= row["q50"] <= row["q90"]
            assert row["q10"] >= 0
            assert row["confidence_band"] in ("High", "Medium", "Low")

        sd_daily_pairs = {(r["pl_number"], r["depot_code"]) for r in conn.execute("SELECT * FROM sanchay_demand_stats")}
        assert sd_daily_pairs == pairs
    finally:
        conn.close()
