import pytest
from fastapi.testclient import TestClient

from backend.app import App


@pytest.fixture
def client() -> TestClient:
    app_instance = App()
    from fastapi import FastAPI

    app = FastAPI()
    app.add_api_route("/health", app_instance.health, methods=["GET"])
    return TestClient(app)


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
