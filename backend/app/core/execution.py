from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4


class ExecutionStatus(str, Enum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentExecution:
    agent_name: str
    execution_id: str = field(default_factory=lambda: str(uuid4()))
    status: ExecutionStatus = ExecutionStatus.RUNNING
    started_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    finished_at: datetime | None = None
    error: str | None = None

    def complete(self) -> None:
        self.status = ExecutionStatus.COMPLETED
        self.finished_at = datetime.now(UTC)

    def fail(self, error: str) -> None:
        self.status = ExecutionStatus.FAILED
        self.error = error
        self.finished_at = datetime.now(UTC)

    @property
    def duration_ms(self) -> float | None:
        if self.finished_at is None:
            return None

        duration = self.finished_at - self.started_at
        return duration.total_seconds() * 1000
