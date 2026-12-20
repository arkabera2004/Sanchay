from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)
DATA_DIR = str(Path(__file__).parent.parent.parent / "data" / "sanchay")
ADMIN = {"X-Role": "admin"}


def test_sources_lists_imms_udm_ireps_and_linked_tools():
    res = client.get("/sanchay/sources", params={"data_dir": DATA_DIR})
    assert res.status_code == 200
    body = res.json()
    keys = {s["key"] for s in body["sources"]}
    assert keys == {"imms", "udm", "ireps"}
    for s in body["sources"]:
        assert s["connected"] is True
        # rows_read comes only from extract_status.json (never a live
        # file scan - see get_sources()'s own docstring); the main
        # dataset has no such file, so it's None here, not a count.
        assert s["rows_read"] is None
    tool_names = {t["name"] for t in body["linked_tools"]}
    assert tool_names == {"Purti", "Sankalp", "Bodham"}


def test_test_connection_reports_ok_for_a_real_source():
    res = client.post("/sanchay/sources/imms/test", params={"data_dir": DATA_DIR}, headers=ADMIN)
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["rows"] > 0


def test_test_connection_404_for_an_unknown_source():
    res = client.post("/sanchay/sources/not-a-source/test", params={"data_dir": DATA_DIR}, headers=ADMIN)
    assert res.status_code == 404


def test_source_actions_require_admin():
    """Rights (Board 3 S6.17): admin = sources, runs, audit."""
    res = client.post("/sanchay/sources/imms/test", params={"data_dir": DATA_DIR})
    assert res.status_code == 403
    res = client.post("/sanchay/sources/extract", params={"data_dir": DATA_DIR}, json={"actor": "officer1"}, headers={"X-Role": "view_only"})
    assert res.status_code == 403


def test_extract_now_appears_in_history():
    res = client.post("/sanchay/sources/extract", params={"data_dir": DATA_DIR}, json={"actor": "officer1"}, headers=ADMIN)
    assert res.status_code == 200
    assert len(res.json()) == 3

    history = client.get("/sanchay/sources", params={"data_dir": DATA_DIR}).json()["extract_history"]
    assert any(h["source"] == "imms" and h["result"] == "Done" for h in history)
