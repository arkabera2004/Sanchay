"""sanchay_* table definitions (Board 3). Plain stdlib sqlite3, matching
core/db.py's own approach — Section 0.5 allows only lightgbm/shap as new
dependencies, so no ORM is added here either. A fresh connection per call
avoids sqlite3's cross-thread restrictions under FastAPI.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent.parent / "var" / "sanchay.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS sanchay_depots (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    division TEXT NOT NULL,
    kind TEXT NOT NULL,
    wagons_based INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS sanchay_vendors (
    name TEXT PRIMARY KEY,
    vendor_group TEXT NOT NULL,
    families TEXT NOT NULL,
    state TEXT NOT NULL,
    mean_lead_time_days REAL NOT NULL,
    lead_time_spread_days REAL NOT NULL,
    late_share REAL NOT NULL,
    unreliable INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS sanchay_items (
    pl_number TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    family TEXT NOT NULL,
    criticality TEXT NOT NULL,
    unit TEXT NOT NULL,
    pack_size INTEGER NOT NULL,
    unit_rate_rs REAL NOT NULL,
    wagon_use TEXT NOT NULL,
    vendor_group TEXT NOT NULL,
    introduced_on TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sanchay_item_depot (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    stocked_since TEXT NOT NULL,
    bin TEXT NOT NULL,
    pattern TEXT NOT NULL,
    aac_on_record REAL,
    aac_set_on TEXT,
    PRIMARY KEY (pl_number, depot_code)
);

CREATE TABLE IF NOT EXISTS sanchay_stock_today (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    on_hand REAL NOT NULL,
    PRIMARY KEY (pl_number, depot_code)
);

CREATE TABLE IF NOT EXISTS sanchay_orders (
    po_no TEXT PRIMARY KEY,
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    vendor_name TEXT NOT NULL,
    qty REAL NOT NULL,
    ordered_on TEXT NOT NULL,
    promised_on TEXT NOT NULL,
    due_on TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sanchay_demand_monthly (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    month TEXT NOT NULL,
    qty_raw REAL NOT NULL,
    qty_cleaned REAL NOT NULL,
    was_stockout_repaired INTEGER NOT NULL DEFAULT 0,
    was_outlier_capped INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (pl_number, depot_code, month)
);

CREATE TABLE IF NOT EXISTS sanchay_profile (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    pattern_label TEXT NOT NULL,
    adi REAL,
    cv2 REAL,
    seasonal_strength REAL,
    months_of_history INTEGER NOT NULL,
    level_shift_detected INTEGER NOT NULL DEFAULT 0,
    level_shift_pct REAL,
    level_shift_note TEXT,
    PRIMARY KEY (pl_number, depot_code)
);

CREATE TABLE IF NOT EXISTS sanchay_forecast (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    month TEXT NOT NULL,
    model TEXT NOT NULL,
    q10 REAL NOT NULL,
    q50 REAL NOT NULL,
    q90 REAL NOT NULL,
    confidence_band TEXT NOT NULL,
    is_fallback INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (pl_number, depot_code, month)
);

CREATE TABLE IF NOT EXISTS sanchay_demand_stats (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    sd_daily REAL NOT NULL,
    pair_accuracy REAL NOT NULL DEFAULT 1.0,
    drivers_json TEXT NOT NULL DEFAULT '{}',
    PRIMARY KEY (pl_number, depot_code)
);

CREATE TABLE IF NOT EXISTS sanchay_policy_draft (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_level_json TEXT NOT NULL DEFAULT '{}',
    max_cover_json TEXT NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'draft',
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    sent_at TEXT
);

CREATE TABLE IF NOT EXISTS sanchay_backtest (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    month TEXT NOT NULL,
    actual REAL NOT NULL,
    forecast REAL NOT NULL,
    aac_baseline REAL NOT NULL,
    PRIMARY KEY (pl_number, depot_code, month)
);

CREATE TABLE IF NOT EXISTS sanchay_stock_policy (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    daily_rate REAL NOT NULL,
    days_of_cover REAL NOT NULL,
    lead_time_days REAL NOT NULL,
    sd_lead_time_days REAL NOT NULL,
    lead_time_source TEXT NOT NULL,
    late_share REAL NOT NULL DEFAULT 0,
    sd_daily REAL NOT NULL,
    safety_stock REAL NOT NULL,
    reorder_point REAL NOT NULL,
    aac_proposed REAL NOT NULL,
    on_hand REAL NOT NULL,
    dues_on_time REAL NOT NULL,
    is_exception INTEGER NOT NULL DEFAULT 0,
    exception_tags TEXT NOT NULL DEFAULT '',
    surplus_at_donor REAL NOT NULL DEFAULT 0,
    PRIMARY KEY (pl_number, depot_code)
);

CREATE TABLE IF NOT EXISTS sanchay_proposal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    transfer_qty REAL NOT NULL DEFAULT 0,
    transfer_from_depot TEXT,
    demand_qty REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL,
    decided_by TEXT,
    decided_at TEXT,
    decision_reason TEXT
);

CREATE TABLE IF NOT EXISTS sanchay_proposal_option (
    proposal_id INTEGER NOT NULL,
    label TEXT NOT NULL,
    days_without_stock_low REAL NOT NULL,
    days_without_stock_high REAL NOT NULL,
    cost_now REAL NOT NULL,
    wagons_held_up INTEGER NOT NULL,
    risk TEXT NOT NULL,
    recommended INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (proposal_id) REFERENCES sanchay_proposal (id)
);

CREATE TABLE IF NOT EXISTS sanchay_proposal_reason (
    proposal_id INTEGER NOT NULL,
    source TEXT NOT NULL,
    text TEXT NOT NULL,
    record_ref TEXT NOT NULL,
    FOREIGN KEY (proposal_id) REFERENCES sanchay_proposal (id)
);

CREATE TABLE IF NOT EXISTS sanchay_proposal_comment (
    proposal_id INTEGER NOT NULL,
    author TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (proposal_id) REFERENCES sanchay_proposal (id)
);

-- Analytics intake (docs/sanchay/analytics/DATA-AUDIT.md): raw history
-- read by data_intake but never persisted anywhere before this.
CREATE TABLE IF NOT EXISTS sanchay_an_month_end_stock (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    month TEXT NOT NULL,
    on_hand REAL NOT NULL,
    days_at_zero INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (pl_number, depot_code, month)
);

CREATE TABLE IF NOT EXISTS sanchay_an_receipts (
    po_no TEXT NOT NULL,
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    received_on TEXT NOT NULL,
    qty REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_an_receipts_po ON sanchay_an_receipts (po_no);

CREATE TABLE IF NOT EXISTS sanchay_an_fleet_holdings (
    depot_code TEXT NOT NULL,
    month TEXT NOT NULL,
    wagons_based INTEGER NOT NULL,
    PRIMARY KEY (depot_code, month)
);

CREATE TABLE IF NOT EXISTS sanchay_an_overhaul_schedule (
    depot_code TEXT NOT NULL,
    month TEXT NOT NULL,
    wagons_due INTEGER NOT NULL,
    PRIMARY KEY (depot_code, month)
);
CREATE INDEX IF NOT EXISTS idx_an_month_end_stock_month ON sanchay_an_month_end_stock (month);

-- Analytics rollup (docs/sanchay/analytics/DESIGN.md): one table per page,
-- written by analytics.run_analytics_rollup() after every weekly run and
-- by POST /sanchay/analytics/refresh. Endpoints read only these tables.
CREATE TABLE IF NOT EXISTS sanchay_an_inventory (
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    stock_value REAL NOT NULL,
    surplus_value REAL NOT NULL DEFAULT 0,
    non_moving_value REAL NOT NULL DEFAULT 0,
    months_since_last_issue INTEGER,
    issue_months_12mo INTEGER NOT NULL DEFAULT 0,
    band TEXT NOT NULL,
    needy_depot TEXT,
    PRIMARY KEY (pl_number, depot_code)
);

CREATE TABLE IF NOT EXISTS sanchay_an_abc_ved (
    pl_number TEXT PRIMARY KEY,
    abc_class TEXT NOT NULL,
    ved_class TEXT NOT NULL,
    annual_value REAL NOT NULL,
    value_share REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS sanchay_an_consumption (
    family TEXT NOT NULL,
    depot_code TEXT,
    month TEXT NOT NULL,
    qty REAL NOT NULL,
    value REAL NOT NULL,
    PRIMARY KEY (family, depot_code, month)
);

CREATE TABLE IF NOT EXISTS sanchay_an_vendors (
    vendor_name TEXT PRIMARY KEY,
    vendor_group TEXT NOT NULL,
    orders_count INTEGER NOT NULL,
    value REAL NOT NULL,
    on_time_pct REAL NOT NULL,
    avg_delay_days REAL NOT NULL,
    avg_real_lead_time_days REAL NOT NULL,
    band TEXT NOT NULL,
    trend_pct REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sanchay_an_orders (
    po_no TEXT PRIMARY KEY,
    pl_number TEXT NOT NULL,
    depot_code TEXT NOT NULL,
    vendor_name TEXT NOT NULL,
    due_on TEXT NOT NULL,
    days_late INTEGER NOT NULL DEFAULT 0,
    bucket TEXT NOT NULL,
    value REAL NOT NULL,
    gap_days REAL
);

CREATE TABLE IF NOT EXISTS sanchay_an_impact (
    proposal_id INTEGER PRIMARY KEY,
    depot_code TEXT NOT NULL,
    pattern TEXT,
    status TEXT NOT NULL,
    decide_seconds REAL,
    value REAL NOT NULL DEFAULT 0,
    decided_week TEXT
);
"""


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # See core/db.py's get_connection() for why: every request opens
    # its own connection, and the default rollback-journal mode blocks
    # every reader while this executescript holds its lock - WAL lets
    # readers and a writer proceed together, busy_timeout retries
    # instead of raising on the brief contention WAL doesn't eliminate.
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=15000")
    conn.executescript(SCHEMA)
    return conn


def reset_schema() -> None:
    """Drops and recreates every sanchay_* table — used by data_intake on a
    fresh load, and by tests."""
    conn = get_connection()
    try:
        tables = [r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'sanchay_%'")]
        for t in tables:
            conn.execute(f"DROP TABLE IF EXISTS {t}")
        conn.commit()
    finally:
        conn.close()
    get_connection().close()  # recreate the schema immediately after dropping
