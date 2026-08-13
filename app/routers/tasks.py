# TSK-004 — Task HTTP routes (DSN-002, DSN-003, DSN-004, DSN-005)
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app import service
from app.db import get_db
from app.schemas import TaskCreate, TaskRead

router = APIRouter(prefix="/tasks", tags=["tasks"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: DbSession) -> TaskRead:
    task = service.create_task(db, payload)
    return TaskRead.model_validate(task)


@router.get("", response_model=list[TaskRead])
def list_tasks(db: DbSession) -> list[TaskRead]:
    tasks = service.list_tasks(db)
    return [TaskRead.model_validate(t) for t in tasks]


@router.post("/{task_id}/complete", response_model=TaskRead)
def complete_task(task_id: int, db: DbSession) -> TaskRead:
    task = service.complete_task(db, task_id)
    return TaskRead.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DbSession) -> Response:
    service.delete_task(db, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
