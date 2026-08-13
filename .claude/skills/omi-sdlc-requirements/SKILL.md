---
name: omi-sdlc-requirements
description: >-
  Runs the 要件定義 (requirements definition) phase of the Omi Agentic SDLC: turns RFPs, interviews,
  tickets, and existing systems into atomic testable REQ/NFR items with acceptance criteria, seeds
  the traceability matrix, tracks open questions, and prepares the G1 gate package. Use when
  defining or reviewing requirements under the Omi Agentic SDLC, or when the user mentions 要件定義,
  requirements phase, REQ/NFR IDs, or G1.
disable-model-invocation: true
---

# 要件定義 — Requirements Definition (→ G1)

Project-agnostic: assumes no particular stack, toolchain, or issue tracker. Resolve those
through the `project-detect` skill (or `.cursor/scripts/detect-stack.sh`), and let the
target repo's own conventions win over any template here.

Produce requirements a machine can verify and a customer can recognise. Every REQ becomes a test
and a UAT scenario later; anything that cannot be tested is not a requirement yet.

## Inputs

RFP or 提案書, customer interview and meeting notes, existing system behaviour and its data,
issues from the project's issue tracker, constraints from `docs/sdlc/00-kickoff/charter.md`.

## Outputs

| Artifact | Contains |
|---|---|
| `docs/sdlc/01-requirements/requirements.md` | `REQ-###` and `NFR-###` blocks |
| `docs/sdlc/01-requirements/traceability.md` | RTM seeded with every REQ/NFR row |
| `docs/sdlc/01-requirements/open-questions.md` | `OQ-###` with owner and blocking status |
| `docs/sdlc/01-requirements/evidence/` | machine verification + G1 package |

## The loop in this phase

**分析** — Read every source before writing anything. Build three lists: what is stated, what is
implied, what is missing. Never fill a gap from imagination; a gap becomes an `OQ-###`.

**計画** — Pick the next slice of scope to specify (one feature area or one actor's flows). Name
the REQ/NFR IDs you will create and the open questions you expect to raise.

**生成** — Write the blocks and the matching RTM rows in the same iteration. An REQ without an
RTM row does not exist.

**機械検証** — Run:

```bash
S=.cursor/skills/omi-sdlc-machine-verification/scripts
[ -d "$S" ] || S=~/.cursor/skills/omi-sdlc-machine-verification/scripts
python3 $S/check_artifacts.py    --phase 01-requirements --root .
python3 $S/check_traceability.py --phase 01-requirements --root .
python3 $S/run_checks.py         --phase 01-requirements --root .   # if docs tooling exists
```

`check_artifacts.py` enforces that every REQ/NFR block states an acceptance criterion and that no
`TBD`/`TODO`/placeholder survives. `run_checks.py` is optional here only when the project has no
documentation tooling; add a `01-requirements` entry to `.sdlc/dod.json` if it does.

## REQ template

```markdown
## REQ-001 User can log in with email and password
- **Priority**: must
- **Actor**: registered user
- **Trigger**: submits the login form
- **Behaviour**: the system authenticates the credentials and starts a session
- **Acceptance criteria** (受入条件):
  - Given a registered active user, when they submit correct credentials, then a session token is
    returned and the session lasts 24 hours.
  - Given a registered user, when the password is wrong, then HTTP 401 is returned with no
    indication of whether the email exists.
- **Source**: RFP §3.2, interview 2026-08-01
- **Open questions**: OQ-003
- **Status**: active
```

## NFR template

An NFR without a number and a verification method is an opinion.

```markdown
## NFR-001 Login response time
- **Category**: performance
- **Target**: p95 ≤ 300ms at 100 concurrent users, measured at the API boundary
- **Acceptance criteria** (受入条件): load test at 100 VU for 10 minutes reports p95 ≤ 300ms
- **Verification**: system test (ST), not unit test
- **Source**: RFP §5.1
- **Status**: active
```

Cover these categories explicitly, and record "not required" where the customer confirms it:
performance, availability, security, operability and monitoring, backup and recovery, capacity and
growth, compatibility (browser/OS/device), i18n and locale, accessibility, legal and audit.

## Open question template

```markdown
## OQ-003 Audit log retention period
- **Blocks**: REQ-014, G1
- **Asked to**: customer (via BrSE) on 2026-08-02
- **Why it matters**: determines storage sizing and the deletion job in design
- **Answer**: <recorded verbatim when received, with date>
```

## Writing rules

1. **Atomic** — one behaviour per REQ. "And" in a requirement title usually means two REQs.
2. **Testable** — someone must be able to write a pass/fail test from the acceptance criteria
   without asking a question.
3. **No design** — state what and why, not how. Table names, frameworks, and API shapes belong in
   基本・詳細設計. Constraints the customer imposed are requirements, not design.
4. **Ambiguity becomes an open question**, never an assumption. If work must continue, record the
   working assumption in the OQ and mark what depends on it.
5. **Numbers, not adjectives** — "fast", "user-friendly", and "secure" are not requirements until
   they carry a measurement.
6. **Terminology consistency** — one term per concept, in the customer's own words (JP domain terms
   kept as-is). Keep a glossary section when the domain has more than a few terms.
7. **Negative and edge behaviour is in scope** — error cases, empty states, permission failures,
   and limits are requirements too.
8. **Trace to source** — every REQ cites where it came from. An REQ with no source is either
   invented or undocumented; find out which.

## Default DoD (G1)

Refine at kickoff in `docs/sdlc/00-kickoff/dod.md`:

- [ ] Every REQ/NFR is atomic, testable, and has acceptance criteria (`check_artifacts.py`)
- [ ] Every REQ/NFR has a source reference
- [ ] All NFR categories are addressed or explicitly marked not required
- [ ] Every REQ/NFR has an RTM row (`check_traceability.py`, 0 gaps)
- [ ] No contradictions between requirements — cross-checked and listed as reviewed
- [ ] Open questions are answered, or deferred in writing by the PM with impact noted
- [ ] Scope matches the charter; anything new is flagged as a scope change for the PM
- [ ] No unresolved placeholders in any artifact

## Gate handoff (G1)

Lead approvers PM・BrSE; TL checks feasibility and QA checks testability. Assemble the package with
the `omi-sdlc-approval-gate` skill.

In section 1 of the package, describe scope in the customer's language and list explicitly what is
**out** of scope — the most common G1 rejection is a scope misunderstanding that reads fine in the
requirement list.

## Anti-patterns

- Solving the problem in the requirements document.
- "The system should be intuitive" — unverifiable, so it will never be tested.
- One giant REQ covering a whole screen or module.
- Silently resolving an ambiguity because the loop would otherwise stall.
- Deferring all NFRs to "later" — they drive the architecture, and G2 will be wrong without them.
- Copying RFP prose verbatim as requirements without making it atomic and testable.
