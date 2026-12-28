from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.execution import AgentExecution, ExecutionStatus
from app.db.database import get_db
from app.repositories.execution_repository import ExecutionRepository
from app.schemas.execution import (
    CreateExecutionRequest,
    ExecutionResponse,
    ExecutionStatsResponse,
)

router = APIRouter(prefix="/executions", tags=["Executions"])

repository = ExecutionRepository()

DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post(
    "",
    response_model=ExecutionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_execution(
    request: CreateExecutionRequest,
    db: DatabaseSession,
):
    execution = AgentExecution(agent_name=request.agent_name)
    return repository.create(db, execution)


@router.get("", response_model=list[ExecutionResponse])
def list_executions(db: DatabaseSession):
    return repository.list_all(db)


@router.get("/stats", response_model=ExecutionStatsResponse)
def get_execution_stats(db: DatabaseSession):
    running = repository.count_by_status(db, ExecutionStatus.RUNNING)
    completed = repository.count_by_status(db, ExecutionStatus.COMPLETED)
    failed = repository.count_by_status(db, ExecutionStatus.FAILED)

    return ExecutionStatsResponse(
        total=running + completed + failed,
        running=running,
        completed=completed,
        failed=failed,
    )


@router.get("/{execution_id}", response_model=ExecutionResponse)
def get_execution(
    execution_id: str,
    db: DatabaseSession,
):
    execution = repository.get(db, execution_id)

    if execution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found",
        )

    return execution
