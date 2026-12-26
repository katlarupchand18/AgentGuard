
import pytest
from fastapi.testclient import TestClient

from app.api.routes.executions import registry
from app.main import app


@pytest.fixture
def client():
    registry._executions.clear()

    with TestClient(app) as test_client:
        yield test_client

    registry._executions.clear()


def test_create_execution_api(client):
    response = client.post(
        "/executions",
        json={"agent_name": "research_agent"},
    )

    assert response.status_code == 201
    assert response.json()["agent_name"] == "research_agent"
    assert response.json()["status"] == "running"


def test_list_executions_api(client):
    client.post(
        "/executions",
        json={"agent_name": "research_agent"},
    )

    response = client.get("/executions")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_execution_api(client):
    created = client.post(
        "/executions",
        json={"agent_name": "coding_agent"},
    )

    execution_id = created.json()["execution_id"]

    response = client.get(f"/executions/{execution_id}")

    assert response.status_code == 200
    assert response.json()["execution_id"] == execution_id


def test_get_unknown_execution_api(client):
    response = client.get("/executions/unknown-id")

    assert response.status_code == 404


def test_execution_stats_api(client):
    client.post(
        "/executions",
        json={"agent_name": "research_agent"},
    )

    response = client.get("/executions/stats")

    assert response.status_code == 200
    assert response.json() == {
        "total": 1,
        "running": 1,
        "completed": 0,
        "failed": 0,
    }


def test_create_execution_rejects_empty_name(client):
    response = client.post(
        "/executions",
        json={"agent_name": ""},
    )

    assert response.status_code == 422
