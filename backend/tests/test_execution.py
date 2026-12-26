from uuid import UUID

from app.core.execution import AgentExecution, ExecutionStatus


def test_execution_creation():
    execution = AgentExecution(agent_name="research_agent")

    assert execution.agent_name == "research_agent"
    assert execution.status == ExecutionStatus.RUNNING
    assert execution.finished_at is None
    assert execution.duration_ms is None

    UUID(execution.execution_id)


def test_each_execution_has_unique_id():
    first = AgentExecution(agent_name="research_agent")
    second = AgentExecution(agent_name="research_agent")

    assert first.execution_id != second.execution_id


def test_execution_completion():
    execution = AgentExecution(agent_name="research_agent")

    execution.complete()

    assert execution.status == ExecutionStatus.COMPLETED
    assert execution.finished_at is not None
    assert execution.duration_ms is not None
    assert execution.duration_ms >= 0


def test_execution_failure():
    execution = AgentExecution(agent_name="research_agent")

    execution.fail("Tool execution failed")

    assert execution.status == ExecutionStatus.FAILED
    assert execution.error == "Tool execution failed"
    assert execution.finished_at is not None
    assert execution.duration_ms is not None
