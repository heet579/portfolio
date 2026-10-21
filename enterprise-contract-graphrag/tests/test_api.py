from fastapi.testclient import TestClient

from src.api.main import app


def test_demo_health_and_query() -> None:
    client = TestClient(app)
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["mode"] == "demo"
    query = client.post("/query", json={"question": "Which contracts mention governing law?"})
    assert query.status_code == 200
    assert query.json()["evidence"]
