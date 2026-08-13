# AIループ — Loop Protocol

The loop that runs inside every phase. It is autonomous: no human hand-off between iterations,
and quality is built inside the phase rather than after a review round-trip.

```
分析 (Analyze) → 計画 (Plan) → 生成 (Generate) → 機械検証 (Verify) ─┐
        ▲                                                          │
        └──────────── DoD not met ─────────────────────────────────┘
                                                                   │
                                                    DoD met ───────▶ GATE_PENDING
```

## The four steps

### 分析 — Analyze

Read the real inputs before forming an opinion: the previous phase's approved artifacts, the
DoD for this phase, the RTM, open questions, existing code, and any failures from the last
iteration. Output a short list of gaps between current state and the DoD.

Never analyze from memory of an earlier iteration — re-read what changed.

### 計画 — Plan

Name the DoD items this iteration will close, the artifacts or files it will touch, and the
checks that will prove it. A plan that does not map to DoD items is not a plan; drop it.

Keep iterations small enough that a failed check points at one cause.

### 生成 — Generate

Produce the artifacts: documents, code, tests, IDs, RTM rows. Assign traceability IDs as you
create items, not afterwards. Follow the target project's existing conventions over any
template in these skills.

### 機械検証 — Verify

Run the phase's checks through the machine-verification skill. Three families, all-item, no
sampling:

| Family | Question it answers |
|---|---|
| テスト (tests) | Does it behave as specified? |
| 整合性 (consistency) | Do the artifacts agree with each other and with the code? |
| トレーサビリティ (traceability) | Is every item linked end to end? |

Record the raw result. A check that could not run counts as **failed**, never as passed.

## Iteration ledger

Append one entry per iteration to the phase's `evidence/dod-checklist.md`. Keep it terse.

```markdown
### Iteration 2 — 2026-08-11
- 分析: 12 tasks from DSN-004..011; UT coverage gap on TSK-007; lint failure in auth module
- 計画: implement TSK-007, add UT-018..020, fix lint, rerun full DoD
- 生成: src/auth/lockout.py, tests/test_lockout.py (UT-018..020), RTM rows updated
- 機械検証: tests 214/214 ✅ | lint ✅ | types ✅ | traceability 1 gap ❌ (REQ-014 → no test)
- 判定: LOOP — close REQ-014 coverage next iteration
```

## DoD ledger

The checklist itself carries the proof, one row per DoD item:

```markdown
| DoD item | Result | Evidence |
|---|---|---|
| All unit tests pass | ✅ 214/214 | evidence/machine-verification.json#tests |
| Coverage ≥ 80% on changed files | ✅ 87% | evidence/coverage/index.html |
| Every TSK has ≥1 UT | ❌ TSK-011 | evidence/traceability.json#gaps |
```

Allowed results: `✅ <measurement>`, `❌ <what failed>`, `⏸ deferred by <name> on <date>`.
Never `✅` without a measurement, and never `✅` sourced from the agent's own judgement.

## Exit conditions

Exactly one of these ends the loop:

1. **GATE-READY** — every DoD item is `✅` or an explicitly deferred `⏸`. Assemble the gate
   package and stop. Do not start the next phase.
2. **ESCALATED** — the loop cannot progress without a human. Write a blocker report and stop.

## Iteration limits

Stop and escalate when any of these is true — looping past them burns time without adding
quality:

- **5 iterations** in one phase without all DoD items reaching `✅`.
- **3 consecutive failures** of the same check with no change in the failure.
- A DoD item that cannot be satisfied without a decision the agent is not authorised to make
  (scope change, customer commitment, cost, security exception, third-party dependency).
- A required check that cannot run in this environment (missing credentials, missing service).
- Contradictory requirements or an approved artifact that turns out to be wrong.

### Blocker report format

```markdown
## 🚫 Blocker — <phase>, iteration <n>
- **DoD item**: <the item that cannot be closed>
- **What was tried**: <iterations and approaches, one line each>
- **Why it is blocked**: <root cause, with evidence link>
- **Decision needed from**: <PM / BrSE / TL / QA / customer>
- **Options**: A) … B) … C) …   (with the trade-off of each)
- **Recommendation**: <one option, with the reason>
```

Deliver it to the human, then stop. Do not pick an option on their behalf.

## Anti-patterns

- Marking a DoD item passed because the code "obviously" works.
- Rewriting or loosening a DoD item to make it pass. DoD changes require the gate owner.
- Batching so much generation that one verification run cannot localise a failure.
- Deleting or renumbering IDs to clear a traceability gap.
- Fixing a failing test by weakening the assertion instead of the behaviour.
- Continuing into the next phase because the gate approver has not replied yet.
