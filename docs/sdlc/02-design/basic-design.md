# Basic Design (基本設計) — To-Do List App

- **Phase**: 02-design
- **Audience**: customer, PM, BrSE
- **Stack constraint**: FastAPI + SQLite (charter)
- **Baseline**: G1-approved REQ-001..007, NFR-001..003

## System context

A single local FastAPI process exposes an HTTP JSON API for one operator. Durable state is one SQLite file on disk. No authentication, no UI, no multi-instance deployment.

```
API client ──HTTP/JSON──▶ FastAPI app ──SQLAlchemy──▶ SQLite file
```

## DSN-001 Task resource (external)

- **Covers**: REQ-001, REQ-003, REQ-004
- **Type**: data (basic design)
- **Interface**: JSON object fields returned by create/list/complete

| Field | Type | Notes |
|---|---|---|
| id | integer | Unique, assigned by the system, stable across restarts |
| title | string | Exact title supplied on create (trimmed of leading/trailing whitespace only after validation of non-empty) |
| completed | boolean | false on create; true after complete |
| created_at | string (ISO-8601 UTC) | Set on create; immutable |

- **Behaviour**: Clients never supply `id`, `completed`, or `created_at` on create. Complete and delete address a task by `id`.
- **Errors**: none specific (see DSN-006)
- **Test seams**: assert JSON shape via HTTP contract tests; fixture factory builds Task dicts
- **Status**: active

## DSN-002 Create task API

- **Covers**: REQ-001, REQ-002
- **Type**: API (basic design)
- **Interface**:
  - `POST /tasks`
  - Request body: `{ "title": string }`
  - Success: `201` + Task resource (DSN-001)
  - Validation failure: `422` (schema / empty / whitespace-only title)
- **Validation**: `title` required; after strip, length must be ≥ 1; max length 200 characters
- **Behaviour**: Persists a new incomplete task and returns it. Two successful creates yield distinct `id` values.
- **Errors**: `422` with structured body (DSN-006); does not create a row on failure
- **NFR mechanism**: single INSERT; no auth; contributes to NFR-001 budget
- **Depends on**: DSN-001, DSN-007
- **Test seams**: `TestClient` POST; override DB session to in-memory or temp file SQLite
- **Status**: active

## DSN-003 List tasks API

- **Covers**: REQ-003
- **Type**: API (basic design)
- **Interface**:
  - `GET /tasks`
  - Success: `200` + JSON array of Task resources, ordered by `created_at` ascending, then `id` ascending as tie-break
- **Validation**: none (no query params in scope)
- **Behaviour**: Returns every stored task including completed. Empty store → `[]`.
- **Errors**: none expected for happy path; unexpected failures → DSN-006 `500` policy
- **Depends on**: DSN-001, DSN-007
- **Test seams**: seed N tasks with known timestamps; assert order
- **Status**: active

## DSN-004 Complete task API

- **Covers**: REQ-004, REQ-006
- **Type**: API (basic design)
- **Interface**:
  - `POST /tasks/{task_id}/complete`
  - Success: `200` + Task resource with `completed=true`
  - Missing id: `404`
- **Validation**: `task_id` path must be a positive integer (else `422`)
- **Behaviour**: Sets `completed=true`. If already completed, still returns `200` with `completed=true` (idempotent). Task remains listable.
- **Errors**: `404` when id not found; `422` for non-integer path
- **Depends on**: DSN-001, DSN-006
- **Test seams**: complete twice; complete missing id
- **Status**: active

## DSN-005 Delete task API

- **Covers**: REQ-005, REQ-006
- **Type**: API (basic design)
- **Interface**:
  - `DELETE /tasks/{task_id}`
  - Success: `204` empty body
  - Missing id: `404`
- **Validation**: `task_id` positive integer (else `422`)
- **Behaviour**: Hard delete. Subsequent list omits the id; subsequent complete/delete for that id returns `404`.
- **Errors**: `404` / `422` per DSN-006
- **Depends on**: DSN-006
- **Test seams**: delete then list; delete then complete
- **Status**: active

## DSN-006 Error response contract

- **Covers**: REQ-002, REQ-006, NFR-003
- **Type**: API / errors (basic design)
- **Interface**: All error responses are JSON. Prefer FastAPI/Starlette standard shapes:

| Situation | Status | Body shape |
|---|---|---|
| Pydantic / path validation | 422 | `{"detail": ...}` (FastAPI validation error list or string) |
| Task not found | 404 | `{"detail": "Task not found"}` |
| Unhandled server error | 500 | `{"detail": "Internal server error"}` — no traceback, no filesystem path |

- **Behaviour**: No authentication endpoints. Error bodies must not include Python tracebacks or absolute filesystem paths (NFR-003).
- **Measurement plan (NFR-003)**: IT/ST assert status codes and scan response text for traceback markers and absolute path patterns.
- **Test seams**: force 422/404; optional handler test for 500 sanitization
- **Status**: active

## DSN-007 SQLite persistence and backup (operator view)

- **Covers**: REQ-007, NFR-002
- **Type**: operability (basic design)
- **Interface**:
  - Default database file: `data/tasks.db` relative to process working directory
  - Override: environment variable `TASKS_DATABASE_PATH` (filesystem path) — see ADR-003
- **Behaviour**: Stopping and starting the process against the same file preserves tasks (REQ-007). While the service is stopped, copying the SQLite file is a valid backup; replacing the file before start restores that snapshot (NFR-002).
- **Errors**: If the database file cannot be opened at startup, the process fails fast with a clear log message (log may include path; API error responses still must not — NFR-003).
- **Measurement plan (NFR-002)**: ST stops service, copies DB, mutates/restores, restarts, compares list payloads.
- **Test seams**: temp directory DB path per test; restart simulated by new app instance on same file
- **Status**: active

## API summary

| Method | Path | Success | Primary REQs |
|---|---|---|---|
| POST | /tasks | 201 | REQ-001, REQ-002 |
| GET | /tasks | 200 | REQ-003 |
| POST | /tasks/{task_id}/complete | 200 | REQ-004, REQ-006 |
| DELETE | /tasks/{task_id} | 204 | REQ-005, REQ-006 |

No other public endpoints in scope.
