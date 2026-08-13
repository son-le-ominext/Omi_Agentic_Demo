---
name: omi-sdlc-machine-verification
description: >-
  Runs 機械検証（DoD）for the Omi Agentic SDLC: all-item machine checks across three families —
  テスト (tests), 整合性 (artifact consistency), トレーサビリティ (traceability) — and writes the
  evidence a phase needs to reach its gate. Stack-agnostic: detects the project's own
  test/lint/typecheck commands or reads .sdlc/dod.json. Use when verifying a phase DoD,
  producing gate evidence, or when the user mentions 機械検証, DoD verification, or
  traceability checks.
disable-model-invocation: true
---

# 機械検証（DoD）— Machine Verification

Project-agnostic: the scripts hardcode no stack. Commands come from `.sdlc/dod.json`, from
the `project-detect` skill (or `.cursor/scripts/detect-stack.sh`), or from the scripts' own
manifest detection — and the target repo's real CI commands always win over any example
here.

テスト・整合性・トレーサビリティを機械が全件チェックします。エビデンス付きでのみ次工程へ進むため、
「感覚での合格」が仕組み上ありえません。

Tests, consistency, and traceability are checked by machine for **every item**. A phase advances
only with evidence attached, so "it passed by feel" is structurally impossible.

## The three families

| Family | Question | Script |
|---|---|---|
| テスト | Does it behave as specified? | `run_checks.py` |
| 整合性 | Do the artifacts agree with each other and the code? | `check_artifacts.py` |
| トレーサビリティ | Is every item linked end to end? | `check_traceability.py` |

## Run all three

Resolve the script directory from wherever the skill is installed — `.cursor/skills/` for a
project install, `~/.cursor/skills/` for a global one:

```bash
SKILLS=.cursor/skills/omi-sdlc-machine-verification/scripts
[ -d "$SKILLS" ] || SKILLS=~/.cursor/skills/omi-sdlc-machine-verification/scripts
```

```bash
python3 $SKILLS/run_checks.py         --phase 03-build --root .
python3 $SKILLS/check_artifacts.py    --phase 03-build --root .
python3 $SKILLS/check_traceability.py --phase 03-build --root .
```

Each writes to `docs/sdlc/<phase>/evidence/` and exits non-zero on failure. Run all three even
after the first failure — the loop needs the full gap list, not the first one.

Phase values: `01-requirements`, `02-design`, `03-build`, `04-integration-test`,
`05-uat-delivery`.

### First run in a project

Confirm what will be executed before relying on it:

```bash
python3 $SKILLS/run_checks.py --phase 03-build --list
```

If detection is empty or wrong, write `.sdlc/dod.json` (below) rather than accepting a phase
with nothing to verify.

## `.sdlc/dod.json`

Overrides detection. Per-phase checks, with `default_checks` as the fallback. The commands
below are only an illustration of the shape — fill in whatever the project actually runs
(ask `project-detect` if unsure).

```json
{
  "default_checks": [
    { "name": "tests", "cmd": "pytest -q", "family": "tests", "required": true }
  ],
  "phases": {
    "01-requirements": {
      "checks": [
        { "name": "docs-lint", "cmd": "markdownlint docs/sdlc", "family": "consistency", "required": false }
      ]
    },
    "03-build": {
      "checks": [
        { "name": "tests",    "cmd": "pytest -q --cov=app --cov-fail-under=80", "family": "tests",       "required": true },
        { "name": "lint",     "cmd": "ruff check .",                            "family": "consistency", "required": true },
        { "name": "types",    "cmd": "mypy app",                                "family": "consistency", "required": true },
        { "name": "migrations", "cmd": "alembic upgrade head --sql",             "family": "consistency", "required": false }
      ]
    },
    "04-integration-test": {
      "checks": [
        { "name": "integration", "cmd": "pytest -q tests/integration", "family": "tests", "required": true },
        { "name": "e2e",         "cmd": "npm run test:e2e",            "family": "tests", "required": true }
      ]
    }
  }
}
```

`required: false` marks a check as informational — it is reported but does not block the gate.
Use it sparingly; anything the DoD depends on is required.

## Detection fallback

With no config, `run_checks.py` derives commands from what the project actually uses:
`package.json` scripts (npm/pnpm/yarn), `pyproject.toml`/`setup.cfg` (pytest, ruff or flake8,
mypy, black), `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle*`, `composer.json`, `*.csproj`,
and `Makefile` targets.

Prefer the project's real CI commands over the detected defaults. If CI runs something these
scripts miss, put it in `.sdlc/dod.json` so the gate and CI cannot disagree.

## Rules that keep the evidence honest

1. **A check that cannot run is a failure.** Missing executable, missing service, or timeout →
   `unavailable`/`failed`, never a pass. Fix the environment or escalate.
2. **No sampling.** 全件チェック. Never verify a subset and extrapolate.
3. **Never hand-edit `evidence/`.** It is machine-written. Regenerate it by rerunning.
4. **Never weaken a check to make it pass.** Lowering a coverage threshold, adding a skip, or
   loosening an assertion is a DoD change and needs the gate owner's approval.
5. **Evidence must be fresh.** Regenerate after the last code or document change in the phase.
   A gate package citing stale evidence is not gate-ready.
6. **Report measurements, not adjectives.** `214/214 tests, coverage 87%`, not "tests look good".

## Reading the results

```
verdict: FAIL  →  docs/sdlc/03-build/evidence/machine-verification.md
blocking: tests, types
```

- `machine-verification.json` — per-check exit code, duration, output tail. Feed failures
  straight back into the next 分析 step.
- `artifact-consistency.json` — missing or unfilled artifacts, unresolved placeholders, requirements
  with no acceptance criterion.
- `traceability.json` — `gaps[]` with a type per gap:

| Gap type | Meaning | Fix |
|---|---|---|
| `missing_link` | RTM cell empty for this phase | fill the downstream IDs |
| `missing_reference` | ID referenced but exists nowhere | create the item or remove the reference |
| `not_anchored_in_code` | TSK/UT/IT/ST only in docs | tag the code or test with the ID |
| `orphan_id` | ID used in the repo, absent from the RTM | declare it in the RTM |
| `duplicate_id` | same ID on two RTM rows | renumber the newer item |

The RTM must keep the column order defined in the `omi-agentic-sdlc` skill's
`WORKFLOW.md`, or parsing silently finds no rows —
`empty_rtm` in the report means the table format drifted.

## Writing the DoD ledger

Copy each result into the phase's `evidence/dod-checklist.md` with its source:

```markdown
| DoD item | Result | Evidence |
|---|---|---|
| All unit tests pass | ✅ 214/214 | machine-verification.json#checks[tests] |
| Coverage ≥ 80% on changed files | ✅ 87% | machine-verification.md |
| Every TSK has ≥1 UT | ❌ TSK-011 | traceability.json#gaps |
| No unresolved placeholders in design | ✅ 0 findings | artifact-consistency.json |
```

Then: all `✅` → gate package. Any `❌` → next loop iteration.
