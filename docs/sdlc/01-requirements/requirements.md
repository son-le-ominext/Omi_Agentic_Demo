# Requirements — To-Do List App

- **Phase**: 01-requirements (要件定義)
- **Sources**: `docs/sdlc/00-kickoff/charter.md` (confirmed 2026-08-13)
- **Scope check**: Matches charter in-scope capabilities (add / list / complete / delete / SQLite persistence). No scope expansions beyond the charter.

## Glossary

| Term | Meaning |
|---|---|
| Task | A to-do item with a unique identity, a title, a completion state, and creation timestamp |
| Title | Non-empty text that names the task; the only user-supplied content field in scope |
| Completed | Task state after a successful complete operation; still listable |
| Persist | Survive process stop and start using the configured SQLite store |

## Functional requirements

## REQ-001 Create a task with a title
- **Priority**: must
- **Actor**: API client (single local user)
- **Trigger**: client submits a create-task request with a title
- **Behaviour**: the system stores a new task and returns it with a unique identifier, title, completed=false, and a creation timestamp
- **Acceptance criteria** (受入条件):
  - Given a non-empty title, when the client creates a task, then the response includes a unique task id, the same title, completed=false, and a creation timestamp, and a subsequent list includes that task.
  - Given two successful creates, when both complete, then the two tasks have different ids.
- **Source**: charter §1 In scope — Add task
- **Open questions**: none
- **Status**: active

## REQ-002 Reject invalid titles on create
- **Priority**: must
- **Actor**: API client
- **Trigger**: client submits a create-task request with a missing, empty, or whitespace-only title
- **Behaviour**: the system rejects the request without creating a task
- **Acceptance criteria** (受入条件):
  - Given a missing, empty, or whitespace-only title, when the client creates a task, then the system returns a client error (HTTP 4xx) and the task list count is unchanged.
- **Source**: charter §1 Add task (title required); edge behaviour for testability
- **Open questions**: none
- **Status**: active

## REQ-003 List all tasks in creation order
- **Priority**: must
- **Actor**: API client
- **Trigger**: client requests the task list
- **Behaviour**: the system returns every stored task, ordered by creation time ascending (oldest first). No filters in scope.
- **Acceptance criteria** (受入条件):
  - Given zero tasks, when the client lists tasks, then the response is an empty collection.
  - Given two or more tasks created at different times, when the client lists tasks, then all tasks are returned and ordered by creation time ascending.
- **Source**: charter §1 List tasks; charter §7 ordering resolved in 要件定義 as creation-time ascending, no filters
- **Open questions**: none
- **Status**: active

## REQ-004 Complete a task
- **Priority**: must
- **Actor**: API client
- **Trigger**: client requests completion for an existing incomplete task by id
- **Behaviour**: the system marks that task completed=true; the task remains listable
- **Acceptance criteria** (受入条件):
  - Given an existing incomplete task, when the client completes it, then that task has completed=true and still appears in the list with the same id and title.
  - Given an already-completed task, when the client completes it again, then the operation succeeds and the task remains completed=true (idempotent).
- **Source**: charter §1 Complete task
- **Open questions**: none
- **Status**: active

## REQ-005 Delete a task permanently
- **Priority**: must
- **Actor**: API client
- **Trigger**: client requests deletion for an existing task by id
- **Behaviour**: the system removes the task permanently (hard delete); it no longer appears in the list
- **Acceptance criteria** (受入条件):
  - Given an existing task (complete or incomplete), when the client deletes it, then a subsequent list does not include that id, and a subsequent complete or delete for that id fails as not found (see REQ-006).
- **Source**: charter §1 Delete task — "Remove a task permanently"
- **Open questions**: none
- **Status**: active

## REQ-006 Unknown task id returns not found
- **Priority**: must
- **Actor**: API client
- **Trigger**: client completes or deletes a task id that does not exist (including previously deleted)
- **Behaviour**: the system returns a not-found error without changing other tasks
- **Acceptance criteria** (受入条件):
  - Given a task id that is not in the store, when the client completes or deletes it, then the system returns HTTP 404 and the set of remaining tasks is unchanged.
- **Source**: charter §1 edge behaviour for complete/delete; required for testability
- **Open questions**: none
- **Status**: active

