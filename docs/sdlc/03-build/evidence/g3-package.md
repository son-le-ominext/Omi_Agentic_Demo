# G3 Gate Package — 製造＋単体テスト

- **Prepared**: 2026-08-13 · commit n/a (repository not initialised) · no MR/PR yet
- **Requested approvers**: TL (lead), QA (unit test quality)
- **Recommendation**: ready for approval
- **DoD**: 10/10 ✅ · Blockers 0 · Open questions 0

## 1. What was built

- FastAPI app under `app/` with create / list / complete / delete task APIs
- SQLAlchemy 2.0 + SQLite (`data/tasks.db`, override `TASKS_DATABASE_PATH`)
- Layered router → service → repository; DI `get_db` override for tests
- 20 unit tests (UT-001..020) with **94%** coverage on `app`

## 2. DoD result — 10/10 ✅

| DoD item | Result | Evidence |
|---|---|---|
| DSN→TSK→UT traceability | ✅ 10 RTM rows, 0 gaps | evidence/traceability.md |
| All unit tests pass | ✅ 20/20 | evidence/machine-verification.md |
| Lint + types | ✅ ruff / mypy | evidence/machine-verification.md |
| Coverage ≥ 80% | ✅ 94.02% | pytest-cov via run_checks |
| IDs anchored in code | ✅ | evidence/traceability.json |
| No skipped tests | ✅ | pytest |
| Deviations | ✅ none | §4 |
| Fresh SQLite schema | ✅ UT-017 | tests/test_api.py |
| No secrets/debug leaks | ✅ | DSN-013 / UT-020 |
| Plans match repo | ✅ | task-plan.md; unit-test-plan.md |

## 3. Traceability

REQ-001..007 → DSN → TSK-001..004 → UT-001..020; NFR-001..003 → TSK-001/003/004.  
Integration/System column remains `—` until Phase 04.

## 4. Deviations from the approved design

| ID | Change | Why | Impact |
|---|---|---|---|
| — | None | — | — |

## 5. Risks and technical debt

| Item | Severity | Mitigation / when paid back |
|---|---|---|
| Module-level engine created at import | low | Acceptable for v1; tests override `get_db` |
| NFR-001 p95 not measured in unit tests | low (by design) | Measure in Phase 04 ST |
| Starlette TestClient deprecation warning (httpx2) | low | Upgrade when FastAPI pins httpx2 |

## 6. Open questions for approvers

| # | Question | Needs | Blocking? |
|---|---|---|---|
| — | None | — | — |

## 7. Deferred DoD items

| Item | Deferred by | Date | Condition to close |
|---|---|---|---|
| — | None | — | — |

## 8. What approval means

Approving G3 confirms the implementation and unit tests match the approved design, and that 結合・総合テスト (Phase 04) may begin.

**Agent does not approve.** Awaiting human decision from TL (+ QA).
