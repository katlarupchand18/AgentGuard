import pytest

from app.tools.registry import ToolRegistry
from app.tools.tool import Tool


def add_numbers(a: int, b: int) -> str:
    return str(a + b)


def test_register_tool():
    registry = ToolRegistry()
    tool = Tool("calculator", "Adds numbers", add_numbers)

    registry.register(tool)

    assert registry.get("calculator") is tool


def test_get_unknown_tool():
    registry = ToolRegistry()

    assert registry.get("unknown") is None


def test_list_tools():
    registry = ToolRegistry()

    registry.register(
        Tool("calculator", "Adds numbers", add_numbers)
    )
    registry.register(
        Tool("second_tool", "Another tool", add_numbers)
    )

    assert len(registry.list_all()) == 2


def test_duplicate_tool_registration():
    registry = ToolRegistry()
    tool = Tool("calculator", "Adds numbers", add_numbers)

    registry.register(tool)

    with pytest.raises(ValueError):
        registry.register(tool)


def test_execute_tool():
    registry = ToolRegistry()
    registry.register(
        Tool("calculator", "Adds numbers", add_numbers)
    )

    result = registry.execute("calculator", a=10, b=20)

    assert result == "30"


def test_execute_unknown_tool():
    registry = ToolRegistry()

    with pytest.raises(KeyError):
        registry.execute("unknown", a=10, b=20)
