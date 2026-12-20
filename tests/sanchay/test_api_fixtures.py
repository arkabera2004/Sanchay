from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)

STATE_ENDPOINTS = {
    "s01": ("/sanchay/home", {}),
    "s02": ("/sanchay/home", {}),
    "s03": ("/sanchay/home", {}),
    "s04": ("/sanchay/items", {"workspace": "default"}),
    "s05": ("/sanchay/snapshot", {}),
    "s06": ("/sanchay/items/3060 7715/WD-H", {}),
    "s07": ("/sanchay/items/3060 7715/WD-H", {}),
    "s09": ("/sanchay/proposals/412", {}),
    "s10": ("/sanchay/proposals/412", {}),
    "s11": ("/sanchay/proposals/412", {}),
    "s12": ("/sanchay/proposals/412", {}),
    "s13": ("/sanchay/home", {}),
}


def test_every_mapped_state_returns_200_and_matching_fixture():
    for state, (path, params) in STATE_ENDPOINTS.items():
        res = client.get(path, params={**params, "state": state})
        assert res.status_code == 200, (state, res.text)


def test_s03_is_the_all_clear_state():
    res = client.get("/sanchay/home", params={"state": "s03"})
    assert res.json()["items_at_risk"] == 0
    assert res.json()["items_checked"] == 2840


def test_s09_s10_s11_s12_proposal_states_differ():
    pending = client.get("/sanchay/proposals/412", params={"state": "s09"}).json()
    approved = client.get("/sanchay/proposals/412", params={"state": "s10"}).json()
    rejected = client.get("/sanchay/proposals/412", params={"state": "s11"}).json()
    view_only = client.get("/sanchay/proposals/412", params={"state": "s12"}).json()

    assert pending["status"] == "pending" and pending["rights"]["can_decide"] is True
    assert approved["status"] == "approve"
    assert rejected["status"] == "reject" and rejected["decision_reason"]
    assert view_only["rights"]["can_decide"] is False


def test_unknown_state_is_404():
    res = client.get("/sanchay/home", params={"state": "s99"})
    assert res.status_code == 404


def test_state_mismatched_to_endpoint_is_404():
    """s08 only has an 'ask' fixture, not a 'home' one."""
    res = client.get("/sanchay/home", params={"state": "s08"})
    assert res.status_code == 404


def test_ask_fixture_state():
    res = client.post("/sanchay/ask?state=s08", json={"question": "why?", "pl_number": "x", "depot_code": "y"})
    assert res.status_code == 200
    assert res.json()["proposal_id"] == 412
