# TSK-003 — Service use-cases (DSN-009, DSN-010, DSN-013)
from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app import repository
from app.errors import TaskNotFoundError
from app.models import Task
from app.schemas import TaskCreate


def _utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def create_task(db: Session, payload: TaskCreate) -> Task:
    return repository.insert_task(db, title=payload.title, created_at=_utc_now_iso())


def list_tasks(db: Session) -> list[Task]:
    return repository.list_tasks_ordered(db)


def complete_task(db: Session, task_id: int) -> Task:
    task = repository.get_task_by_id(db, task_id)
    if task is None:
        raise TaskNotFoundError()
    task.completed = True
    return repository.save_task(db, task)


def delete_task(db: Session, task_id: int) -> None:
    task = repository.get_task_by_id(db, task_id)
    if task is None:
        raise TaskNotFoundError()
    repository.delete_task(db, task)
