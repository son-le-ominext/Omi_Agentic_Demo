# TSK-004 — FastAPI application entry (DSN-006, DSN-011, DSN-013)
from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.errors import register_exception_handlers
from app.routers import tasks


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="To-Do List API", version="0.1.0", lifespan=lifespan)
register_exception_handlers(app)
app.include_router(tasks.router)
