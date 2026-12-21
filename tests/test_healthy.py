from fastapi.testclient import TestClient
from app.main import api

client = TestClient(api)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "OK"}
