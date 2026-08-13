# Detailed Design (詳細設計) — To-Do List App

- **Phase**: 02-design
- **Audience**: implementer, TL
- **Depends on**: basic-design.md DSN-001..007; ADR-001..004

## Module layout

```
app/
  main.py           # FastAPI app, lifespan, exception handlers
  db.py             # engine, SessionLocal, get_db, init_db
  models.py         # SQLAlchemy Task model
  schemas.py        # Pydantic request/response models
  repository.py     # DB access functions
  service.py        # use-case orchestration
  routers/
    tasks.py        # HTTP routes for DSN-002..005
  errors.py         # not-found helper, sanitizing 500 handler
```

Package name: `app`. Tests live under `tests/`.

## DSN-008 Task table schema and bootstrap

- **Covers**: REQ-001, REQ-003, REQ-007, NFR-002
- **Type**: data / persistence (detailed design)
- **Schema (SQLite DDL)**:

```sql
CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title VARCHAR(200) NOT NULL,
  completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_tasks_created_at ON tasks (created_at, id);
```

- **ORM mapping**: SQLAlchemy 2.0 `Mapped` columns; `completed` stored as boolean mapped to integer 0/1; `created_at` stored as UTC ISO-8601 text for stable ordering across restarts.
- **Bootstrap**: On application lifespan startup, call `init_db()` → `Base.metadata.create_all(bind=engine)` (ADR-004). No Alembic in v1.
- **Rollback / reset**: Delete (or replace) the SQLite file while the process is stopped. Re-start recreates empty schema via `create_all`. No in-place destructive migration required for v1 (greenfield).
- **Effect on existing rows**: N/A for first release; future column adds require a new ADR + migration approach.
- **Test seams**: create engine against `sqlite:///:memory:` or temp file; call `init_db` in fixture
- **Status**: active

## DSN-009 Layered request path

- **Covers**: REQ-001, REQ-003, REQ-004, REQ-005
- **Type**: structure (detailed design)
- **Behaviour**:
  1. Router parses/validates with Pydantic (DSN-010)
  2. Service applies use-case rules (idempotent complete, not-found)
  3. Repository executes SQLAlchemy queries inside the request-scoped session
  4. Session commit on success; rollback on exception (FastAPI dependency or middleware)
- **Transaction boundary**: one HTTP request → one DB session → one commit. No nested distributed transactions.
- **Depends on**: DSN-008, ADR-001
- **Test seams**: unit-test service with fake repository; IT uses real repository + SQLite
- **Status**: active

## DSN-010 Validation and use-case rules

- **Covers**: REQ-001, REQ-002, REQ-004, REQ-005, REQ-006
- **Type**: behaviour (detailed design)
- **Validation order (create)**:
  1. JSON body parse → missing/wrong types → `422`
  2. Pydantic field validators: strip whitespace; reject if empty; reject if length > 200 → `422`
  3. Persist title as validated stripped string
- **Complete**:
  1. Load by id; if missing → raise not-found → `404`
  2. Set `completed=True` even if already true; commit; return entity
- **Delete**:
  1. Load by id; if missing → `404`
  2. Delete row; commit; return no content
- **Concurrency**: single-user local; last-write-wins acceptable; no row locking design required
- **Test seams**: pure validator unit tests; service tests for idempotent complete and not-found
- **Status**: active

## DSN-011 Dependency injection and test seams

- **Covers**: REQ-001..007 (enables verification of all)
- **Type**: testability (detailed design)
- **Seams**:
  | Seam | Mechanism |
  |---|---|
  | DB session | FastAPI `Depends(get_db)` overridable via `app.dependency_overrides[get_db]` |
  | DB URL | env `TASKS_DATABASE_PATH` read at engine creation |
  | Clock | `created_at` set in service via `datetime.now(timezone.utc)`; optional injectable clock later if tests need freeze — default: assert ordering not absolute clock |
- **Pytest pattern**: fixture builds `TestClient`, overrides `get_db` to yield session on temp SQLite, runs `init_db`, truncates or unique file per test.
- **Status**: active

## DSN-012 Performance mechanism (NFR-001)

- **Covers**: NFR-001
- **Type**: NFR mechanism (detailed design)
- **Mechanism**:
  - Composite index `(created_at, id)` for list ordering (DSN-008)
  - Single-row primary-key lookups for complete/delete
  - No N+1 (no relationships)
  - Sync SQLAlchemy on SQLite is sufficient for ≤ 1,000 rows and sequential local traffic
- **Measurement plan**: system test (ST) on local machine: seed 1,000 tasks; for each of create/list/complete/delete, run 100 warm requests; record p95 wall time at HTTP client; pass if each p95 ≤ 200 ms.
- **Failure response**: if ST fails, add EXPLAIN QUERY PLAN evidence and revisit index/query before G4 approval — do not silently raise the NFR.
- **Test seams**: ST script uses live TestClient or running uvicorn against temp DB
- **Status**: active

## DSN-013 Exception handling and log hygiene (NFR-003)

- **Covers**: NFR-003, REQ-002, REQ-006
- **Type**: NFR mechanism / errors (detailed design)
- **Mechanism**:
  - Domain `TaskNotFoundError` → handler returns `404` `{"detail": "Task not found"}`
  - Request validation left to FastAPI default `422`
  - Catch-all handler for unhandled exceptions returns `500` `{"detail": "Internal server error"}` and logs exception server-side with `logger.exception`
  - Do not put `str(exc)` with paths into API bodies; do not enable debug exception pages in delivery config
- **Measurement plan**: IT/ST for 422/404 body shape; optional IT that triggers a forced internal error and asserts body has no traceback substring and no absolute path pattern
- **Depends on**: DSN-006
- **Test seams**: raise `TaskNotFoundError` in service unit test; override route to raise generic Exception for 500 body check
- **Status**: active

## Cross-cutting conventions

| Topic | Decision | ADR |
|---|---|---|
| ORM | SQLAlchemy 2.0 sync Session | ADR-001 |
| Task id | INTEGER AUTOINCREMENT | ADR-002 |
| DB location | `data/tasks.db` + env override | ADR-003 |
| Migrations | `create_all` on startup; file replace rollback | ADR-004 |
| API style | trailing-free paths under `/tasks` | — (obvious for greenfield) |
| Auth | none | charter / NFR-003 |
