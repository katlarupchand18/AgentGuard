from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.agents.step import AgentStep
from app.db.database import Base
from app.repositories.step_repository import StepRepository


def create_test_session():
    engine = create_engine("sqlite://")

    Base.metadata.create_all(bind=engine)

    return engine, Session(engine)


def test_create_agent_step():
    engine, db = create_test_session()

    try:
        step = AgentStep(
            task_id="task-123",
            step_number=1,
            tool_name="search",
            input_arguments={"query": "AI agents"},
        )

        repository = StepRepository()
        record = repository.create(db, step)

        assert record.step_id == step.step_id
        assert record.task_id == "task-123"
        assert record.tool_name == "search"
        assert record.status == "running"
    finally:
        db.close()
        engine.dispose()


def test_get_agent_step():
    engine, db = create_test_session()

    try:
        step = AgentStep(
            task_id="task-123",
            step_number=1,
            tool_name="search",
            input_arguments={"query": "AI"},
        )

        repository = StepRepository()
        repository.create(db, step)

        record = repository.get(db, step.step_id)

        assert record is not None
        assert record.input_arguments == {"query": "AI"}
    finally:
        db.close()
        engine.dispose()


def test_list_steps_by_task():
    engine, db = create_test_session()

    try:
        repository = StepRepository()

        first = AgentStep(
            task_id="task-123",
            step_number=1,
            tool_name="search",
            input_arguments={"query": "AI"},
        )

        second = AgentStep(
            task_id="task-123",
            step_number=2,
            tool_name="analyze",
            input_arguments={"text": "results"},
        )

        repository.create(db, second)
        repository.create(db, first)

        records = repository.list_by_task(db, "task-123")

        assert len(records) == 2
        assert records[0].step_number == 1
        assert records[1].step_number == 2
    finally:
        db.close()
        engine.dispose()


def test_get_unknown_step():
    engine, db = create_test_session()

    try:
        repository = StepRepository()

        assert repository.get(db, "unknown-step") is None
    finally:
        db.close()
        engine.dispose()
