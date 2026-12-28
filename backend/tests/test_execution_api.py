import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_execution_api(client):
    response = client.post(
        "/executions",
        json={"agent_name": "test_agent"},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["agent_name"] == "test_agent"
    assert data["status"] == "running"
    assert data["execution_id"]


def test_list_executions_api(client):
    client.post("/executions", json={"agent_name": "agent_one"})
    client.post("/executions", json={"agent_name": "agent_two"})

    response = client.get("/executions")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_execution_api(client):
    created = client.post(
        "/executions",
        json={"agent_name": "test_agent"},
    )
    execution_id = created.json()["execution_id"]

    response = client.get(f"/executions/{execution_id}")

    assert response.status_code == 200
    assert response.json()["execution_id"] == execution_id


def test_get_unknown_execution_api(client):
    response = client.get("/executions/unknown-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Execution not found"


def test_execution_stats_api(client):
    client.post("/executions", json={"agent_name": "agent_one"})
    client.post("/executions", json={"agent_name": "agent_two"})

    response = client.get("/executions/stats")

    assert response.status_code == 200
    assert response.json() == {
        "total": 2,
        "running": 2,
        "completed": 0,
        "failed": 0,
    }


def test_create_execution_rejects_empty_name(client):
    response = client.post(
        "/executions",
        json={"agent_name": ""},
    )

    assert response.status_code == 422
