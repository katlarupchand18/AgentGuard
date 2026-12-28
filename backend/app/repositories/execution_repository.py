from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.execution import AgentExecution, ExecutionStatus
from app.db.models import ExecutionModel


class ExecutionRepository:

    def create(
        self,
        db: Session,
        execution: AgentExecution,
    ) -> ExecutionModel:
        record = ExecutionModel(
            execution_id=execution.execution_id,
            agent_name=execution.agent_name,
            status=execution.status.value,
            started_at=execution.started_at,
            finished_at=execution.finished_at,
            duration_ms=execution.duration_ms,
            error=execution.error,
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record

    def get(
        self,
        db: Session,
        execution_id: str,
    ) -> ExecutionModel | None:
        return db.get(ExecutionModel, execution_id)

    def list_all(self, db: Session) -> list[ExecutionModel]:
        statement = select(ExecutionModel).order_by(
            ExecutionModel.started_at.desc()
        )
        return list(db.scalars(statement).all())

    def count_by_status(
        self,
        db: Session,
        status: ExecutionStatus,
    ) -> int:
        statement = select(func.count()).select_from(
            ExecutionModel
        ).where(
            ExecutionModel.status == status.value
        )

        return db.scalar(statement) or 0

    def update_status(
        self,
        db: Session,
        execution_id: str,
        status: ExecutionStatus,
        finished_at: datetime | None = None,
        duration_ms: float | None = None,
        error: str | None = None,
    ) -> ExecutionModel | None:
        record = self.get(db, execution_id)

        if record is None:
            return None

        record.status = status.value
        record.finished_at = finished_at
        record.duration_ms = duration_ms
        record.error = error

        db.commit()
        db.refresh(record)

        return record
