---
name: omi-sdlc-approval-gate
description: >-
  Prepares and records a 人の承認ゲート (human approval gate) for the Omi Agentic SDLC — G1
  (要件定義), G2 (基本・詳細設計), G3 (製造＋単体テスト), G4 (結合・総合テスト), and 納品承認 — with a gate
  package, per-role review focus for PM・BrSE・TL・QA, and an approval record. Use when a phase
  DoD is met, when assembling or recording a gate decision, or when the user mentions G1/G2/G3/G4,
  承認ゲート, gate review, or gate rejection.
disable-model-invocation: true
---

# 人の承認ゲート — Human Approval Gate

Project-agnostic: assumes no particular git host or issue tracker. Resolve those through
the `project-detect` skill (or `.cursor/scripts/detect-stack.sh`), and let the target
repo's own review conventions win over any template here.

お客様との従来レビューと同じタイミングで、PM・BrSE・TL・QAが成果物を承認します。お客様の確認プロセスは
従来どおりです。

Humans approve at the same points the customer already reviews. The customer's own review process
does not change — the framework changes how the deliverable was produced, not when they see it.

## The agent's role, precisely

The agent **prepares** the package and **records** the decision. It never decides.

Forbidden, without exception:

- Marking a gate approved because the DoD passed. DoD readiness is a precondition, not approval.
- Approving on an absent reviewer's behalf, or inferring approval from silence.
- Starting the next phase while a gate is `GATE_PENDING`.
- Writing an approval record for a decision that was not actually given by a named person.

When the DoD passes, output the gate package, state that it is awaiting a human decision, and
stop.

## Gate map

| Gate | Exits | Lead approvers | Also reviews |
|---|---|---|---|
| **G1** | 要件定義 | PM・BrSE | TL (feasibility), QA (testability) |
| **G2** | 基本・詳細設計 | TL・BrSE | PM (scope/schedule), QA (test strategy) |
| **G3** | 製造＋単体テスト | TL | QA (unit test quality) |
| **G4** | 結合・総合テスト | QA・TL | PM (release readiness) |
| **納品承認** | UAT・納品 | PM・BrSE + customer | TL, QA |

## Review focus per role

Give each approver what their role actually decides on — not the whole document set.

| Role | Decides | Wants to see |
|---|---|---|
| **PM** | scope, schedule, cost, customer commitment, risk | scope changes, open questions, blockers, schedule impact, release risk |
| **BrSE** | fidelity to customer intent, communication | requirement interpretation, Japanese-language artifact quality, anything needing customer confirmation |
| **TL** | technical soundness, maintainability | design decisions and ADRs, code quality signals, technical debt taken on, deviations from the design |
| **QA** | testability, coverage, defect status | test coverage vs requirements, defect list and severities, unverified NFRs, residual risk |

## Gate package

One package per gate, written to `docs/sdlc/<phase>/evidence/g<n>-package.md`. It must be
reviewable in minutes, with links for anyone who wants depth.

```markdown
# G3 Gate Package — 製造＋単体テスト
- **Prepared**: 2026-08-11 · commit `a1b2c3d` · MR/PR !42 (#128)
- **Requested approvers**: TL (lead), QA
- **Recommendation**: ready for approval

## 1. What was built
<3–6 bullets in the customer's language, not implementation detail>

## 2. DoD result — 9/9 ✅
| DoD item | Result | Evidence |
|---|---|---|
| All unit tests pass | ✅ 214/214 | evidence/machine-verification.md |
| Coverage ≥ 80% changed files | ✅ 87% | evidence/machine-verification.md |
| Every TSK has ≥1 UT | ✅ 0 gaps | evidence/traceability.md |

## 3. Traceability
REQ-001..018 → DSN → TSK → UT, 0 gaps (all items checked).

## 4. Deviations from the approved design
| ID | Change | Why | Impact |
|---|---|---|---|
| DSN-007 | cache moved to request scope | p95 target unreachable otherwise | none on API contract |

## 5. Risks and technical debt
| Item | Severity | Mitigation / when it is paid back |
|---|---|---|

## 6. Open questions for approvers
| # | Question | Needs | Blocking? |
|---|---|---|---|
| 1 | Retention period for audit logs? | customer answer via BrSE | not for G3, blocks G4 |

## 7. Deferred DoD items
| Item | Deferred by | Date | Condition to close |
|---|---|---|---|

## 8. What approval means
Approving G3 confirms the implementation and unit tests match the approved design, and that
結合・総合テスト may begin.
```

Sections 4–7 are often empty. Keep the headings and write "None" — a reviewer needs to see that
the question was asked.

## Recording the decision

Write `docs/sdlc/<phase>/evidence/g<n>-approval.md`. Record what was actually said, verbatim
where possible, with the channel it came through.

```markdown
# G3 Approval Record
- **Gate**: G3 — 製造＋単体テスト
- **Package**: evidence/g3-package.md · commit `a1b2c3d`
- **Decision**: conditionally approved

| Approver | Role | Decision | Date | Channel | Comment |
|---|---|---|---|---|---|
| 山田 | TL | approved | 2026-08-11 | MR/PR !42 approval | — |
| 佐藤 | QA | conditionally approved | 2026-08-11 | review meeting | "add a negative test for lockout reset before G4" |

## Conditions to close
| # | Condition | Owner | Closed | Evidence |
|---|---|---|---|---|
| 1 | Negative test for lockout reset (UT-021) | AI loop | ✅ 2026-08-12 | evidence/machine-verification.md |

## Customer review
Reviewed with the customer on 2026-08-12 (unchanged from the usual schedule). No objections.
```

Then update `docs/sdlc/state.md` and its History table.

## Three possible outcomes

**Approved** → `state.md` moves to the next phase. Freeze the approved artifacts; later changes
go through `docs/sdlc/change-log.md`.

**Conditionally approved** → stay in the phase. Each condition becomes a DoD item in the next
loop iteration. Re-verify, then have the same approver confirm closure. Do not treat your own
fix as closing the condition.

**Rejected** → stay in the phase. Convert every finding into a concrete loop input (which
artifact, which ID, what has to change). If a finding contradicts an earlier approval, record it
in `change-log.md` and get the earlier gate owner to re-approve.

## Review-request mapping

Works the same on a merge request (GitLab) or a pull request (GitHub) — open it with the
`commit-and-open-pr` skill or `.cursor/scripts/git-open-pr.sh`, which picks the provider.

- One review request per gate; the gate package is its description.
- Reference the issue tracker's ID as `#<issue-number>`; conventional commit for the evidence:
  `docs(sdlc): G3 gate package for #128`.
- Required reviewers = the gate's lead approvers. An approval recorded on the MR/PR is a
  valid, citable channel for the approval record.
- Labels: `gate::g3-pending` → `gate::g3-approved` (or `gate::g3-rejected`).
- Keep the description updated when behavior changes during the gate.

## Timing

Gates land on the existing customer review calendar (`docs/sdlc/00-kickoff/charter.md`). If the
DoD passes early, the package waits for the scheduled review — the agent does not push a review
forward, and does not start the next phase to fill the time. If the DoD is not ready by the
scheduled review, escalate to the PM before the meeting, with the blocker report format from
the `omi-agentic-sdlc` skill's `AI_LOOP.md`.
