---
name: omi-sdlc-uat-delivery
description: >-
  Runs the UAT・納品 (user acceptance test and delivery) phase of the Omi Agentic SDLC: prepares UAT
  scenarios in the customer's language, supports execution and feedback triage, produces release
  notes, handover and operations documentation, and assembles the 納品承認 delivery acceptance
  package. Use when running UAT or preparing delivery under the Omi Agentic SDLC, or when the user
  mentions UAT, 受入テスト, 納品, handover, or release notes.
disable-model-invocation: true
---

# UAT・納品 — UAT & Delivery (→ 納品承認)

Project-agnostic: assumes no particular stack, deployment tooling, or git host. Resolve
those through the `project-detect` skill (or `.cursor/scripts/detect-stack.sh`), and let
the target repo's own conventions win over any template here.

The customer confirms the system does what they asked for, then takes delivery. お客様の確認プロセスは
従来どおりです — the customer's process is unchanged; only the evidence behind it is stronger.

## Inputs

G4-approved system, `requirements.md` and its acceptance criteria, ST results and NFR measurements,
the defect list, the charter's delivery scope.

## Outputs

| Artifact | Contains |
|---|---|
| `docs/sdlc/05-uat-delivery/uat-plan.md` | `UAT-###` scenarios, schedule, participants, environment |
| `docs/sdlc/05-uat-delivery/uat-results.md` | executed results, feedback, dispositions |
| `docs/sdlc/05-uat-delivery/release-notes.md` | what changed, in the customer's language |
| `docs/sdlc/05-uat-delivery/handover.md` | operations, runbook, known issues, support |
| `docs/sdlc/01-requirements/traceability.md` | UAT column filled for every REQ |

## The loop in this phase

**分析** — Map every REQ to a UAT scenario in business terms. Confirm the environment, accounts, and
data the customer will actually use. List anything not ready for the customer to touch.

**計画** — Prepare the scenarios and data for the next UAT session; plan the triage of open feedback.

**生成** — Write scenarios the customer can run without a developer, then the delivery documents.

**機械検証** —

```bash
S=.cursor/skills/omi-sdlc-machine-verification/scripts
[ -d "$S" ] || S=~/.cursor/skills/omi-sdlc-machine-verification/scripts
python3 $S/run_checks.py         --phase 05-uat-delivery --root .
python3 $S/check_artifacts.py    --phase 05-uat-delivery --root .
python3 $S/check_traceability.py --phase 05-uat-delivery --root .
```

The full regression suite must be green on the exact build being delivered. Record the commit SHA or
tag in the acceptance package — evidence from a different build is not evidence.

## UAT scenario template

Written for the customer: their vocabulary, their data, no internal IDs in the steps.

```markdown
### UAT-001 ログイン（Log in to the system）
- **Verifies**: REQ-001
- **Who runs it**: 営業担当 (sales user)
- **Precondition**: account `sales-demo@example.co.jp` exists; test data set A loaded
- **Steps**:
  1. Open the login screen.
  2. Enter the email and password provided.
  3. Select ログイン.
- **Expected**: the dashboard opens and the user's name appears at the top right.
- **Result**: ✅ 2026-08-18 · run by 田中様 · comment: "問題なし"
```

Traceability requirement: every active REQ has at least one `UAT-###`. NFRs are normally confirmed by
the ST measurements reported to the customer, not by a customer-run scenario.

## Triaging UAT feedback

Every item gets a disposition and a record. This is where scope disputes are settled, so be precise
about which bucket each item is in.

| Disposition | Meaning | Action |
|---|---|---|
| **defect** | violates an approved REQ | `DEF-###`, fix, retest, re-run regression |
| **change request** | works as approved, customer wants different | PM decides scope/schedule/cost; `change-log.md`; never absorbed silently |
| **clarification** | behaviour is correct, expectation differed | document the answer; consider a doc fix |
| **out of scope** | not in the approved requirements | record with the reason, PM confirms with the customer |

Never reclassify a change request as a defect to keep the customer comfortable, and never dismiss a
defect as a change request to protect the schedule. Both distort the record the PM needs.

## Release notes template

```markdown
# Release Notes — v1.2.0 (2026-08-20)
## 追加機能 (New)
- ログイン時のアカウントロック機能 (REQ-002): 5回連続で失敗するとアカウントを一時的にロックします。
## 変更 (Changed)
## 既知の問題 (Known issues)
- <issue> — workaround, and when it will be addressed
## 移行手順 (Migration)
- database migration `20260812_add_lockout`; expected downtime: none
```

## Handover contents

- Deployment procedure and rollback, verified by running it
- Configuration and environment variables, with which are secret and where they live
- Operations runbook: monitoring, alerts, log locations, routine jobs and their windows
- Backup and restore procedure, with the restore actually tested
- Known issues and deferred items, each with its approver and date
- Support and escalation path, contacts, hours
- Where the requirements, design, and test evidence live

## Rules

1. **Deliver the build that was tested.** Record the commit SHA or tag; re-verify if anything
   changes after acceptance testing.
2. **Scenarios in the customer's language**, runnable without a developer present.
3. **Nothing is closed by inference.** Every UAT item has a customer-recorded result.
4. **A defect found in UAT re-runs the regression**, not just its own scenario.
5. **The customer's process is unchanged.** Fit the framework to their review and acceptance
   procedure, not the reverse.
6. **Deferred items are written down** with severity, workaround, owner, and target date, and
   acknowledged at acceptance — never left as a verbal understanding.
7. **Handover is tested, not described.** Deploy, roll back, and restore at least once from the
   written procedure before claiming it works.

## Default DoD (納品承認)

- [ ] Every active REQ has ≥1 executed UAT scenario with a customer-recorded result
      (`check_traceability.py`, 0 gaps)
- [ ] All UAT feedback triaged, with a disposition per item
- [ ] All defects from UAT closed and retested, or deferred with a named approver and date
- [ ] Full regression suite green on the delivered build (`run_checks.py`)
- [ ] NFR measurements reported to the customer
- [ ] Release notes complete and in the customer's language
- [ ] Handover documentation complete, with deployment, rollback, and restore each executed once
- [ ] Deliverable list matches the charter, item by item
- [ ] Known issues and deferred items acknowledged in writing
- [ ] No unresolved placeholders in any delivery document

## Delivery acceptance (納品承認)

Approvers PM・BrSE plus the customer, with TL and QA reviewing. Use the
`omi-sdlc-approval-gate` skill, and record the acceptance in
`docs/sdlc/05-uat-delivery/evidence/delivery-acceptance.md`.

The package should let the customer confirm three things without reading the internals: every
requirement they asked for was delivered and tested, what is known to be imperfect, and how the
system is operated from here.

Close out by recording the final state in `docs/sdlc/state.md` and archiving the evidence with the
delivery — the traceability chain from REQ to UAT is part of what is delivered.

## Anti-patterns

- UAT scenarios written in developer language with internal IDs in the steps.
- Letting the customer test on a stale build.
- Accepting "だいたい大丈夫です" as a recorded result.
- Absorbing change requests as defects to avoid a scope conversation.
- Writing the handover document from the design instead of from a performed deployment.
- Delivering with an unacknowledged known issue.
