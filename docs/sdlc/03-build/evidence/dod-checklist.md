# DoD Checklist — 03-build (G3)

## Iteration ledger

### Iteration 1 — 2026-08-13
- 分析: G2 approved; greenfield; need TSK/UT for DSN-001..013; pytest/ruff/mypy/coverage toolchain
- 計画: Scaffold app; TSK-001..004; UT-001..020; fill RTM Tasks/Unit; run full DoD
- 生成: app/*, tests/*, pyproject.toml, task-plan, unit-test-plan, RTM, .venv
- 機械検証: tests 20/20 ✅ cov 94% ✅ | lint ✅ | types ✅ | artifacts ✅ | traceability 10/0 ✅
- 判定: GATE-READY — assemble G3 package and stop

## DoD ledger

| DoD item | Result | Evidence |
|---|---|---|
| Every DSN has ≥1 TSK; every TSK has ≥1 UT | ✅ task-plan maps DSN-001..013; RTM 0 gaps | task-plan.md; evidence/traceability.json |
| All unit tests pass | ✅ 20/20 | evidence/machine-verification.json#checks[tests] |
| Lint and types pass | ✅ ruff 0; mypy 0 | evidence/machine-verification.json |
| Coverage ≥ 80% | ✅ 94.02% | machine-verification / pytest-cov |
| TSK/UT anchored in code | ✅ 0 not_anchored gaps | evidence/traceability.json |
| No skipped tests without reason | ✅ none skipped | pytest output |
| Deviations from design | ✅ none | g3-package.md |
| DB schema on fresh SQLite | ✅ UT-017 | tests/test_api.py |
| No secrets / debug output | ✅ reviewed | app/errors.py sanitizes 500 |
| Task/unit plans match repo | ✅ TSK-001..004 UT-001..020 | task-plan.md; unit-test-plan.md |
