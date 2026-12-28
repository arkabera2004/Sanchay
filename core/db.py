"""SQLite-backed storage for the core shim (runs, node runs, audit log, inbox).

Plain stdlib sqlite3, not SQLAlchemy — Section 0.5 allows only lightgbm and
shap as new dependencies. A fresh connection per call avoids sqlite3's
cross-thread connection restrictions under FastAPI.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "var" / "core.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    params_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS node_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    step TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    counts_json TEXT NOT NULL DEFAULT '{}',
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    payload_json TEXT NOT NULL DEFAULT '{}',
    prev_hash TEXT NOT NULL,
    hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS step_outputs (
    run_id TEXT NOT NULL,
    step TEXT NOT NULL,
    output_json TEXT NOT NULL DEFAULT '{}',
    PRIMARY KEY (run_id, step)
);

CREATE TABLE IF NOT EXISTS inbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    type TEXT NOT NULL,
    required_role TEXT NOT NULL,
    payload_json TEXT NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'waiting',
    created_at TEXT NOT NULL
);
"""


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # FastAPI runs sync route handlers across a threadpool, and every
    # request opens its own connection (module docstring) - the default
    # rollback-journal mode blocks every reader while a write (even this
    # IF NOT EXISTS executescript) holds the lock, which surfaced as
    # intermittent 500s ("database is locked") under concurrent requests
    # (D3's button audit). WAL lets readers and a writer proceed
    # together; busy_timeout retries instead of raising immediately on
    # the brief contention WAL doesn't fully eliminate.
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=15000")
    conn.executescript(SCHEMA)
    return conn
