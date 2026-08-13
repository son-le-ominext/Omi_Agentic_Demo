# Omi Agentic SDLC — Workflow Reference

## State machine

| # | Phase | Entry condition | Exit gate | Approvers |
|---|---|---|---|---|
| 01 | 要件定義 | kickoff complete | **G1** | PM・BrSE (+ customer review) |
| 02 | 基本・詳細設計 | G1 approved | **G2** | TL・BrSE (+ PM) |
| 03 | 製造＋単体テスト | G2 approved | **G3** | TL (+ QA) |
| 04 | 結合・総合テスト | G3 approved | **G4** | QA・TL (+ PM) |
| 05 | UAT・納品 | G4 approved | 納品承認 | PM・BrSE + customer |

Legal transitions:

```
PHASE_ACTIVE ──DoD met──▶ GATE_PENDING ──approved──▶ next PHASE_ACTIVE
                              │
                              ├──conditionally approved──▶ PHASE_ACTIVE (fix list, same phase)
                              └──rejected──────────────▶ PHASE_ACTIVE (findings as loop input)

PHASE_ACTIVE ──blocked──▶ ESCALATED ──human answer──▶ PHASE_ACTIVE
```

Illegal, always:

- Skipping a phase or a gate.
- `GATE_PENDING → next phase` without a recorded human decision.
- Editing a previous phase's approved artifact without a change record (see below).

### Change after approval

Approved artifacts are frozen. A later change requires:

1. A change entry in `docs/sdlc/change-log.md` (what, why, which IDs, requested by whom).
2. Re-verification of the affected downstream IDs.
3. Re-approval by the gate owner of the phase that owned the artifact.

## Artifact tree

Everything lives under `docs/sdlc/` in the target project.

```
docs/sdlc/
├── state.md                        # current phase, iteration, gate status
├── change-log.md                   # post-approval changes
├── 00-kickoff/
│   ├── charter.md                  # scope, stakeholders, approvers, calendar
│   └── dod.md                      # per-phase DoD, resolved at kickoff
├── 01-requirements/
│   ├── requirements.md             # REQ-### / NFR-###
│   ├── traceability.md             # RTM — single source of truth for IDs
│   ├── open-questions.md
│   └── evidence/
│       ├── dod-checklist.md
│       ├── machine-verification.json
│       ├── traceability.json
│       └── g1-approval.md
├── 02-design/
│   ├── basic-design.md             # DSN-### (external/basic 基本設計)
│   ├── detailed-design.md          # DSN-### (internal/detailed 詳細設計)
│   ├── adr/ADR-###-<slug>.md
│   └── evidence/ … g2-approval.md
├── 03-build/
│   ├── task-plan.md                # TSK-###
│   ├── unit-test-plan.md           # UT-###
│   └── evidence/ … g3-approval.md
├── 04-integration-test/
│   ├── test-plan.md
│   ├── test-cases.md               # IT-### / ST-###
│   ├── defects.md                  # DEF-###
│   └── evidence/ … g4-approval.md
└── 05-uat-delivery/
    ├── uat-plan.md                 # UAT-###
    ├── uat-results.md
    ├── release-notes.md
    ├── handover.md
    └── evidence/ … delivery-acceptance.md
```

`evidence/` is machine-written. Never hand-edit it; regenerate by rerunning the checks.

## Traceability ID scheme

| Prefix | Meaning | Created in | Must link to |
|---|---|---|---|
| `REQ-###` | Functional requirement | 要件定義 | ≥1 DSN, ≥1 test, ≥1 UAT |
| `NFR-###` | Non-functional requirement | 要件定義 | ≥1 DSN, ≥1 ST |
| `DSN-###` | Design element | 基本・詳細設計 | ≥1 REQ or NFR, ≥1 TSK |
| `ADR-###` | Architecture decision | 基本・詳細設計 | ≥1 DSN |
| `TSK-###` | Implementation task | 製造 | ≥1 DSN, ≥1 UT |
| `UT-###` | Unit test | 単体テスト | ≥1 TSK |
| `IT-###` | Integration test | 結合テスト | ≥1 DSN |
| `ST-###` | System test | 総合テスト | ≥1 REQ or NFR |
| `UAT-###` | UAT scenario | UAT | ≥1 REQ |
| `DEF-###` | Defect | any test phase | the ID it violates |

Rules:

- IDs are assigned once and never renumbered. Withdrawn items are marked `status: withdrawn`,
  not deleted.
- IDs appear in code and tests as comments or test names so a machine can find them:
  `# TSK-007`, `def test_login_lockout_UT_018()`, `describe("IT-004 …")`.
- `docs/sdlc/01-requirements/traceability.md` is the only place the links are declared. Other
  documents reference IDs; they do not redefine the mapping.

### RTM table format

Machine-parsed by `check_traceability.py` — keep the column order.

```markdown
| ID | Title | Design | Tasks | Unit | Integration/System | UAT | Status |
|---|---|---|---|---|---|---|---|
| REQ-001 | User can log in | DSN-004, DSN-005 | TSK-007 | UT-018, UT-019 | IT-004, ST-002 | UAT-001 | active |
| NFR-001 | p95 < 300ms | DSN-012 | TSK-014 | — | ST-009 | — | active |
```

Cells hold comma-separated IDs, or `—` when the phase that fills them has not run yet.

## state.md template

```markdown
# SDLC State

- **Phase**: 03-build (製造＋単体テスト)
- **Status**: PHASE_ACTIVE
- **Iteration**: 2
- **Last gate**: G2 approved 2026-08-10 by TL (山田) — docs/sdlc/02-design/evidence/g2-approval.md
- **Next gate**: G3 — approvers: TL, QA
- **Blockers**: none
- **Open questions**: 2 (docs/sdlc/01-requirements/open-questions.md)

## History
| Date | Event | Evidence |
|---|---|---|
| 2026-08-04 | G1 approved | 01-requirements/evidence/g1-approval.md |
| 2026-08-10 | G2 approved | 02-design/evidence/g2-approval.md |
```

## dod.md template

Resolve this at kickoff; it is the contract the AI loop iterates against.

```markdown
## 01-requirements (G1)
- [ ] Every REQ/NFR is atomic, testable, and has an acceptance criterion
- [ ] No requirement contradicts another (consistency check passes)
- [ ] RTM lists every REQ/NFR with a UAT scenario placeholder
- [ ] Open questions list is empty or explicitly deferred by the PM
- [ ] Machine verification: docs lint + consistency + traceability, 0 failures

## 02-design (G2)
…
```

Each item must be checkable by a command, a generated report, or a named human's approval —
state which one in parentheses if it is not obvious.

## Kickoff scaffolding

Create the tree with placeholders, then fill only the current phase:

```bash
mkdir -p docs/sdlc/{00-kickoff,01-requirements/evidence,02-design/{adr,evidence},03-build/evidence,04-integration-test/evidence,05-uat-delivery/evidence}
```

Add `docs/sdlc/state.md`, `docs/sdlc/change-log.md`, `docs/sdlc/00-kickoff/charter.md`, and
`docs/sdlc/00-kickoff/dod.md` before starting 要件定義.
