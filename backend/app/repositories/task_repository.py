from sqlalchemy.orm import Session

from app.agents.task import AgentTask
from app.db.models import AgentTaskModel


class TaskRepository:
    def create(
        self,
        db: Session,
        task: AgentTask,
    ) -> AgentTaskModel:
        record = AgentTaskModel(
            task_id=task.task_id,
            agent_name=task.agent_name,
            task=task.task,
            status=task.status.value,
            result=task.result,
            error=task.error,
            created_at=task.created_at,
            finished_at=task.finished_at,
        )

        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get(
        self,
        db: Session,
        task_id: str,
    ) -> AgentTaskModel | None:
        return db.get(AgentTaskModel, task_id)

    def update(
        self,
        db: Session,
        task: AgentTask,
    ) -> AgentTaskModel | None:
        record = self.get(db, task.task_id)

        if record is None:
            return None

        record.status = task.status.value
        record.result = task.result
        record.error = task.error
        record.finished_at = task.finished_at

        db.commit()
        db.refresh(record)
        return record
