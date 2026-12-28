from datetime import UTC, datetime
from time import perf_counter
from typing import Any

from app.tools.execution import (
    ToolExecution,
    ToolExecutionStatus,
)
from app.tools.registry import ToolRegistry


class ToolExecutionEngine:
    def __init__(
        self,
        registry: ToolRegistry,
        max_retries: int = 0,
    ):
        if max_retries < 0:
            raise ValueError("max_retries cannot be negative")

        self.registry = registry
        self.max_retries = max_retries

    def execute(
        self,
        tool_name: str,
        **kwargs: Any,
    ) -> ToolExecution:
        execution = ToolExecution(
            tool_name=tool_name,
            input_arguments=kwargs.copy(),
        )

        start_time = perf_counter()
        tool = self.registry.get(tool_name)

        if tool is None:
            execution.status = ToolExecutionStatus.FAILED
            execution.error = f"KeyError: Tool not found: {tool_name}"
        else:
            for _ in range(self.max_retries + 1):
                execution.attempts += 1

                try:
                    execution.output = tool.execute(**kwargs)
                    execution.status = ToolExecutionStatus.COMPLETED
                    execution.error = None
                    break

                except Exception as exc:  # noqa: BLE001
                    execution.status = ToolExecutionStatus.FAILED
                    execution.error = f"{type(exc).__name__}: {exc}"

        execution.finished_at = datetime.now(UTC)
        execution.duration_ms = (
            perf_counter() - start_time
        ) * 1000

        return execution
