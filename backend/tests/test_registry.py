
from app.core.execution import AgentExecution, ExecutionStatus
from app.core.registry import ExecutionRegistry


def test_register_execution():
    registry = ExecutionRegistry()
    execution = AgentExecution(agent_name="research_agent")

    registry.register(execution)

    assert registry.get(execution.execution_id) == execution


def test_get_unknown_execution():
    registry = ExecutionRegistry()

    assert registry.get("unknown-id") is None


def test_list_all_executions():
    registry = ExecutionRegistry()

    first = AgentExecution(agent_name="research_agent")
    second = AgentExecution(agent_name="coding_agent")

    registry.register(first)
    registry.register(second)

    assert len(registry.list_all()) == 2


def test_filter_executions_by_status():
    registry = ExecutionRegistry()

    first = AgentExecution(agent_name="research_agent")
    second = AgentExecution(agent_name="coding_agent")

    second.complete()

    registry.register(first)
    registry.register(second)

    running = registry.filter_by_status(ExecutionStatus.RUNNING)
    completed = registry.filter_by_status(ExecutionStatus.COMPLETED)

    assert len(running) == 1
    assert running[0] == first

    assert len(completed) == 1
    assert completed[0] == second
