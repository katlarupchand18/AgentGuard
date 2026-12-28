from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class ToolExecutionStatus(str, Enum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ToolExecution:
    tool_name: str
    input_arguments: dict[str, Any]
    execution_id: str = field(default_factory=lambda: str(uuid4()))
    status: ToolExecutionStatus = ToolExecutionStatus.RUNNING
    output: str | None = None
    error: str | None = None
    started_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    finished_at: datetime | None = None
    duration_ms: float | None = None
    attempts: int = 0
