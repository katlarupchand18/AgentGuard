from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.agents.task import AgentTask, TaskStatus
from app.db.database import Base
from app.repositories.task_repository import TaskRepository


def test_create_agent_task():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=engine)

    try:
        with Session(engine) as db:
            task = AgentTask(
                agent_name="math_agent",
                task="Calculate 5 + 3",
            )

            record = TaskRepository().create(db, task)

            assert record.task_id == task.task_id
            assert record.agent_name == "math_agent"
            assert record.status == "pending"
    finally:
        engine.dispose()


def test_get_agent_task():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=engine)

    try:
        with Session(engine) as db:
            task = AgentTask(
                agent_name="math_agent",
                task="Calculate 5 + 3",
            )

            repository = TaskRepository()
            repository.create(db, task)

            record = repository.get(db, task.task_id)

            assert record is not None
            assert record.task == "Calculate 5 + 3"
    finally:
        engine.dispose()


def test_update_agent_task():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=engine)

    try:
        with Session(engine) as db:
            task = AgentTask(
                agent_name="math_agent",
                task="Calculate 5 + 3",
            )

            repository = TaskRepository()
            repository.create(db, task)

            task.complete("8")
            record = repository.update(db, task)

            assert record is not None
            assert record.status == TaskStatus.COMPLETED.value
            assert record.result == "8"
            assert record.finished_at is not None
    finally:
        engine.dispose()


def test_get_unknown_agent_task():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=engine)

    try:
        with Session(engine) as db:
            assert TaskRepository().get(db, "unknown") is None
    finally:
        engine.dispose()
