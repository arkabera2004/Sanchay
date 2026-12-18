from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health_lists_sanchay():
    res = client.get("/health")
    assert res.status_code == 200
    assert "sanchay" in res.json()["modules"]
