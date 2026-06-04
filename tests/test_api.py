from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_stats_endpoint():
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    assert "document_count" in response.json()


def test_query_validation_too_short():
    response = client.post("/api/v1/query", json={"question": "hi"})
    assert response.status_code == 422


def test_ingest_validation():
    response = client.post("/api/v1/ingest", json={"query": "ab"})
    assert response.status_code == 422