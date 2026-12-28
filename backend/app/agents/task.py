from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

from app.agents.step import AgentStep


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentTask:
    agent_name: str
    task: str
    task_id: str = field(default_factory=lambda: str(uuid4()))
    status: TaskStatus = TaskStatus.PENDING
    result: str | None = None
    error: str | None = None
    created_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    finished_at: datetime | None = None
    steps: list[AgentStep] = field(default_factory=list)

    def start(self) -> None:
        self.status = TaskStatus.RUNNING

    def complete(self, result: str) -> None:
        self.status = TaskStatus.COMPLETED
        self.result = result
        self.finished_at = datetime.now(UTC)

    def fail(self, error: str) -> None:
        self.status = TaskStatus.FAILED
        self.error = error
        self.finished_at = datetime.now(UTC)
