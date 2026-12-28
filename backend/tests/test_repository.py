from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.execution import AgentExecution, ExecutionStatus
from app.db.database import Base
from app.repositories.execution_repository import ExecutionRepository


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


@pytest.fixture
def repository():
    return ExecutionRepository()


def test_create_execution(db_session, repository):
    execution = AgentExecution(agent_name="research_agent")

    saved = repository.create(db_session, execution)

    assert saved.execution_id == execution.execution_id
    assert saved.agent_name == "research_agent"
    assert saved.status == "running"


def test_get_execution(db_session, repository):
    execution = AgentExecution(agent_name="coding_agent")
    repository.create(db_session, execution)

    saved = repository.get(db_session, execution.execution_id)

    assert saved is not None
    assert saved.agent_name == "coding_agent"


def test_get_unknown_execution(db_session, repository):
    saved = repository.get(db_session, "unknown-id")

    assert saved is None


def test_list_executions(db_session, repository):
    repository.create(
        db_session,
        AgentExecution(agent_name="agent_one"),
    )
    repository.create(
        db_session,
        AgentExecution(agent_name="agent_two"),
    )

    executions = repository.list_all(db_session)

    assert len(executions) == 2


def test_count_by_status(db_session, repository):
    repository.create(
        db_session,
        AgentExecution(agent_name="agent_one"),
    )
    repository.create(
        db_session,
        AgentExecution(agent_name="agent_two"),
    )

    count = repository.count_by_status(
        db_session,
        ExecutionStatus.RUNNING,
    )

    assert count == 2
    assert repository.count_by_status(
        db_session,
        ExecutionStatus.COMPLETED,
    ) == 0


def test_update_execution_status(db_session, repository):
    execution = AgentExecution(agent_name="research_agent")
    repository.create(db_session, execution)

    finished_at = datetime.now(UTC)

    updated = repository.update_status(
        db_session,
        execution.execution_id,
        ExecutionStatus.COMPLETED,
        finished_at=finished_at,
        duration_ms=250.5,
    )

    assert updated is not None
    assert updated.status == "completed"
    assert updated.duration_ms == 250.5
    assert updated.finished_at is not None


def test_update_unknown_execution(db_session, repository):
    updated = repository.update_status(
        db_session,
        "unknown-id",
        ExecutionStatus.FAILED,
        error="Something failed",
    )

    assert updated is None
