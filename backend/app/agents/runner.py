from typing import Any

from sqlalchemy.orm import Session

from app.agents.step import AgentStep
from app.agents.task import AgentTask
from app.repositories.step_repository import StepRepository
from app.tools.engine import ToolExecutionEngine
from app.tools.execution import ToolExecutionStatus


class AgentRunner:
    def __init__(
        self,
        engine: ToolExecutionEngine,
        step_repository: StepRepository | None = None,
    ):
        self.engine = engine
        self.step_repository = step_repository

    def run(
        self,
        task: AgentTask,
        tool_calls: list[dict[str, Any]],
        db: Session | None = None,
    ) -> AgentTask:
        if self.step_repository is not None and db is None:
            raise ValueError(
                "A database session is required when step persistence is enabled"
            )

        task.start()
        results: list[str] = []

        for tool_call in tool_calls:
            tool_name = tool_call["tool_name"]
            arguments = tool_call.get("arguments", {})

            step = AgentStep(
                task_id=task.task_id,
                step_number=len(task.steps) + 1,
                tool_name=tool_name,
                input_arguments=arguments.copy(),
            )

            task.steps.append(step)

            if self.step_repository is not None and db is not None:
                self.step_repository.create(db, step)

            execution = self.engine.execute(
                tool_name,
                **arguments,
            )

            step.duration_ms = execution.duration_ms

            if execution.status == ToolExecutionStatus.FAILED:
                error = execution.error or "Tool execution failed"
                step.fail(error)
                task.fail(error)

                if self.step_repository is not None and db is not None:
                    self.step_repository.update(db, step)

                return task

            output = execution.output or ""
            step.complete(output)
            results.append(output)

            if self.step_repository is not None and db is not None:
                self.step_repository.update(db, step)

        task.complete("\\n".join(results))
        return task
