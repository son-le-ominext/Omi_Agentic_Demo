# UT-019 → TSK-001 (path config); UT-020 → TSK-004 (500 hygiene)
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.db import database_url_from_path, resolve_database_path
from app.errors import register_exception_handlers


def test_resolve_database_path_override_UT_019(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "custom.db"
    monkeypatch.setenv("TASKS_DATABASE_PATH", str(target))
    assert resolve_database_path() == target.resolve()
    assert database_url_from_path(target).startswith("sqlite:///")


def test_unhandled_error_body_has_no_traceback_UT_020() -> None:
    probe = FastAPI()
    register_exception_handlers(probe)

    @probe.get("/boom")
    def _boom() -> None:
        raise RuntimeError("/secret/path/should-not-leak")

    with TestClient(probe, raise_server_exceptions=False) as client:
        response = client.get("/boom")
    assert response.status_code == 500
    body = response.json()
    assert body == {"detail": "Internal server error"}
    assert "Traceback" not in response.text
    assert "/secret/path" not in response.text
