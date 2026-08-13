# DoD Checklist — 01-requirements (G1)

## Iteration ledger

### Iteration 1 — 2026-08-13
- 分析: Charter confirmed; placeholders only in 01-requirements; need REQ/NFR for add/list/complete/delete/persistence + NFR categories + RTM + OQ closure
- 計画: Author REQ-001..007, NFR-001..003, RTM with UAT placeholders, close OQ-001..003 from charter §7, run full DoD checks
- 生成: requirements.md, traceability.md, open-questions.md; charter+state updated
- 機械検証: artifacts ✅ | traceability 18 orphan gaps ❌ (skill template IDs under `.cursor/skills`) | run_checks FAIL (empty phase checks fell through to default pytest/ruff/mypy, unavailable)
- 判定: LOOP — ignore framework skill dirs in traceability scan; give 01-requirements a real non-empty checks list in `.sdlc/dod.json`

### Iteration 2 — 2026-08-13
- 分析: Orphans all from `.cursor/skills` examples; `phase.checks: []` is falsy so defaults apply
- 計画: Extend IGNORE_DIRS; set 01-requirements checks to a substantive docs assertion; rerun DoD
- 生成: check_traceability.py IGNORE_DIRS (`.cursor`, `.claude`); `.sdlc/dod.json` requirements-substantive check
- 機械検証: artifacts 0 findings ✅ | traceability 10 rows / 0 gaps ✅ | requirements-substantive REQ=7 NFR=3 ✅
- 判定: GATE-READY — assemble G1 package and stop

## DoD ledger

| DoD item | Result | Evidence |
|---|---|---|
| Every REQ/NFR is atomic, testable, and has acceptance criteria | ✅ 0 missing_acceptance_criteria; REQ=7 NFR=3 | artifact-consistency.json; machine-verification.json#checks[requirements-substantive] |
| Every REQ/NFR has a source reference | ✅ 10/10 blocks cite charter | requirements.md (Source fields on REQ-001..007, NFR-001..003) |
| All NFR categories addressed or marked not required | ✅ 10/10 categories in disposition table | requirements.md § NFR categories |
| Every REQ/NFR has an RTM row with a UAT placeholder | ✅ 10 rows, 0 gaps; REQ rows seed UAT-001..007 | traceability.json; traceability.md |
| No contradictions — cross-checked and listed as reviewed | ✅ consistency review verdict: no contradictions | requirements.md § Consistency review |
| Open questions answered or deferred by PM with impact | ✅ OQ-001..003 closed with impact recorded | open-questions.md |
| Scope matches charter; new items flagged | ✅ scope delta: no expansions | requirements.md § Scope delta vs charter |
| No unresolved placeholders | ✅ 0 findings | artifact-consistency.json |
