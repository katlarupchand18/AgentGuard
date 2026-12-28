from app.agents.runner import AgentRunner
from app.agents.step import StepStatus
from app.agents.task import AgentTask, TaskStatus
from app.tools.engine import ToolExecutionEngine
from app.tools.registry import ToolRegistry
from app.tools.tool import Tool


def create_runner():
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="add",
            description="Add two numbers",
            function=lambda a, b: str(a + b),
        )
    )

    registry.register(
        Tool(
            name="multiply",
            description="Multiply two numbers",
            function=lambda a, b: str(a * b),
        )
    )

    return AgentRunner(ToolExecutionEngine(registry))


def test_runner_completes_task():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Add two numbers",
    )

    result = runner.run(
        task,
        [{"tool_name": "add", "arguments": {"a": 5, "b": 3}}],
    )

    assert result.status == TaskStatus.COMPLETED
    assert result.result == "8"


def test_runner_executes_multiple_tools():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Perform two calculations",
    )

    result = runner.run(
        task,
        [
            {"tool_name": "add", "arguments": {"a": 5, "b": 3}},
            {"tool_name": "multiply", "arguments": {"a": 4, "b": 2}},
        ],
    )

    assert result.status == TaskStatus.COMPLETED
    assert result.result == "8\\n8"


def test_runner_fails_when_tool_fails():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Use an unknown tool",
    )

    result = runner.run(
        task,
        [{"tool_name": "unknown", "arguments": {}}],
    )

    assert result.status == TaskStatus.FAILED
    assert "Tool not found" in result.error


def test_runner_stops_after_tool_failure():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Run tools in sequence",
    )

    result = runner.run(
        task,
        [
            {"tool_name": "unknown", "arguments": {}},
            {"tool_name": "add", "arguments": {"a": 5, "b": 3}},
        ],
    )

    assert result.status == TaskStatus.FAILED
    assert result.result is None


def test_runner_completes_task_with_empty_plan():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="No tools required",
    )

    result = runner.run(task, [])

    assert result.status == TaskStatus.COMPLETED
    assert result.result == ""


def test_runner_records_each_step():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Perform two calculations",
    )

    runner.run(
        task,
        [
            {"tool_name": "add", "arguments": {"a": 5, "b": 3}},
            {"tool_name": "multiply", "arguments": {"a": 4, "b": 2}},
        ],
    )

    assert len(task.steps) == 2
    assert task.steps[0].output == "8"
    assert task.steps[1].output == "8"


def test_runner_assigns_sequential_step_numbers():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Perform two calculations",
    )

    runner.run(
        task,
        [
            {"tool_name": "add", "arguments": {"a": 5, "b": 3}},
            {"tool_name": "multiply", "arguments": {"a": 4, "b": 2}},
        ],
    )

    assert [step.step_number for step in task.steps] == [1, 2]


def test_runner_records_failed_step():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Use an unknown tool",
    )

    runner.run(
        task,
        [{"tool_name": "unknown", "arguments": {}}],
    )

    assert len(task.steps) == 1
    assert task.steps[0].status == StepStatus.FAILED
    assert "Tool not found" in task.steps[0].error


def test_runner_records_task_id_and_duration():
    runner = create_runner()
    task = AgentTask(
        agent_name="math_agent",
        task="Add two numbers",
    )

    runner.run(
        task,
        [{"tool_name": "add", "arguments": {"a": 5, "b": 3}}],
    )

    step = task.steps[0]

    assert step.task_id == task.task_id
    assert step.duration_ms is not None
    assert step.finished_at is not None


def test_runner_persists_completed_steps():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from app.db.database import Base
    from app.repositories.step_repository import StepRepository

    database_engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=database_engine)

    try:
        with Session(database_engine) as db:
            registry = ToolRegistry()
            registry.register(
                Tool(
                    name="add",
                    description="Add two numbers",
                    function=lambda a, b: str(a + b),
                )
            )

            runner = AgentRunner(
                ToolExecutionEngine(registry),
                StepRepository(),
            )

            task = AgentTask(
                agent_name="math_agent",
                task="Add two numbers",
            )

            result = runner.run(
                task,
                [{"tool_name": "add", "arguments": {"a": 5, "b": 3}}],
                db=db,
            )

            records = StepRepository().list_by_task(
                db,
                task.task_id,
            )

            assert result.status == TaskStatus.COMPLETED
            assert len(records) == 1
            assert records[0].status == "completed"
            assert records[0].output == "8"
            assert records[0].duration_ms is not None
    finally:
        database_engine.dispose()


def test_runner_persists_failed_steps():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from app.db.database import Base
    from app.repositories.step_repository import StepRepository

    database_engine = create_engine("sqlite://")
    Base.metadata.create_all(bind=database_engine)

    try:
        with Session(database_engine) as db:
            registry = ToolRegistry()
            runner = AgentRunner(
                ToolExecutionEngine(registry),
                StepRepository(),
            )

            task = AgentTask(
                agent_name="math_agent",
                task="Use an unknown tool",
            )

            result = runner.run(
                task,
                [{"tool_name": "unknown", "arguments": {}}],
                db=db,
            )

            records = StepRepository().list_by_task(
                db,
                task.task_id,
            )

            assert result.status == TaskStatus.FAILED
            assert len(records) == 1
            assert records[0].status == "failed"
            assert "Tool not found" in records[0].error
    finally:
        database_engine.dispose()


def test_runner_requires_database_when_persistence_enabled():
    import pytest

    from app.repositories.step_repository import StepRepository

    runner = AgentRunner(
        ToolExecutionEngine(ToolRegistry()),
        StepRepository(),
    )

    task = AgentTask(
        agent_name="math_agent",
        task="Test database requirement",
    )

    with pytest.raises(ValueError, match="database session"):
        runner.run(task, [])
