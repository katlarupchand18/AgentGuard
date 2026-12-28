from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.step import AgentStep
from app.db.models import AgentStepModel


class StepRepository:
    def create(
        self,
        db: Session,
        step: AgentStep,
    ) -> AgentStepModel:
        record = AgentStepModel(
            step_id=step.step_id,
            task_id=step.task_id,
            step_number=step.step_number,
            tool_name=step.tool_name,
            input_arguments=step.input_arguments,
            status=step.status.value,
            output=step.output,
            error=step.error,
            started_at=step.started_at,
            finished_at=step.finished_at,
            duration_ms=step.duration_ms,
        )

        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get(
        self,
        db: Session,
        step_id: str,
    ) -> AgentStepModel | None:
        return db.get(AgentStepModel, step_id)

    def list_by_task(
        self,
        db: Session,
        task_id: str,
    ) -> list[AgentStepModel]:
        statement = (
            select(AgentStepModel)
            .where(AgentStepModel.task_id == task_id)
            .order_by(AgentStepModel.step_number)
        )
        return list(db.scalars(statement).all())

    def update(
        self,
        db: Session,
        step: AgentStep,
    ) -> AgentStepModel | None:
        record = self.get(db, step.step_id)

        if record is None:
            return None

        record.status = step.status.value
        record.output = step.output
        record.error = step.error
        record.finished_at = step.finished_at
        record.duration_ms = step.duration_ms

        db.commit()
        db.refresh(record)
        return record
