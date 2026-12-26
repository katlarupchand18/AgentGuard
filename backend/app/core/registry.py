
from app.core.execution import AgentExecution, ExecutionStatus


class ExecutionRegistry:
    def __init__(self):
        self._executions: dict[str, AgentExecution] = {}

    def register(self, execution: AgentExecution) -> None:
        self._executions[execution.execution_id] = execution

    def get(self, execution_id: str) -> AgentExecution | None:
        return self._executions.get(execution_id)

    def list_all(self) -> list[AgentExecution]:
        return list(self._executions.values())

    def filter_by_status(
        self,
        status: ExecutionStatus,
    ) -> list[AgentExecution]:
        return [
            execution
            for execution in self._executions.values()
            if execution.status == status
        ]
