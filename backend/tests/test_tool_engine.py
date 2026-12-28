from app.tools.engine import ToolExecutionEngine
from app.tools.execution import ToolExecutionStatus
from app.tools.registry import ToolRegistry
from app.tools.tool import Tool


def add_numbers(a: int, b: int) -> str:
    return str(a + b)


def failing_tool() -> str:
    raise ValueError("Calculation failed")


def test_successful_tool_execution():
    registry = ToolRegistry()
    registry.register(
        Tool("calculator", "Adds numbers", add_numbers)
    )

    engine = ToolExecutionEngine(registry)
    result = engine.execute("calculator", a=10, b=20)

    assert result.status == ToolExecutionStatus.COMPLETED
    assert result.output == "30"
    assert result.error is None


def test_tool_execution_records_input():
    registry = ToolRegistry()
    registry.register(
        Tool("calculator", "Adds numbers", add_numbers)
    )

    engine = ToolExecutionEngine(registry)
    result = engine.execute("calculator", a=10, b=20)

    assert result.input_arguments == {"a": 10, "b": 20}


def test_tool_execution_has_unique_id():
    registry = ToolRegistry()
    registry.register(
        Tool("calculator", "Adds numbers", add_numbers)
    )

    engine = ToolExecutionEngine(registry)
    first = engine.execute("calculator", a=1, b=2)
    second = engine.execute("calculator", a=3, b=4)

    assert first.execution_id != second.execution_id


def test_failed_tool_execution():
    registry = ToolRegistry()
    registry.register(
        Tool("failing_tool", "Always fails", failing_tool)
    )

    engine = ToolExecutionEngine(registry)
    result = engine.execute("failing_tool")

    assert result.status == ToolExecutionStatus.FAILED
    assert result.error == "ValueError: Calculation failed"
    assert result.output is None


def test_unknown_tool_execution():
    registry = ToolRegistry()
    engine = ToolExecutionEngine(registry)

    result = engine.execute("unknown_tool")

    assert result.status == ToolExecutionStatus.FAILED
    assert "Tool not found" in result.error


def test_execution_records_duration():
    registry = ToolRegistry()
    registry.register(
        Tool("calculator", "Adds numbers", add_numbers)
    )

    engine = ToolExecutionEngine(registry)
    result = engine.execute("calculator", a=5, b=5)

    assert result.duration_ms is not None
    assert result.duration_ms >= 0
    assert result.finished_at is not None


def test_engine_retries_failed_tool():
    attempts = {"count": 0}

    def flaky_tool():
        attempts["count"] += 1

        if attempts["count"] < 3:
            raise ValueError("Temporary failure")

        return "Success"

    registry = ToolRegistry()
    registry.register(
        Tool(
            name="flaky",
            description="A tool that succeeds after retries",
            function=flaky_tool,
        )
    )

    engine = ToolExecutionEngine(registry, max_retries=2)
    result = engine.execute("flaky")

    assert result.status == ToolExecutionStatus.COMPLETED
    assert result.output == "Success"
    assert result.attempts == 3


def test_engine_stops_after_retry_limit():
    attempts = {"count": 0}

    def failing_tool():
        attempts["count"] += 1
        raise ValueError("Persistent failure")

    registry = ToolRegistry()
    registry.register(
        Tool(
            name="failing",
            description="Always fails",
            function=failing_tool,
        )
    )

    engine = ToolExecutionEngine(registry, max_retries=2)
    result = engine.execute("failing")

    assert result.status == ToolExecutionStatus.FAILED
    assert result.attempts == 3
    assert attempts["count"] == 3
    assert "Persistent failure" in result.error


def test_engine_does_not_retry_by_default():
    attempts = {"count": 0}

    def failing_tool():
        attempts["count"] += 1
        raise ValueError("Failure")

    registry = ToolRegistry()
    registry.register(
        Tool(
            name="failing",
            description="Always fails",
            function=failing_tool,
        )
    )

    engine = ToolExecutionEngine(registry)
    result = engine.execute("failing")

    assert result.status == ToolExecutionStatus.FAILED
    assert result.attempts == 1
    assert attempts["count"] == 1


def test_engine_rejects_negative_retries():
    import pytest

    with pytest.raises(ValueError, match="max_retries"):
        ToolExecutionEngine(ToolRegistry(), max_retries=-1)
