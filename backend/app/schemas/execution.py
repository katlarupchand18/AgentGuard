
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.execution import ExecutionStatus


class CreateExecutionRequest(BaseModel):
    agent_name: str = Field(min_length=1, max_length=100)


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    execution_id: str
    agent_name: str
    status: ExecutionStatus
    started_at: datetime
    finished_at: datetime | None
    duration_ms: float | None
    error: str | None


class ExecutionStatsResponse(BaseModel):
    total: int
    running: int
    completed: int
    failed: int
