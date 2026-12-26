
from fastapi import APIRouter, HTTPException, status

from app.core.execution import AgentExecution, ExecutionStatus
from app.core.registry import ExecutionRegistry
from app.schemas.execution import (
    CreateExecutionRequest,
    ExecutionResponse,
    ExecutionStatsResponse,
)

router = APIRouter(prefix="/executions", tags=["Executions"])

registry = ExecutionRegistry()


@router.post(
    "",
    response_model=ExecutionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_execution(
    request: CreateExecutionRequest,
) -> AgentExecution:
    execution = AgentExecution(agent_name=request.agent_name)
    registry.register(execution)
    return execution


@router.get("", response_model=list[ExecutionResponse])
def list_executions() -> list[AgentExecution]:
    return registry.list_all()


@router.get("/stats", response_model=ExecutionStatsResponse)
def get_execution_stats() -> ExecutionStatsResponse:
    executions = registry.list_all()

    return ExecutionStatsResponse(
        total=len(executions),
        running=sum(e.status == ExecutionStatus.RUNNING for e in executions),
        completed=sum(e.status == ExecutionStatus.COMPLETED for e in executions),
        failed=sum(e.status == ExecutionStatus.FAILED for e in executions),
    )


@router.get("/{execution_id}", response_model=ExecutionResponse)
def get_execution(execution_id: str) -> AgentExecution:
    execution = registry.get(execution_id)

    if execution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found",
        )

    return execution
