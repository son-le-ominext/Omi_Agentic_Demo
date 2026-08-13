# UT-004..007 → TSK-003
from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app import service
from app.errors import TaskNotFoundError
from app.schemas import TaskCreate


def test_create_and_list_ordered_UT_004(db_session: Session) -> None:
    first = service.create_task(db_session, TaskCreate(title="alpha"))
    second = service.create_task(db_session, TaskCreate(title="beta"))
    db_session.commit()
    listed = service.list_tasks(db_session)
    assert [t.id for t in listed] == [first.id, second.id]
    assert all(t.completed is False for t in listed)


def test_complete_is_idempotent_UT_005(db_session: Session) -> None:
    task = service.create_task(db_session, TaskCreate(title="done-me"))
    db_session.commit()
    once = service.complete_task(db_session, task.id)
    twice = service.complete_task(db_session, task.id)
    assert once.completed is True
    assert twice.completed is True
    assert twice.id == task.id


def test_complete_missing_raises_UT_006(db_session: Session) -> None:
    with pytest.raises(TaskNotFoundError):
        service.complete_task(db_session, 99999)


def test_delete_missing_raises_UT_007(db_session: Session) -> None:
    with pytest.raises(TaskNotFoundError):
        service.delete_task(db_session, 99999)
