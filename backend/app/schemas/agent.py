from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.agents.step import StepStatus
from app.agents.task import TaskStatus


class ToolCallRequest(BaseModel):
    tool_name: str = Field(min_length=1, max_length=100)
    arguments: dict[str, Any] = Field(default_factory=dict)


class CreateAgentTaskRequest(BaseModel):
    agent_name: str = Field(min_length=1, max_length=100)
    task: str = Field(min_length=1)
    tool_calls: list[ToolCallRequest] = Field(default_factory=list)


class AgentTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    task_id: str
    agent_name: str
    task: str
    status: TaskStatus
    result: str | None
    error: str | None
    created_at: datetime
    finished_at: datetime | None


class AgentStepResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    step_id: str
    task_id: str
    step_number: int
    tool_name: str
    input_arguments: dict[str, Any]
    status: StepStatus
    output: str | None
    error: str | None
    started_at: datetime
    finished_at: datetime | None
    duration_ms: float | None
