# UT-001..003 → TSK-002
from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas import TaskCreate


def test_title_is_stripped_and_accepted_UT_001() -> None:
    payload = TaskCreate(title="  buy milk  ")
    assert payload.title == "buy milk"


def test_whitespace_only_title_rejected_UT_002() -> None:
    with pytest.raises(ValidationError):
        TaskCreate(title="   ")


def test_title_longer_than_200_rejected_UT_003() -> None:
    with pytest.raises(ValidationError):
        TaskCreate(title="x" * 201)
