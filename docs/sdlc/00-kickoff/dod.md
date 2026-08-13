# Definition of Done — To-Do List App

Resolved at kickoff 2026-08-13. This is the contract the AI loop iterates against.
Each item is checkable by a command, a generated report, or a named human's approval.

Toolchain: **pytest**, **ruff**, **mypy** (see `.sdlc/dod.json`).

---

## 01-requirements (G1)

- [ ] Every REQ/NFR is atomic, testable, and has acceptance criteria (`check_artifacts.py`)
- [ ] Every REQ/NFR has a source reference (charter, interview, or ticket)
- [ ] All NFR categories are addressed or explicitly marked not required
- [ ] Every REQ/NFR has an RTM row with a UAT placeholder (`check_traceability.py`, 0 gaps)
- [ ] No contradictions between requirements — cross-checked and listed as reviewed
- [ ] Open questions are answered, or deferred in writing by the PM with impact noted
- [ ] Scope matches the charter; anything new is flagged as a scope change for the PM
- [ ] No unresolved placeholders in any artifact (`check_artifacts.py`)

**Approvers**: PM・BrSE (+ customer review). TL feasibility / QA testability as reviewers.

---

## 02-design (G2)

- [ ] Every REQ/NFR has ≥1 DSN in the RTM (`check_traceability.py`, 0 gaps)
- [ ] Every DSN cites the REQ/NFR it covers
- [ ] Every NFR has a stated mechanism and a measurement plan
- [ ] API contracts, data model, and error design are complete for in-scope flows (FastAPI + SQLite)
- [ ] Schema / persistence change and rollback are specified (SQLite DDL or migration approach)
- [ ] Non-obvious decisions have ADRs (e.g. ORM vs raw SQL, ID strategy)
- [ ] Design conforms to FastAPI project conventions; deviations recorded as ADRs
- [ ] Test seams identified for every DSN (e.g. DB session override for pytest)
- [ ] No unresolved placeholders (`check_artifacts.py`)
- [ ] Contract/schema checks pass where configured in `.sdlc/dod.json`

**Approvers**: TL・BrSE (+ PM on scope, QA on test strategy).

---

## 03-build (G3)

- [ ] Every DSN in scope has ≥1 TSK; every TSK has ≥1 UT (`check_traceability.py`, 0 gaps)
- [ ] All unit tests pass, all items (`pytest` via `run_checks.py`)
- [ ] Lint and type checks pass with zero errors (`ruff check`, `mypy`)
- [ ] Coverage meets the project threshold on changed files (configured in `.sdlc/dod.json`)
- [ ] Every TSK/UT is anchored in code or tests, not only in docs
- [ ] No skipped, disabled, or commented-out tests without a recorded reason
- [ ] Deviations from the approved design are listed with justification
- [ ] DB schema applies cleanly on a fresh SQLite file (and rollback path documented)
- [ ] No secrets, credentials, or debug output added
- [ ] Task plan and unit test plan match what is actually in the repo

**Approvers**: TL (+ QA on unit test quality).

---

## 04-integration-test (G4)

- [ ] Every REQ has ≥1 executed ST; every NFR has a measured ST (`check_traceability.py`, 0 gaps)
- [ ] Every in-scope DSN interaction has ≥1 executed IT (API ↔ SQLite)
- [ ] All IT/ST cases executed, all items, results recorded with evidence
- [ ] All critical and high defects closed and retested
- [ ] Deferred medium/low defects each have a named approver, date, and condition
- [ ] Full regression suite green after the last fix (`pytest`)
- [ ] NFR measurements meet their targets, with the numbers recorded
- [ ] Operational scenarios in scope verified (e.g. restart persistence / backup-restore of SQLite file)
- [ ] Test environment deviations from production documented as risks
- [ ] No unresolved placeholders in the test plan or cases

**Approvers**: QA・TL (+ PM on release readiness).

---

## 05-uat-delivery (納品承認)

- [ ] Every active REQ has ≥1 executed UAT scenario with a customer-recorded result (`check_traceability.py`, 0 gaps)
- [ ] All UAT feedback triaged, with a disposition per item
- [ ] All defects from UAT closed and retested, or deferred with a named approver and date
- [ ] Full regression suite green on the delivered build (`run_checks.py`)
- [ ] NFR measurements reported to the customer
- [ ] Release notes complete and in the customer's language
- [ ] Handover documentation complete; deployment / start procedure and SQLite data location documented; restore executed once if in scope
- [ ] Deliverable list matches the charter, item by item
- [ ] Known issues and deferred items acknowledged in writing
- [ ] No unresolved placeholders in any delivery document

**Approvers**: PM・BrSE + customer (Project Owner holds all three).
