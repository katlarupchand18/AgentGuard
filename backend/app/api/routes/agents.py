from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.agents.runner import AgentRunner
from app.agents.task import AgentTask
from app.db.database import get_db
from app.repositories.step_repository import StepRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.agent import (
    AgentStepResponse,
    AgentTaskResponse,
    CreateAgentTaskRequest,
)
from app.tools.engine import ToolExecutionEngine
from app.tools.registry import ToolRegistry
from app.tools.tool import Tool

router = APIRouter(prefix="/agent/tasks", tags=["Agent Tasks"])

DatabaseSession = Annotated[Session, Depends(get_db)]

task_repository = TaskRepository()
step_repository = StepRepository()


def add_numbers(a: float, b: float) -> str:
    return str(a + b)


def multiply_numbers(a: float, b: float) -> str:
    return str(a * b)


def create_runner() -> AgentRunner:
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="add",
            description="Add two numbers",
            function=add_numbers,
        )
    )

    registry.register(
        Tool(
            name="multiply",
            description="Multiply two numbers",
            function=multiply_numbers,
        )
    )

    return AgentRunner(
        ToolExecutionEngine(registry),
        step_repository,
    )


@router.post(
    "",
    response_model=AgentTaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_agent_task(
    request: CreateAgentTaskRequest,
    db: DatabaseSession,
):
    task = AgentTask(
        agent_name=request.agent_name,
        task=request.task,
    )

    task_repository.create(db, task)

    runner = create_runner()

    runner.run(
        task,
        [
            tool_call.model_dump()
            for tool_call in request.tool_calls
        ],
        db=db,
    )

    task_repository.update(db, task)

    return task_repository.get(db, task.task_id)


@router.get(
    "/{task_id}",
    response_model=AgentTaskResponse,
)
def get_agent_task(
    task_id: str,
    db: DatabaseSession,
):
    task = task_repository.get(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent task not found",
        )

    return task


@router.get(
    "/{task_id}/steps",
    response_model=list[AgentStepResponse],
)
def get_agent_task_steps(
    task_id: str,
    db: DatabaseSession,
):
    task = task_repository.get(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent task not found",
        )

    return step_repository.list_by_task(db, task_id)
