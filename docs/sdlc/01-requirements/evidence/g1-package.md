# G1 Gate Package — 要件定義

- **Prepared**: 2026-08-13 · commit n/a (repository not initialised) · no MR/PR yet
- **Requested approvers**: PM (lead), BrSE (lead); customer review; TL (feasibility), QA (testability) as reviewers
- **Recommendation**: ready for approval
- **DoD**: 8/8 ✅ · Blockers 0 · Open questions 0 blocking

## 1. What was specified (customer language)

In scope for this delivery:

- Create a to-do with a **title**
- List all to-dos, oldest first
- Mark a to-do complete (stays on the list)
- Delete a to-do permanently
- Keep to-dos after the app restarts (SQLite file on disk)

**Out of scope** (unchanged from charter — do not expect these in design/build):

- Accounts / login / multi-user
- Sharing, sync, mobile apps, cloud database
- Extra fields (description, due date), filters, tags, reminders
- End-user UI beyond what is needed to exercise the API

## 2. DoD result — 8/8 ✅

| DoD item | Result | Evidence |
|---|---|---|
| Every REQ/NFR atomic, testable, acceptance criteria | ✅ 0 gaps; REQ=7 NFR=3 | evidence/artifact-consistency.md; evidence/machine-verification.md |
| Every REQ/NFR has a source reference | ✅ 10/10 | docs/sdlc/01-requirements/requirements.md |
| All NFR categories addressed or not-required | ✅ table complete | requirements.md § NFR categories |
| Every REQ/NFR has RTM row + UAT placeholder | ✅ 10 rows, 0 gaps | evidence/traceability.md |
| No contradictions | ✅ reviewed | requirements.md § Consistency review |
| Open questions answered / deferred | ✅ OQ-001..003 closed | open-questions.md |
| Scope matches charter | ✅ no scope change | requirements.md § Scope delta |
| No unresolved placeholders | ✅ 0 findings | evidence/artifact-consistency.json |

## 3. Traceability

| ID | Title | UAT placeholder |
|---|---|---|
| REQ-001 | Create a task with a title | UAT-001 |
| REQ-002 | Reject invalid titles on create | UAT-002 |
| REQ-003 | List all tasks in creation order | UAT-003 |
| REQ-004 | Complete a task | UAT-004 |
| REQ-005 | Delete a task permanently | UAT-005 |
| REQ-006 | Unknown task id returns not found | UAT-006 |
| REQ-007 | Tasks persist across process restart | UAT-007 |
| NFR-001 | Local single-user response time | — (ST in later phase) |
| NFR-002 | SQLite durability for restart | — (ST in later phase) |
| NFR-003 | Error clarity without auth surface | — (ST/IT in later phase) |

Design / Tasks / Unit / Integration columns intentionally `—` until Phase 02+.

## 4. Deviations from the approved design

None — no prior approved design. Requirements are the first baseline.

## 5. Risks and technical debt

| Item | Severity | Mitigation / when it is paid back |
|---|---|---|
| Performance NFR is local single-user only | low | Revisit if multi-user ever enters scope via change-log |
| No auth by design | medium (if exposed beyond localhost) | Charter out-of-scope; keep deployment local / trusted network |
| Git repository not initialised | low | Initialise before G2 evidence commits if desired |

## 6. Open questions for approvers

| # | Question | Needs | Blocking? |
|---|---|---|---|
| — | None | — | — |

Charter ambiguities (fields / sort / delete semantics) were closed as OQ-001..003 in open-questions.md.

## 7. Deferred DoD items

| Item | Deferred by | Date | Condition to close |
|---|---|---|---|
| — | None | — | — |

## 8. What approval means

Approving G1 confirms:

1. The REQ/NFR set and RTM match customer intent and charter scope.
2. Closed resolutions for title-only, creation-order listing, and hard delete are accepted.
3. Phase 02 基本・詳細設計 may begin.

**Agent does not approve.** Awaiting human decision from PM · BrSE (+ customer).
