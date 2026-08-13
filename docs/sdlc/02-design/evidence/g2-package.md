# G2 Gate Package — 基本・詳細設計

- **Prepared**: 2026-08-13 · commit n/a (repository not initialised) · no MR/PR yet
- **Requested approvers**: TL (lead), BrSE (lead); PM (scope), QA (test strategy)
- **Recommendation**: ready for approval
- **DoD**: 10/10 ✅ · Blockers 0 · Open questions 0

## 1. What was designed (customer language)

- HTTP JSON API for create / list / complete / delete of tasks (title only)
- Tasks stored in a local SQLite file (`data/tasks.db`, overridable) so restart and file backup/restore work
- Clear error responses (422 / 404 / sanitized 500); no login
- Performance approach for the agreed local ≤ 1,000-task target (index + measurement plan)

**Out of scope** (unchanged): auth, sharing, mobile, cloud DB, extra fields, end-user UI.

## 2. DoD result — 10/10 ✅

| DoD item | Result | Evidence |
|---|---|---|
| Every REQ/NFR has ≥1 DSN in RTM | ✅ 10/0 gaps | evidence/traceability.md |
| Every DSN cites REQ/NFR | ✅ DSN-001..013 | basic-design.md; detailed-design.md |
| NFR mechanism + measurement | ✅ | DSN-012, DSN-007/008, DSN-006/013 |
| API / data / error design complete | ✅ | DSN-001..006, 008..010 |
| Schema + rollback | ✅ | DSN-008; ADR-004 |
| ADRs for non-obvious decisions | ✅ ADR-001..004 | docs/sdlc/02-design/adr/ |
| FastAPI conventions / ADR deviations | ✅ | ADR-001..004 |
| Test seams | ✅ incl. DSN-011 | detailed-design.md |
| No placeholders | ✅ 0 findings | evidence/artifact-consistency.json |
| dod.json design check | ✅ | evidence/machine-verification.json |

## 3. Traceability

REQ-001..007 and NFR-001..003 → DSN-001..013, 0 gaps (all items checked).  
Tasks / Unit / Integration remain `—` until Phase 03/04.

## 4. ADRs (decide these first)

| ADR | Decision |
|---|---|
| ADR-001 | SQLAlchemy 2.0 **sync** Session + SQLite (not raw SQL, not async) |
| ADR-002 | Integer AUTOINCREMENT ids (not UUID) |
| ADR-003 | Default DB file `data/tasks.db`; override `TASKS_DATABASE_PATH` |
| ADR-004 | Schema via `create_all` on startup; rollback = replace/delete DB file (no Alembic in v1) |

## 5. Deviations from approved requirements

None. No new requirements invented; RTM Design column filled only.

## 6. Risks and technical debt

| Item | Severity | Mitigation / when paid back |
|---|---|---|
| No Alembic | low for v1 | New ADR + migrations before any breaking schema change after data exists |
| Sync SQLAlchemy | low | Revisit only if concurrency scope expands |
| Absolute paths may appear in server logs | low | Allowed; API bodies must not (DSN-013) |

## 7. Open questions for approvers

| # | Question | Needs | Blocking? |
|---|---|---|---|
| — | None | — | — |

## 8. Deferred DoD items

| Item | Deferred by | Date | Condition to close |
|---|---|---|---|
| — | None | — | — |

## 9. What approval means

Approving G2 confirms the basic/detailed design and ADRs are sufficient to implement without guessing, match G1 scope, and that Phase 03 製造＋単体テスト may begin.

**Agent does not approve.** Awaiting human decision from TL · BrSE (+ PM / QA as reviewers).
