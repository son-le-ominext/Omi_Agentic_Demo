# DoD Checklist — 02-design (G2)

## Iteration ledger

### Iteration 1 — 2026-08-13
- 分析: G1 baseline REQ-001..007 / NFR-001..003; greenfield FastAPI+SQLite; RTM Design column empty
- 計画: DSN-001..013 across basic+detailed; ADR-001..004; fill RTM Design; run DoD
- 生成: basic-design.md, detailed-design.md, adr/ADR-001..004, RTM Design column
- 機械検証: artifacts ❌ placeholder 'todo' in `todo.db` | traceability 10/0 ✅ | design-substantive ✅
- 判定: LOOP — rename DB file/env to avoid TODO token false positive

### Iteration 2 — 2026-08-13
- 分析: `\bTODO\b` matched `todo.db`
- 計画: rename to `data/tasks.db` + `TASKS_DATABASE_PATH`; rerun DoD
- 生成: basic/detailed/ADR-003 path renames
- 機械検証: artifacts 0 findings ✅ | traceability 10 rows / 0 gaps ✅ | design-substantive ✅
- 判定: GATE-READY — assemble G2 package and stop

## DoD ledger

| DoD item | Result | Evidence |
|---|---|---|
| Every REQ/NFR has ≥1 DSN in RTM | ✅ 10 rows, 0 gaps | evidence/traceability.json |
| Every DSN cites REQ/NFR it covers | ✅ Covers field on DSN-001..013 | basic-design.md; detailed-design.md |
| Every NFR has mechanism + measurement | ✅ DSN-012 / DSN-007+008 / DSN-006+013 | detailed-design.md; basic-design.md |
| API / data / error design complete | ✅ DSN-001..006, DSN-008..010 | basic-design.md; detailed-design.md |
| Schema + rollback specified | ✅ DDL + create_all + file replace | DSN-008; ADR-004 |
| Non-obvious decisions have ADRs | ✅ ADR-001..004 | docs/sdlc/02-design/adr/ |
| FastAPI conventions / deviations as ADRs | ✅ sync SQLAlchemy, ids, path, bootstrap | adr/ADR-001..004 |
| Test seams per DSN | ✅ Test seams on each DSN; DSN-011 DI | basic-design.md; detailed-design.md |
| No unresolved placeholders | ✅ 0 findings | evidence/artifact-consistency.json |
| Contract/schema checks in dod.json | ✅ design-substantive passed | evidence/machine-verification.json |
