from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.db.models import ExecutionModel


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    with Session(engine) as session:
        yield session

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_execution_table_is_created(db_session):
    assert "executions" in Base.metadata.tables


def test_save_and_retrieve_execution(db_session):
    execution = ExecutionModel(
        execution_id="test-execution-001",
        agent_name="research_agent",
        status="running",
        started_at=datetime.now(UTC),
    )

    db_session.add(execution)
    db_session.commit()

    saved = db_session.get(
        ExecutionModel,
        "test-execution-001",
    )

    assert saved is not None
    assert saved.agent_name == "research_agent"
    assert saved.status == "running"
    assert saved.execution_id == "test-execution-001"


def test_execution_error_and_duration_persist(db_session):
    execution = ExecutionModel(
        execution_id="test-execution-002",
        agent_name="coding_agent",
        status="failed",
        started_at=datetime.now(UTC),
        finished_at=datetime.now(UTC),
        duration_ms=125.5,
        error="Tool execution failed",
    )

    db_session.add(execution)
    db_session.commit()

    saved = db_session.get(
        ExecutionModel,
        "test-execution-002",
    )

    assert saved is not None
    assert saved.status == "failed"
    assert saved.duration_ms == 125.5
    assert saved.error == "Tool execution failed"
