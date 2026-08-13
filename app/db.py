# TSK-001 — DB engine, models, schema bootstrap (DSN-007, DSN-008, DSN-011, DSN-012)
from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base

_DEFAULT_RELATIVE = Path("data") / "tasks.db"


def resolve_database_path() -> Path:
    override = os.environ.get("TASKS_DATABASE_PATH")
    if override:
        return Path(override).expanduser().resolve()
    return (_DEFAULT_RELATIVE).resolve()


def database_url_from_path(path: Path) -> str:
    return f"sqlite:///{path}"


def create_db_engine(url: str | None = None) -> Engine:
    if url is None:
        path = resolve_database_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        url = database_url_from_path(path)
    engine = create_engine(url, connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection: object, _connection_record: object) -> None:
        cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


engine = create_db_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, class_=Session)


def init_db(bind: Engine | None = None) -> None:
    """Create tables and indexes (ADR-004)."""
    Base.metadata.create_all(bind=bind or engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
