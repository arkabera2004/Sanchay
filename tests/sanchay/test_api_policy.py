from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")


@pytest.fixture(scope="module")
def seeded_run():
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 60}},
        headers={"X-Role": "admin"},
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_get_policy_returns_current_policy_and_history(seeded_run):
    res = client.get("/sanchay/policy", params={"data_dir": DATA_DIR})
    assert res.status_code == 200
    body = res.json()
    assert body["policy"]["service_level_by_criticality"]["safety"]["value"] == 0.99
    assert isinstance(body["change_history"], list)


def test_save_draft_then_preview_then_send(seeded_run):
    draft = client.put(
        "/sanchay/policy/draft",
        json={"service_level_by_criticality": {"vital": 0.99}, "actor": "officer1"},
    )
    assert draft.status_code == 200
    draft_body = draft.json()
    assert draft_body["service_level_by_criticality"]["vital"] == 0.99
    assert draft_body["status"] == "draft"

    preview = client.post("/sanchay/policy/draft/preview", params={"data_dir": DATA_DIR})
    assert preview.status_code == 200
    pbody = preview.json()
    assert pbody["safety_stock_total_after"] >= 0
    assert pbody["items_changed"] >= 0

    send = client.post("/sanchay/policy/draft/send", json={"actor": "officer1"})
    assert send.status_code == 200
    assert send.json()["status"] == "sent"


def test_draft_rejects_an_unsupported_service_level(seeded_run):
    res = client.put(
        "/sanchay/policy/draft",
        json={"service_level_by_criticality": {"vital": 0.88}, "actor": "officer1"},
    )
    assert res.status_code == 422
