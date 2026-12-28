from collections.abc import Generator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

Base.metadata.create_all(bind=engine)


def override_get_db() -> Generator[Session, None, None]:
    with Session(engine) as db:
        yield db


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_create_agent_task():
    response = client.post(
        "/agent/tasks",
        json={
            "agent_name": "math_agent",
            "task": "Add two numbers",
            "tool_calls": [
                {
                    "tool_name": "add",
                    "arguments": {"a": 5, "b": 3},
                }
            ],
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["agent_name"] == "math_agent"
    assert data["status"] == "completed"
    assert data["result"] == "8"


def test_get_agent_task():
    create_response = client.post(
        "/agent/tasks",
        json={
            "agent_name": "math_agent",
            "task": "Multiply two numbers",
            "tool_calls": [
                {
                    "tool_name": "multiply",
                    "arguments": {"a": 4, "b": 5},
                }
            ],
        },
    )

    task_id = create_response.json()["task_id"]

    response = client.get(f"/agent/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["task_id"] == task_id
    assert response.json()["result"] == "20"


def test_get_agent_task_steps():
    create_response = client.post(
        "/agent/tasks",
        json={
            "agent_name": "math_agent",
            "task": "Perform two calculations",
            "tool_calls": [
                {
                    "tool_name": "add",
                    "arguments": {"a": 5, "b": 3},
                },
                {
                    "tool_name": "multiply",
                    "arguments": {"a": 4, "b": 2},
                },
            ],
        },
    )

    task_id = create_response.json()["task_id"]

    response = client.get(f"/agent/tasks/{task_id}/steps")

    assert response.status_code == 200

    steps = response.json()

    assert len(steps) == 2
    assert steps[0]["step_number"] == 1
    assert steps[1]["step_number"] == 2
    assert steps[0]["output"] == "8"
    assert steps[1]["output"] == "8"


def test_get_unknown_agent_task():
    response = client.get("/agent/tasks/unknown-task")

    assert response.status_code == 404


def test_unknown_tool_creates_failed_task():
    response = client.post(
        "/agent/tasks",
        json={
            "agent_name": "math_agent",
            "task": "Use an unknown tool",
            "tool_calls": [
                {
                    "tool_name": "unknown",
                    "arguments": {},
                }
            ],
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "failed"
    assert response.json()["error"] is not None


def test_empty_tool_plan_completes_task():
    response = client.post(
        "/agent/tasks",
        json={
            "agent_name": "math_agent",
            "task": "No tools required",
            "tool_calls": [],
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "completed"
    assert response.json()["result"] == ""