## REQ-007 Tasks persist across process restart
- **Priority**: must
- **Actor**: operator / API client
- **Trigger**: service process stops and starts again using the same SQLite store
- **Behaviour**: previously created tasks that were not deleted are still available with the same ids, titles, and completion states
- **Acceptance criteria** (受入条件):
  - Given one or more tasks created and optionally completed, when the process fully restarts against the same SQLite file, then listing returns those tasks with unchanged id, title, and completed values.
- **Source**: charter §1 Persistence — "Tasks survive process restart via SQLite"
- **Open questions**: none
- **Status**: active

## Non-functional requirements

## NFR-001 Local single-user response time
- **Category**: performance
- **Target**: for sequential requests on a local machine with up to 1,000 stored tasks, each create / list / complete / delete round-trip completes in ≤ 200 ms at the API boundary (p95 over 100 warm requests per operation)
- **Acceptance criteria** (受入条件): system test measures p95 ≤ 200 ms for each of create, list, complete, and delete under the stated conditions
- **Verification**: system test (ST), not unit test
- **Source**: charter §2 stack (local FastAPI + SQLite); demo single-user scale
- **Status**: active

## NFR-002 SQLite durability for restart
- **Category**: backup and recovery / operability
- **Target**: durable state is the SQLite database file on local disk; copying that file while the service is stopped is a valid backup; restoring by replacing the file before start recovers the task set
- **Acceptance criteria** (受入条件):
  - Given a stopped service and a copied SQLite file, when the original file is replaced with the copy and the service starts, then the task list matches the backup contents.
- **Verification**: system test (ST) / operational scenario
- **Source**: charter §1 Persistence; charter §2 SQLite
- **Status**: active

## NFR-003 Error clarity without auth surface
- **Category**: security / operability and monitoring
- **Target**: no authentication or multi-user authorization in scope; every error response uses an appropriate HTTP status and a machine-readable body that does not include stack traces or filesystem paths
- **Acceptance criteria** (受入条件):
  - Given invalid input or not-found cases (REQ-002, REQ-006), when the API returns an error, then the status is 4xx, the body is structured (e.g. JSON detail), and the body contains neither a Python traceback nor an absolute filesystem path.
- **Verification**: system test (ST) and/or integration test (IT)
- **Source**: charter §1 Out of scope — Multi-user auth; operability for API clients
- **Status**: active

## NFR categories — explicit coverage

| Category | Disposition |
|---|---|
| performance | NFR-001 |
| availability (HA / multi-instance) | **not required** — single local process per charter out-of-scope for multi-instance |
| security | NFR-003 (no auth by design; error hygiene only) |
| operability and monitoring | NFR-002, NFR-003 (HTTP statuses + structured errors; no APM required) |
| backup and recovery | NFR-002 |
| capacity and growth | covered by NFR-001 bound (≤ 1,000 tasks); horizontal scale **not required** |
| compatibility (browser/OS/device) | **not required** — API-first; no UI client in scope |
| i18n and locale | **not required** — API messages may be English; no locale switching |
| accessibility | **not required** — no end-user UI in scope |
| legal and audit | **not required** — personal local demo; no audit-log mandate |

## Consistency review (contradiction check)

Reviewed 2026-08-13 against charter and across REQ/NFR set:

| Check | Result |
|---|---|
| Delete permanence vs soft-delete | Consistent — REQ-005 hard delete; charter "permanently" |
| Complete vs list visibility | Consistent — REQ-004 keeps completed tasks listable |
| Title-only vs extra fields | Consistent — only title in scope; description/due date remain out of scope |
| Persistence vs in-memory | Consistent — REQ-007 + NFR-002 require SQLite file durability |
| Auth NFRs vs charter out-of-scope | Consistent — NFR-003 states no auth; matches charter |
| Performance bound vs capacity | Consistent — NFR-001 states 1,000-task local bound; no HA claim |

**Verdict**: no contradictions found. Listed as reviewed for G1 DoD.

## Scope delta vs charter

| Item | Status |
|---|---|
| Add / list / complete / delete / SQLite persistence | in charter — specified as REQ-001..007 |
| Title-only content model | charter minimum; no scope change |
| Creation-order listing, no filters | charter §7 delegated to 要件定義 — resolved, not a scope expansion |
| Hard delete | charter wording — resolved |
| Auth, sharing, mobile, cloud DB, recurring/tags/UI | remain out of scope — no change request |
