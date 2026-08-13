---
name: omi-sdlc-integration-test
description: >-
  Runs the 結合・総合テスト (integration and system test) phase of the Omi Agentic SDLC: designs and
  executes IT integration cases across components and ST system cases against requirements and NFR
  targets, manages DEF defects to closure, verifies every REQ/NFR is covered by an executed test,
  and prepares the G4 gate package. Use when running integration or system tests under the Omi
  Agentic SDLC, or when the user mentions 結合テスト, 総合テスト, IT/ST/DEF IDs, or G4.
disable-model-invocation: true
---

# 結合・総合テスト — Integration & System Test (→ G4)

Project-agnostic: assumes no particular test runner, e2e tool, or load-test tool. Resolve
the stack and its commands through the `project-detect` skill (or
`.cursor/scripts/detect-stack.sh`), and let the target repo's own conventions win over any
template here.

Unit tests proved each part. This phase proves the parts work together and that the whole system
meets the requirements — including the NFR numbers, which no unit test can confirm.

## Inputs

G3-approved code and its unit tests, `basic-design.md` (flows and contracts), `requirements.md`
(REQ/NFR with acceptance criteria), the RTM.

## Outputs

| Artifact | Contains |
|---|---|
| `docs/sdlc/04-integration-test/test-plan.md` | scope, environment, data, entry/exit criteria |
| `docs/sdlc/04-integration-test/test-cases.md` | `IT-###` and `ST-###` with expected results |
| `docs/sdlc/04-integration-test/defects.md` | `DEF-###` with severity, cause, fix, retest |
| Automated tests | tagged `IT-###` / `ST-###` |
| `docs/sdlc/01-requirements/traceability.md` | Integration/System column filled |

## 結合テスト vs 総合テスト

| | 結合テスト (IT) | 総合テスト (ST) |
|---|---|---|
| Proves | components agree with each other | the system meets the requirement |
| Traces to | `DSN-###` | `REQ-###` / `NFR-###` |
| Scope | API ↔ DB, service ↔ service, external interfaces, transactions | end-to-end business flows, NFR measurement, operations |
| Typical cases | contract mismatch, transaction rollback, timeout and retry, message ordering | full user journey, load and p95, failover, backup/restore, permissions, batch windows |

Every NFR is verified here or it is not verified at all.

## The loop in this phase

**分析** — Map DSN → IT and REQ/NFR → ST. List uncovered items, unexecuted cases, and every open
defect with its state. Confirm the environment and test data are actually usable before planning.

**計画** — Take one flow or one NFR target. Name the `IT`/`ST` cases and the defects you will retest.

**生成** — Automate what will be run more than once; script the setup for what cannot be automated.
Record results with evidence (log, response, measurement, screenshot), never a bare "OK".

**機械検証** —

```bash
S=.cursor/skills/omi-sdlc-machine-verification/scripts
[ -d "$S" ] || S=~/.cursor/skills/omi-sdlc-machine-verification/scripts
python3 $S/run_checks.py         --phase 04-integration-test --root .
python3 $S/check_artifacts.py    --phase 04-integration-test --root .
python3 $S/check_traceability.py --phase 04-integration-test --root .
```

Add the integration, e2e, and load commands to `.sdlc/dod.json` under `04-integration-test`. A
suite that "was run manually last week" is not evidence — if it cannot be re-run by command, it must
carry a dated result artifact in `evidence/`.

## Test case template

```markdown
### IT-004 Login writes an audit record in the same transaction
- **Covers**: DSN-004, DSN-009
- **Precondition**: active user `u1`; audit table empty
- **Steps**: POST /api/v1/auth/login with correct credentials
- **Expected**: 200 with token; exactly one audit row with `event=login_success`; rollback of the
  audit insert also rolls back the session insert
- **Automated**: `tests/integration/test_auth_flow.py::test_login_audit_IT_004`
- **Result**: ✅ 2026-08-12 · evidence/it-run-2026-08-12.log
```

```markdown
### ST-009 Login latency under load (NFR-001)
- **Covers**: NFR-001
- **Environment**: staging, production-like data volume (500k users)
- **Method**: k6, 100 VU for 10 minutes against POST /api/v1/auth/login
- **Expected**: p95 ≤ 300ms, error rate 0%
- **Result**: ✅ p95 268ms, errors 0 · evidence/st-009-k6-2026-08-12.json
```

NFR results record the measured number, not a verdict alone.

## Defect template

```markdown
### DEF-002 Lockout counter not reset after a successful login
- **Violates**: REQ-002 · found by IT-007 · 2026-08-12
- **Severity**: high (blocks G4)
- **Cause**: reset path missing in `lockout.py` — TSK-011 implemented only the increment
- **Fix**: commit `e5f6a7b`, UT-022 added to cover the reset
- **Retest**: IT-007 ✅ 2026-08-13 · regression suite ✅ 214/214
- **Status**: closed
```

Severity drives the gate: `critical`/`high` must be closed before G4; `medium`/`low` may be deferred
only with a named approver, a date, and a recorded condition.

Every defect fix adds or updates a test that would have caught it. A fix with no new test is not a
fix.

## Rules

1. **Coverage is per requirement, not per feature.** Every REQ needs an executed ST; every NFR needs
   a measured ST; every DSN interaction needs an IT.
2. **Test the seams, not the units again.** If a case passes with all collaborators mocked, it
   belongs in 単体テスト.
3. **Realistic data and volume.** NFR results from a 10-row database are not results.
4. **A test run without evidence did not happen.** Store the log, the measurement, or the report in
   `evidence/`.
5. **No fixing the test to match the behaviour.** If the behaviour is wrong, it is a `DEF`. If the
   requirement is wrong, it is a change entry plus re-approval — never an edited expectation.
6. **Re-run the full regression after every fix.** All items, not the failed case alone.
7. **Environment differences are risks.** Record every way the test environment differs from
   production, and carry it into the G4 risk table.
8. **Flaky is failing.** Find the cause (timing, ordering, shared state) — never add a retry to make
   a suite green.

## Default DoD (G4)

- [ ] Every REQ has ≥1 executed ST; every NFR has a measured ST (`check_traceability.py`, 0 gaps)
- [ ] Every in-scope DSN interaction has ≥1 executed IT
- [ ] All IT/ST cases executed, all items, results recorded with evidence
- [ ] All critical and high defects closed and retested
- [ ] Deferred medium/low defects each have a named approver, date, and condition
- [ ] Full regression suite green after the last fix
- [ ] NFR measurements meet their targets, with the numbers recorded
- [ ] Operational scenarios verified where in scope: backup/restore, failover, batch window,
      monitoring and alerting
- [ ] Test environment deviations from production documented as risks
- [ ] No unresolved placeholders in the test plan or cases

## Gate handoff (G4)

Lead approvers QA・TL, with PM deciding release readiness. Use the
`omi-sdlc-approval-gate` skill.

Lead the package with the defect summary by severity, the NFR measurements against targets, and the
residual risk list — G4 is a release-risk decision, and those three tables are the decision.

## Anti-patterns

- Re-running unit tests with a database attached and calling it 結合テスト.
- Measuring an NFR on a laptop and reporting it as a system test result.
- Closing a defect without a regression test.
- Deferring a high-severity defect to UAT to protect the schedule.
- Executing only the cases that were automated and leaving the rest "verified by inspection".
- Loosening an expected result because the actual result looked reasonable.
