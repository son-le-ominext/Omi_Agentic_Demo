---
name: omi-sdlc-build
description: >-
  Runs the 製造＋単体テスト (implementation and unit test) phase of the Omi Agentic SDLC: breaks the
  approved design into TSK tasks, implements them following the project's conventions, writes UT
  unit tests tagged with traceability IDs, drives tests/lint/typecheck/coverage to green, and
  prepares the G3 gate package. Use when implementing under the Omi Agentic SDLC, or when the user
  mentions 製造, 単体テスト, build phase, TSK/UT IDs, or G3.
disable-model-invocation: true
---

# 製造＋単体テスト — Implementation & Unit Test (→ G3)

Project-agnostic: assumes no particular language, test runner, or linter. Resolve the
stack and its commands through the `project-detect` skill (or
`.cursor/scripts/detect-stack.sh`), and let the target repo's own conventions win over any
template here.

Implement the approved design and prove each piece works, in the same phase. Unit tests are not a
follow-up task; a task is not done until its tests pass.

## Inputs

G2-approved `basic-design.md`, `detailed-design.md`, ADRs, the RTM, and the existing codebase.

## Outputs

| Artifact | Contains |
|---|---|
| Source code | tagged with `TSK-###` (and the `DSN-###` it implements) |
| Tests | tagged with `UT-###` in the test name or a comment |
| `docs/sdlc/03-build/task-plan.md` | `TSK-###` → DSN, files, status |
| `docs/sdlc/03-build/unit-test-plan.md` | `UT-###` → TSK, case, type |
| `docs/sdlc/01-requirements/traceability.md` | Tasks and Unit columns filled |

## The loop in this phase

**分析** — Read the design and the code it lands in. List the tasks not yet done, the tests not yet
written, and every failure from the last iteration with its cause.

**計画** — Take one `TSK-###` or a small coherent group. State the files, the tests, and the DoD
items the iteration closes. Small enough that one failing check points at one cause.

**生成** — Implement, then test, then update `task-plan.md`, `unit-test-plan.md`, and the RTM in the
same iteration.

**機械検証** —

```bash
S=.cursor/skills/omi-sdlc-machine-verification/scripts
[ -d "$S" ] || S=~/.cursor/skills/omi-sdlc-machine-verification/scripts
python3 $S/run_checks.py         --phase 03-build --root .
python3 $S/check_artifacts.py    --phase 03-build --root .
python3 $S/check_traceability.py --phase 03-build --root .
```

Run the full set, not just the tests you touched. Regressions in untouched code are the reason the
check is all-item.

## Task and test tagging

Traceability is machine-checked, so the IDs must be in the source, not only in the documents.
`check_traceability.py` reports `not_anchored_in_code` when a `TSK`/`UT` exists only in docs.

```python
# TSK-007 — implements DSN-004 (login endpoint)
async def login(payload: LoginRequest, db: DbSession) -> LoginResponse:
    ...
```

```python
async def test_valid_credentials_return_token_UT_018():  # UT-018 → TSK-007
    ...
```

Any comment or name form works as long as the ID appears verbatim: `TSK-007`, `TSK_007`,
`UT-018`, `..._UT_018`. Match whatever the repo already does.

## Task plan template

```markdown
| Task | Design | Files | Unit tests | Status |
|---|---|---|---|---|
| TSK-007 | DSN-004 | src/auth/login.py | UT-018, UT-019, UT-020 | done |
| TSK-011 | DSN-005 | src/auth/lockout.py | UT-021 | in progress |
```

## Unit test plan template

```markdown
| Test | Task | Case | Type |
|---|---|---|---|
| UT-018 | TSK-007 | valid credentials return a token | happy path |
| UT-019 | TSK-007 | wrong password returns 401 without leaking existence | error |
| UT-020 | TSK-007 | empty password returns 422 | boundary |
| UT-021 | TSK-011 | 5th failure within 5 minutes locks the account | boundary |
```

Every `TSK` needs at least one happy path, one error path, and one boundary case unless the
design makes a category impossible — then say so in the plan.

For test structure, naming, and isolation, use the project's existing test conventions; if the
project has none, the `test-authoring` skill covers case design, `code-conventions` derives the
conventions for the detected language, and `stack-expert` covers the framework's test seams and
fixture patterns.

## Implementation rules

1. **The design is the contract.** Implement DSN as approved. A necessary deviation is recorded in
   the gate package's deviation table and in `docs/sdlc/change-log.md`, and needs the TL — it is not
   a silent code decision.
2. **The repo's conventions win** over any template. Match the layering, naming, error handling, and
   test style already in use.
3. **Never weaken a check to go green.** No skipped tests, no lowered coverage threshold, no
   loosened assertion, no `# type: ignore` to silence a real error. Fix the code or escalate.
4. **A task is done when its tests pass**, not when the code compiles.
5. **Tests assert behaviour from the acceptance criteria**, not the implementation's internals.
   A test that only restates the code catches nothing.
6. **Commit per task** with conventional commits referencing the IDs and the issue:
   `feat(TSK-007): login endpoint with lockout counter (#128)`.
7. **Leave the RTM current every iteration.** Batch updates get lost, and G3 then fails on
   traceability after the work is finished.
8. **Record technical debt as you take it on**, with the reason and the payback condition, for the
   gate package's risk table.

## Default DoD (G3)

- [ ] Every DSN in scope has ≥1 TSK, every TSK has ≥1 UT (`check_traceability.py`, 0 gaps)
- [ ] All unit tests pass, all items (`run_checks.py`)
- [ ] Lint, format, and type checks pass with zero errors
- [ ] Coverage meets the project threshold on changed files
- [ ] Every TSK/UT is anchored in code or tests, not only in docs
- [ ] No skipped, disabled, or commented-out tests without a recorded reason
- [ ] Deviations from the approved design are listed with justification
- [ ] Migrations run forward and roll back cleanly on a copy of realistic data
- [ ] No secrets, credentials, or debug output added
- [ ] Task plan and unit test plan match what is actually in the repo

## Gate handoff (G3)

Lead approver TL, with QA reviewing unit test quality. Use the
`omi-sdlc-approval-gate` skill.

Lead the package with the deviation table and the technical debt table — a TL approving G3 is
mainly deciding whether the deviations and the debt are acceptable, since the machine already
confirmed the tests.

## Anti-patterns

- Writing all the code, then all the tests, then discovering the design was wrong.
- Tests that mirror the implementation line by line and pass no matter what the behaviour is.
- Running a filtered subset of the suite and calling the DoD met.
- Marking a coverage gap acceptable without the TL.
- Refactoring outside the current TSK "while in there" — it hides the cause of a failing check.
- Fixing a flaky test with a retry instead of finding the race.
