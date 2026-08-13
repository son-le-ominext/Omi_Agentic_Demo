# Project Charter — To-Do List App

- **Kickoff date**: 2026-08-13
- **Status**: confirmed 2026-08-13 (Phase 01 要件定義 started by Project Owner)
- **Framework**: Omi Agentic SDLC (AIが作る → 機械が検証する → 人が承認する)

## 1. Scope

### In scope

A To-Do List application with persistence:

| Capability | Description |
|---|---|
| **Add task** | Create a new task with a title (and any fields agreed in 要件定義) |
| **List tasks** | Retrieve all tasks (ordering/filters to be specified in 要件定義) |
| **Complete task** | Mark a task as completed |
| **Delete task** | Remove a task permanently |
| **Persistence** | Tasks survive process restart via SQLite |

### Out of scope (unless later approved via change-log)

- Multi-user auth / accounts
- Sharing, collaboration, or real-time sync
- Mobile / native clients
- Cloud-hosted DB or multi-instance deployment
- Recurring tasks, tags, projects, or reminders
- UI beyond what is needed to exercise the API (API-first unless REQ says otherwise)

### Success looks like

A FastAPI service backed by SQLite that supports add / list / complete / delete with durable storage, verified by pytest + ruff + mypy, accepted by the customer through UAT.

## 2. Stack & machine verification

| Layer | Choice |
|---|---|
| API | FastAPI |
| Persistence | SQLite |
| Unit / integration tests | pytest |
| Lint | ruff |
| Types | mypy |

Machine verification config: `.sdlc/dod.json`  
Check runner: `omi-sdlc-machine-verification` scripts

## 3. Stakeholders & gate approvers

All gate roles and the customer are held by the **same person** (kickoff confirmation 2026-08-13).

| Role | Name | Gates |
|---|---|---|
| PM | Project Owner (self) | G1, G2 (scope), G4 (release readiness), 納品承認 |
| BrSE | Project Owner (self) | G1, G2, 納品承認 |
| TL | Project Owner (self) | G2, G3, G4 |
| QA | Project Owner (self) | G3 (UT quality), G4, UAT review |
| Customer | Project Owner (self) | G1 customer review, UAT・納品承認 |

> Agent never self-approves a gate. Approvals are recorded verbatim by the human above.

## 4. Review calendar

| Gate | Timing |
|---|---|
| G1–G4 | On-demand when the gate package is ready (same session / same day as requested) |
| UAT・納品 | After G4; customer acceptance by the Project Owner |

No external calendar dependency; the Project Owner is the sole reviewer.

## 5. Inputs for 要件定義

| Source | Status |
|---|---|
| This charter (scope + stack) | primary |
| Existing product docs / RFP | none |
| Issue tracker tickets | none yet |
| Existing codebase | greenfield (skills only; no app code yet) |

## 6. Traceability & delivery

- ID scheme: `REQ` / `NFR` / `DSN` / `ADR` / `TSK` / `UT` / `IT` / `ST` / `UAT` / `DEF` per `WORKFLOW.md`
- RTM: `docs/sdlc/01-requirements/traceability.md` (single source of truth for links)
- DoD contract: `docs/sdlc/00-kickoff/dod.md`
- Live state: `docs/sdlc/state.md`

## 7. Open kickoff notes

- Display name for the Project Owner is recorded as "Project Owner (self)" — replace with a preferred name if desired; does not block Phase 01.
- Exact task fields (title only vs title+description+due date), list sorting, and soft-delete vs hard-delete are **not** decided here; they become REQ items or `OQ-###` in 要件定義.
