# TSK-003 — Repository layer (DSN-009)
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task


def insert_task(db: Session, *, title: str, created_at: str) -> Task:
    task = Task(title=title, completed=False, created_at=created_at)
    db.add(task)
    db.flush()
    db.refresh(task)
    return task


def list_tasks_ordered(db: Session) -> list[Task]:
    stmt = select(Task).order_by(Task.created_at.asc(), Task.id.asc())
    return list(db.scalars(stmt).all())


def get_task_by_id(db: Session, task_id: int) -> Task | None:
    return db.get(Task, task_id)


def save_task(db: Session, task: Task) -> Task:
    db.add(task)
    db.flush()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.flush()
