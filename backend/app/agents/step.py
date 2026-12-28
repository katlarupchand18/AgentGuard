from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class StepStatus(str, Enum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentStep:
    task_id: str
    step_number: int
    tool_name: str
    input_arguments: dict[str, Any]

    step_id: str = field(default_factory=lambda: str(uuid4()))
    status: StepStatus = StepStatus.RUNNING
    output: str | None = None
    error: str | None = None
    started_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    finished_at: datetime | None = None
    duration_ms: float | None = None

    def complete(self, output: str) -> None:
        self.status = StepStatus.COMPLETED
        self.output = output
        self.finished_at = datetime.now(UTC)

    def fail(self, error: str) -> None:
        self.status = StepStatus.FAILED
        self.error = error
        self.finished_at = datetime.now(UTC)
