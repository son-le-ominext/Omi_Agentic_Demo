---
name: omi-sdlc-design
description: >-
  Runs the 基本・詳細設計 (basic and detailed design) phase of the Omi Agentic SDLC: derives DSN
  elements and ADRs from approved REQ/NFR items, produces 基本設計 (external) and 詳細設計 (internal)
  documents with API, data model, and error design, keeps the traceability matrix current, and
  prepares the G2 gate package. Use when designing under the Omi Agentic SDLC, or when the user
  mentions 基本設計, 詳細設計, design phase, DSN/ADR IDs, or G2.
disable-model-invocation: true
---

# 基本・詳細設計 — Basic & Detailed Design (→ G2)

Project-agnostic: assumes no particular stack, framework, or database. Resolve those
through the `project-detect` skill (or `.cursor/scripts/detect-stack.sh`), and let the
target repo's own conventions win over any template here.

Turn approved requirements into a design a developer can implement without guessing and a machine
can trace. 基本設計 answers what the system looks like from outside; 詳細設計 answers how it works
inside.

## Inputs

G1-approved `requirements.md` and its RTM, `NFR` targets, the existing codebase and its
conventions, constraints from the charter, answered open questions.

Read the existing code before designing. A design that ignores the conventions already in the repo
creates rework in 製造.

## Outputs

| Artifact | Contains |
|---|---|
| `docs/sdlc/02-design/basic-design.md` | `DSN-###` — external view |
| `docs/sdlc/02-design/detailed-design.md` | `DSN-###` — internal view |
| `docs/sdlc/02-design/adr/ADR-###-<slug>.md` | one decision per file |
| `docs/sdlc/01-requirements/traceability.md` | Design column filled for every REQ/NFR |

## 基本設計 vs 詳細設計

| | 基本設計 (basic/external) | 詳細設計 (detailed/internal) |
|---|---|---|
| Audience | customer, PM, BrSE | implementer, TL |
| Screens | layout, transitions, input rules | component structure, state |
| API | endpoint, request/response, status codes | validation order, transaction boundaries |
| Data | entities and relationships | columns, types, indexes, constraints, migration |
| Errors | what the user sees | exception types, retries, logging |
| Batch | schedule, inputs/outputs | idempotency, restart, partial failure |
| NFR | the target | the mechanism that meets it |

Both use the same `DSN-###` sequence. Do not renumber when a design element moves between the two
documents.

## The loop in this phase

**分析** — For each REQ/NFR, decide which design element covers it. List REQs with no coverage and
NFRs whose mechanism is undecided. Re-read the code for the patterns you must follow.

**計画** — Pick a coherent slice (one flow end to end, or one entity plus its API). Name the
`DSN-###` you will write and any decision that needs an ADR.

**生成** — Write the design and fill the RTM Design column in the same iteration. Record every
choice that was not obvious as an ADR — the reason is what survives, not the choice.

**機械検証** —

```bash
S=.cursor/skills/omi-sdlc-machine-verification/scripts
[ -d "$S" ] || S=~/.cursor/skills/omi-sdlc-machine-verification/scripts
python3 $S/check_artifacts.py    --phase 02-design --root .
python3 $S/check_traceability.py --phase 02-design --root .
python3 $S/run_checks.py         --phase 02-design --root .   # schema/contract lint, if any
```

If the project has an OpenAPI spec, a schema linter, a migration dry-run, or a diagram generator,
put those in `.sdlc/dod.json` under `02-design` — a design that contradicts a machine-checkable
contract must fail here, not in 製造.

## DSN template

```markdown
## DSN-004 Login API endpoint
- **Covers**: REQ-001, NFR-001
- **Type**: API (basic design)
- **Interface**: `POST /api/v1/auth/login` → `200 {token, expires_at}` / `401` / `429`
- **Validation**: email format, password present; 422 on schema violation
- **Behaviour**: verify credentials, issue token, record login attempt
- **Errors**: 401 without revealing account existence; 429 after 5 failures in 5 minutes (REQ-002)
- **NFR mechanism**: single indexed lookup on `users.email`; no N+1; target p95 ≤ 300ms (NFR-001)
- **Depends on**: DSN-012 (session store)
- **Implemented by**: TSK-007
- **Status**: active
```

## ADR template

Write one when the choice is not reversible cheaply, when a reasonable engineer would choose
differently, or when the reason will be forgotten in three months.

```markdown
# ADR-003 Store sessions in Redis rather than the database
- **Status**: accepted · 2026-08-08
- **Affects**: DSN-012, NFR-001
- **Context**: p95 ≤ 300ms with session validation on every request; existing DB is already at 60% CPU.
- **Decision**: Redis with a 24h TTL, DB fallback disabled.
- **Alternatives**: DB table (simpler ops, misses the latency target); signed stateless tokens
  (cannot revoke on lockout, conflicts with REQ-002).
- **Consequences**: new infrastructure dependency and failure mode; ops runbook needed before 納品;
  session loss on Redis restart is accepted and documented.
```

## Design rules

1. **Every REQ and NFR is covered** by at least one DSN, and every DSN cites what it covers. A DSN
   covering nothing is either scope creep or a missing requirement.
2. **NFRs get a mechanism, not a mention.** State the concrete thing that makes the number
   achievable, and how it will be measured in 総合テスト.
3. **Follow the repo's existing conventions** over any pattern in this skill. Where you deviate,
   write an ADR.
4. **Design the failure paths**: validation, permission, timeout, retry, partial failure,
   concurrency, idempotency. Most G3 and G4 defects come from paths nobody designed.
5. **Design for testability** — name the seams (interfaces, injection points, fixtures) that unit
   and integration tests will use. If a design cannot be tested without a live third party, say how
   it will be faked.
6. **Data changes include the migration** and its rollback, plus the effect on existing rows.
7. **No new requirements here.** A gap discovered in design goes back as an open question and a
   change entry, not a quietly invented requirement.
8. **Detailed enough to implement without asking, short enough to be read.** Prefer tables and
   contracts over prose.

## Default DoD (G2)

- [ ] Every REQ/NFR has ≥1 DSN in the RTM (`check_traceability.py`, 0 gaps)
- [ ] Every DSN cites the REQ/NFR it covers
- [ ] Every NFR has a stated mechanism and a measurement plan
- [ ] API contracts, data model, and error design are complete for in-scope flows
- [ ] Migration and rollback are specified for every schema change
- [ ] Non-obvious decisions have ADRs
- [ ] Design conforms to existing project conventions, deviations recorded as ADRs
- [ ] Test seams identified for every DSN
- [ ] No unresolved placeholders (`check_artifacts.py`)
- [ ] Contract/schema checks pass where the project has them

## Gate handoff (G2)

Lead approvers TL・BrSE, with PM on scope and QA on test strategy. Use the
`omi-sdlc-approval-gate` skill.

Put the ADRs and any deviation from the customer's stated expectations at the top of the package —
that is what TL and BrSE actually need to decide on.

## Anti-patterns

- Restating the requirement as a design element with no added decision.
- "Performance will be handled by caching" with no cache key, invalidation, or measurement.
- Designing a new pattern next to an existing one that already works in the repo.
- Documenting only the happy path.
- Choosing a technology in the document body and losing the reason (write the ADR).
- Deferring the data migration to 製造, where it becomes a surprise.
