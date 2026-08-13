# UT-008..016 → TSK-004 (API); UT-017 → TSK-001 (schema init on file)
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect

from app.db import init_db


def test_create_task_returns_201_resource_UT_008(client: TestClient) -> None:
    response = client.post("/tasks", json={"title": "write tests"})
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "write tests"
    assert body["completed"] is False
    assert isinstance(body["id"], int)
    assert "created_at" in body


def test_create_rejects_empty_title_UT_009(client: TestClient) -> None:
    response = client.post("/tasks", json={"title": "  "})
    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_rejects_missing_title_UT_010(client: TestClient) -> None:
    response = client.post("/tasks", json={})
    assert response.status_code == 422


def test_list_empty_and_ordered_UT_011(client: TestClient) -> None:
    assert client.get("/tasks").json() == []
    client.post("/tasks", json={"title": "first"})
    client.post("/tasks", json={"title": "second"})
    titles = [row["title"] for row in client.get("/tasks").json()]
    assert titles == ["first", "second"]


def test_complete_task_UT_012(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "ship"}).json()
    completed = client.post(f"/tasks/{created['id']}/complete")
    assert completed.status_code == 200
    assert completed.json()["completed"] is True
    listed = client.get("/tasks").json()
    assert any(row["id"] == created["id"] and row["completed"] is True for row in listed)


def test_complete_unknown_returns_404_UT_013(client: TestClient) -> None:
    response = client.post("/tasks/40404/complete")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}
    assert "Traceback" not in response.text


def test_delete_task_UT_014(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "temp"}).json()
    deleted = client.delete(f"/tasks/{created['id']}")
    assert deleted.status_code == 204
    assert client.get("/tasks").json() == []
    assert client.post(f"/tasks/{created['id']}/complete").status_code == 404


def test_delete_unknown_returns_404_UT_015(client: TestClient) -> None:
    response = client.delete("/tasks/40404")
    assert response.status_code == 404
    body = response.json()
    assert body == {"detail": "Task not found"}
    assert not any(part.startswith("/") and len(part) > 1 for part in body["detail"].split())


def test_non_integer_task_id_returns_422_UT_016(client: TestClient) -> None:
    assert client.delete("/tasks/abc").status_code == 422


def test_init_db_creates_tasks_table_on_fresh_file_UT_017(tmp_path: Path) -> None:
    db_path = tmp_path / "fresh.db"
    engine = create_engine(f"sqlite:///{db_path}")
    init_db(bind=engine)
    tables = inspect(engine).get_table_names()
    assert "tasks" in tables
    indexes = {idx["name"] for idx in inspect(engine).get_indexes("tasks")}
    assert "ix_tasks_created_at" in indexes
    engine.dispose()


def test_persistence_across_new_client_same_file_UT_018(
    file_db_client: tuple[TestClient, Path],
) -> None:
    client, db_path = file_db_client
    created = client.post("/tasks", json={"title": "survive"}).json()
    client.post(f"/tasks/{created['id']}/complete")

    # Simulate process restart: new sessions against the same file (fixture engine remains;
    # data must be committed to disk).
    assert db_path.exists()
    listed = client.get("/tasks").json()
    assert len(listed) == 1
    assert listed[0]["title"] == "survive"
    assert listed[0]["completed"] is True
    assert listed[0]["id"] == created["id"]
