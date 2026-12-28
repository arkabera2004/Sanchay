from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app
from core.db import DB_PATH as CORE_DB_PATH

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")
ADMIN = {"X-Role": "admin"}


@pytest.fixture
def fresh_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    if CORE_DB_PATH.exists():
        CORE_DB_PATH.unlink()
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()
    if CORE_DB_PATH.exists():
        CORE_DB_PATH.unlink()


def test_post_runs_requires_a_workspace(fresh_db):
    res = client.post("/sanchay/runs", json={"params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 10}}, headers=ADMIN)
    assert res.status_code == 422


def test_post_runs_requires_admin(fresh_db):
    """Rights (Board 3 S6.17): admin = sources, runs, audit."""
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 10}},
    )
    assert res.status_code == 403

    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 10}},
        headers={"X-Role": "stores_officer"},
    )
    assert res.status_code == 403


def test_post_runs_weekly_runs_synchronously_and_returns_the_shape(fresh_db):
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 10}},
        headers=ADMIN,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] in ("done", "paused", "failed")
    assert isinstance(body["run_id"], str) and body["run_id"]


def test_post_runs_nightly_kind_runs_the_shorter_workflow(fresh_db):
    seed = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 10}},
        headers=ADMIN,
    )
    assert seed.json()["status"] in ("done", "paused", "failed")

    res = client.post(
        "/sanchay/runs?kind=nightly",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07"}},
        headers=ADMIN,
    )
    assert res.status_code == 200
    assert res.json()["status"] in ("done", "paused", "failed")


def test_retry_reuses_the_same_run_id_and_params_instead_of_500ing(fresh_db):
    """The retry lookup reads runs/node_runs, which live in core's own
    db (core/db.py) - looking them up through wayam_sanchay.store's
    get_connection (a different db file entirely) 500'd with "no such
    table: runs" every time, so Retry never worked. Confirmed by
    tracing the actual HTTP request/response, not assumed from
    reading the code."""
    missing_dir = "/tmp/sanchay-pytest-missing-data-dir"
    failed = client.post(
        "/sanchay/runs?kind=weekly",
        json={"workspace": "default", "params": {"data_dir": missing_dir, "as_of": "2026-12-07"}},
        headers=ADMIN,
    )
    assert failed.status_code == 200
    assert failed.json()["status"] == "failed"
    run_id = failed.json()["run_id"]

    retried = client.post(
        "/sanchay/runs?kind=weekly",
        json={"workspace": "default", "params": {}, "run_id": run_id},
        headers=ADMIN,
    )
    assert retried.status_code == 200
    body = retried.json()
    assert body["run_id"] == run_id
    assert body["status"] == "failed"
    assert body["step"] == "data_intake"
