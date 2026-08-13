---
name: omi-agentic-sdlc
description: >-
  Runs the Omi Agentic SDLC Framework end to end: five phases (要件定義 → 基本・詳細設計 →
  製造＋単体テスト → 結合・総合テスト → UAT・納品), an autonomous AI loop inside each phase
  (分析 → 計画 → 生成 → 機械検証), machine verification against a DoD as the only phase exit,
  and human approval gates G1–G4 (PM・BrSE・TL・QA). Use when the user mentions the Omi
  Agentic SDLC, agentic SDLC, phase kickoff, gate review, G1/G2/G3/G4, DoD 機械検証, the AI
  loop, or asks to run a delivery project under "AIが作る・機械が検証する・人が承認する".
---

# Omi Agentic SDLC Framework

Project-agnostic: this framework assumes no particular stack, toolchain, or git host.
Resolve those through the `project-detect` skill (or `.cursor/scripts/detect-stack.sh`),
and let the target repo's own conventions win over any template in these skills.

Three principles, in this order, always:

**AIが作る** (AI creates) → **機械が検証する** (machines verify) → **人が承認する** (humans approve)

Speed comes from the AI loop inside a phase. Quality comes from machine verification of every
item. Trust comes from a human gate at the same points the customer already reviews.

## The flow

```
要件定義 ──G1──▶ 基本・詳細設計 ──G2──▶ 製造＋単体テスト ──G3──▶ 結合・総合テスト ──G4──▶ UAT・納品
  AIループ         AIループ            AIループ              AIループ              AIループ
```

- **AI loop** — runs autonomously inside a phase, no human hand-off per iteration.
- **G1–G4** — human approval gates (PM・BrSE・TL・QA). Not optional, not agent-simulated.
- **UAT・納品** — closes with customer acceptance; the customer's review process is unchanged.

## Non-negotiable invariants

1. **No phase advances without machine evidence.** Every DoD item needs a command output, a
   generated report, or a recorded human approval. "Looks fine" is not a result.
2. **Never self-approve a gate.** The agent prepares the gate package and stops. A human
   decides. Record the decision verbatim.
3. **All-item checks, no sampling.** 全件チェック for tests, consistency, and traceability.
4. **Every artifact carries traceability IDs.** An untraceable requirement, design element,
   task, or test is a DoD failure.
5. **Escalate instead of guessing.** Unresolved ambiguity becomes an open question in the gate
   package, never an invented assumption.

## How to run it

### Step 1 — Locate the state

Read `docs/sdlc/state.md` in the target project.

- **Missing?** → run kickoff (Step 2).
- **Present?** → resume at the phase and iteration it names.

### Step 2 — Kickoff (first run only)

Resolve and confirm with the user before generating anything:

| Item | Needed for |
|---|---|
| Project / feature scope | phase boundaries |
| Gate approvers (PM・BrSE・TL・QA names) | G1–G4 |
| Toolchain for machine verification | DoD checks |
| Customer review calendar | gate timing |
| Existing docs, tickets, repo to build on | 要件定義 inputs |

Then scaffold the artifact tree and `docs/sdlc/state.md` — layout and templates are in
[WORKFLOW.md](WORKFLOW.md).

### Step 3 — Run the current phase

Read the phase skill, then execute its AI loop:

| Phase | Skill to read | Exit gate |
|---|---|---|
| 要件定義 | `omi-sdlc-requirements` | G1 |
| 基本・詳細設計 | `omi-sdlc-design` | G2 |
| 製造＋単体テスト | `omi-sdlc-build` | G3 |
| 結合・総合テスト | `omi-sdlc-integration-test` | G4 |
| UAT・納品 | `omi-sdlc-uat-delivery` | 納品承認 |

Cross-cutting, used by every phase:

- **機械検証（DoD）** → the `omi-sdlc-machine-verification` skill
- **人の承認ゲート** → the `omi-sdlc-approval-gate` skill

Skills live at `.cursor/skills/<name>/SKILL.md` when installed into a project, or
`~/.cursor/skills/<name>/SKILL.md` when installed globally — refer to them by name and
read whichever copy is present.

### Step 4 — Loop until DoD, then gate

The loop protocol, iteration ledger format, and escalation rules are in
[AI_LOOP.md](AI_LOOP.md). In short: 分析 → 計画 → 生成 → 機械検証, repeat while any DoD item
is unmet. When all items pass, assemble the gate package and hand it to the approvers.

### Step 5 — Record and move on

After a gate decision, update `docs/sdlc/state.md`, commit the evidence, and start the next
phase. On rejection, reopen the phase with the reviewer's findings as loop input.

## Progress output

Report each iteration in this shape so a human can audit the run without reading files:

```
🔁 [製造＋単体テスト] Iteration 2
   分析  12 tasks from DSN-004..011; UT coverage gap on TSK-007
   計画  implement TSK-007, add UT-018..020, rerun DoD
   生成  3 files changed, 3 tests added
   機械検証  tests 214/214 ✅ | lint ✅ | types ✅ | traceability 1 gap ❌
   判定  LOOP — REQ-014 has no unit test
```

Gate readiness looks like this:

```
🚦 G3 gate package ready — docs/sdlc/03-build/evidence/
   DoD 9/9 ✅  |  Blockers 0  |  Open questions 2
   Approvers: PM / BrSE / TL / QA — awaiting human decision. Not proceeding.
```

## Repository conventions

Follows the project's own review workflow — merge requests on GitLab, pull requests on
GitHub, whatever the repo already uses. The `commit-and-open-pr` skill (or
`.cursor/scripts/git-open-pr.sh`) handles the provider difference:

- Conventional commits: `feat(REQ-014): ...`, `test(UT-018): ...`, `docs(sdlc): G2 evidence`.
- Reference the issue tracker's ID as `#<issue-number>` in commits and review descriptions.
- One review request per gate, or smaller — a gate package is its description.
- Label gate status on the review request (e.g. `gate::g2-pending`, `gate::g2-approved`).
- Keep the description current when behavior changes.

## Additional resources

- [WORKFLOW.md](WORKFLOW.md) — phase/gate state machine, artifact tree, traceability ID
  scheme, `state.md` template.
- [AI_LOOP.md](AI_LOOP.md) — loop protocol, DoD ledger, iteration limits, escalation.
