
import pytest
from pydantic import ValidationError

from app.core.execution import AgentExecution, ExecutionStatus
from app.schemas.execution import (
    CreateExecutionRequest,
    ExecutionResponse,
    ExecutionStatsResponse,
)


def test_create_execution_request():
    request = CreateExecutionRequest(agent_name="research_agent")

    assert request.agent_name == "research_agent"


def test_create_execution_request_rejects_empty_name():
    with pytest.raises(ValidationError):
        CreateExecutionRequest(agent_name="")


def test_execution_response_from_execution():
    execution = AgentExecution(agent_name="research_agent")

    response = ExecutionResponse.model_validate(execution)

    assert response.execution_id == execution.execution_id
    assert response.agent_name == "research_agent"
    assert response.status == ExecutionStatus.RUNNING


def test_execution_stats_response():
    stats = ExecutionStatsResponse(
        total=5,
        running=2,
        completed=2,
        failed=1,
    )

    assert stats.total == 5
    assert stats.running == 2
    assert stats.completed == 2
    assert stats.failed == 1

