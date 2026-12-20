from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)

#: Board 3 S6.19 asks to confirm these 8 core routes work and are
#: listed in OpenAPI. Only the first 4 exist - the rest have no HTTP
#: route in core/api.py yet (see CONTRACT-GAPS.md's "core/api.py has
#: no /runs/{id}/resume, /inbox, /inbox/{id}/decide, or /cost").
EXISTING_CORE_ROUTES = {"/runs": "get", "/runs/{run_id}": "get", "/audit": "get", "/audit/verify": "get"}
MISSING_CORE_ROUTES = ["/runs/{run_id}/resume", "/inbox", "/inbox/{id}/decide", "/cost"]


def test_existing_core_routes_are_listed_in_openapi():
    spec = client.get("/openapi.json").json()
    for path, method in EXISTING_CORE_ROUTES.items():
        assert path in spec["paths"], path
        assert method in spec["paths"][path], (path, spec["paths"][path])


def test_missing_core_routes_are_confirmed_missing_not_assumed():
    spec = client.get("/openapi.json").json()
    for path in MISSING_CORE_ROUTES:
        assert path not in spec["paths"], f"{path} now exists - update CONTRACT-GAPS.md and this test"


def test_get_runs_and_audit_work():
    assert client.get("/runs").status_code == 200
    assert client.get("/audit").status_code == 200
    assert client.get("/audit/verify").status_code == 200
