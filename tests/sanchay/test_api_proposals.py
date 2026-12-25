from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wayam_sanchay.store import DB_PATH, get_connection

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")


@pytest.fixture(scope="module")
def seeded_run():
    if DB_PATH.exists():
        DB_PATH.unlink()
    res = client.post(
        "/sanchay/runs",
        json={"workspace": "default", "params": {"data_dir": DATA_DIR, "as_of": "2026-12-07", "pairs_limit": 80}},
        headers={"X-Role": "admin"},
    )
    assert res.json()["status"] in ("done", "paused")
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def _a_pending_proposal() -> dict | None:
    conn = get_connection()
    try:
        row = conn.execute("SELECT id, depot_code FROM sanchay_proposal WHERE status = 'pending' LIMIT 1").fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def test_proposals_list_and_filter_by_status(seeded_run):
    res = client.get("/sanchay/proposals", params={"workspace": "default"})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] >= 0
    for row in body["rows"]:
        assert row["status"] in ("pending", "approve", "change", "reject")

    pending = client.get("/sanchay/proposals", params={"workspace": "default", "status": "pending"}).json()
    assert all(r["status"] == "pending" for r in pending["rows"])


def test_proposals_depot_filter_only_returns_that_depot(seeded_run):
    all_rows = client.get("/sanchay/proposals", params={"workspace": "default", "page_size": 500}).json()["rows"]
    depots_present = {r["depot_code"] for r in all_rows}
    if len(depots_present) < 2:
        pytest.skip("sample only has one depot represented")
    target = next(iter(depots_present))
    expected_count = sum(1 for r in all_rows if r["depot_code"] == target)

    filtered = client.get("/sanchay/proposals", params={"workspace": "default", "depot": target, "page_size": 500}).json()
    assert filtered["total"] == expected_count
    assert all(r["depot_code"] == target for r in filtered["rows"])

    # a controlling_officer (no rights restriction on viewing) still
    # gets the same depot-filtered result - depot= is a plain filter,
    # not a rights check (_proposal_rights only gates deciding)
    as_controlling = client.get(
        "/sanchay/proposals", params={"workspace": "default", "depot": target, "page_size": 500},
        headers={"X-Role": "controlling_officer"},
    ).json()
    assert as_controlling["total"] == expected_count


def test_proposal_detail_has_options_reasons_and_rights(seeded_run):
    proposal = _a_pending_proposal()
    if proposal is None:
        pytest.skip("no pending proposal in this small sample")
    res = client.get(f"/sanchay/proposals/{proposal['id']}")
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == proposal["id"]
    assert len(body["options"]) >= 2
    assert len(body["reasons"]) == 4
    assert "can_decide" in body["rights"]


def test_proposal_detail_404_for_unknown_id(seeded_run):
    res = client.get("/sanchay/proposals/99999999")
    assert res.status_code == 404


def test_decide_requires_the_stores_officer_for_that_depot(seeded_run):
    """Rights (Board 3 S6.17 · state S12): a view-only caller and the
    stores officer for a *different* depot can both see the proposal
    but neither may decide on it."""
    proposal = _a_pending_proposal()
    if proposal is None:
        pytest.skip("no pending proposal in this small sample")
    pid = proposal["id"]

    no_role = client.get(f"/sanchay/proposals/{pid}")
    assert no_role.json()["rights"]["can_decide"] is False

    other_depot = client.get(f"/sanchay/proposals/{pid}", headers={"X-Role": "stores_officer", "X-Depot": "not-" + proposal["depot_code"]})
    assert other_depot.json()["rights"]["can_decide"] is False

    denied = client.post(
        f"/sanchay/proposals/{pid}/decide",
        json={"decision": "approve", "actor": "officer1", "checked": True},
        headers={"X-Role": "stores_officer", "X-Depot": "not-" + proposal["depot_code"]},
    )
    assert denied.status_code == 403

    # a view-only caller may still comment
    commented = client.post(f"/sanchay/proposals/{pid}/comments", json={"author": "viewer1", "text": "noted"})
    assert commented.status_code == 200


def test_decide_approve_then_undo(seeded_run):
    proposal = _a_pending_proposal()
    if proposal is None:
        pytest.skip("no pending proposal in this small sample")
    pid = proposal["id"]
    headers = {"X-Role": "stores_officer", "X-Depot": proposal["depot_code"]}

    res = client.post(f"/sanchay/proposals/{pid}/decide", json={"decision": "approve", "actor": "officer1", "checked": True}, headers=headers)
    assert res.status_code == 200
    assert client.get(f"/sanchay/proposals/{pid}").json()["status"] == "approve"

    undo = client.post(f"/sanchay/proposals/{pid}/undo", json={"actor": "officer1"})
    assert undo.status_code == 200
    assert client.get(f"/sanchay/proposals/{pid}").json()["status"] == "pending"


def test_decide_reject_requires_a_reason(seeded_run):
    proposal = _a_pending_proposal()
    if proposal is None:
        pytest.skip("no pending proposal in this small sample")
    headers = {"X-Role": "stores_officer", "X-Depot": proposal["depot_code"]}

    res = client.post(f"/sanchay/proposals/{proposal['id']}/decide", json={"decision": "reject", "actor": "officer1"}, headers=headers)
    assert res.status_code == 422


def test_decide_change_must_be_pack_multiples(seeded_run):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT p.id, p.depot_code, i.pack_size FROM sanchay_proposal p JOIN sanchay_items i ON i.pl_number = p.pl_number "
            "WHERE p.status = 'pending' AND i.pack_size > 1 LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        pytest.skip("no suitable pending proposal in this small sample")
    headers = {"X-Role": "stores_officer", "X-Depot": row["depot_code"]}

    res = client.post(
        f"/sanchay/proposals/{row['id']}/decide",
        json={"decision": "change", "actor": "officer1", "demand_qty": row["pack_size"] + 1, "checked": True},
        headers=headers,
    )
    assert res.status_code == 422


def test_comment_is_readable_in_detail(seeded_run):
    proposal = _a_pending_proposal()
    if proposal is None:
        pytest.skip("no pending proposal in this small sample")
    res = client.post(f"/sanchay/proposals/{proposal['id']}/comments", json={"author": "viewer1", "text": "looks right to me"})
    assert res.status_code == 200
    detail = client.get(f"/sanchay/proposals/{proposal['id']}").json()
    assert any(c["text"] == "looks right to me" for c in detail["comments"])
