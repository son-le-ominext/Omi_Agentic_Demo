#!/usr/bin/env python3
"""Artifact consistency check (整合性チェック) for the Omi Agentic SDLC.

Verifies that a phase's documents exist, are actually filled in, and carry the
structure the DoD depends on. Complements run_checks.py (behaviour) and
check_traceability.py (linkage).

Usage:
    python3 check_artifacts.py --phase 02-design
    python3 check_artifacts.py --phase 01-requirements --root /path/to/repo

Exit code 0 when there are no findings, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ALWAYS_REQUIRED = ("state.md", "change-log.md", "00-kickoff/charter.md", "00-kickoff/dod.md")

# Artifacts that are legitimately short when there is nothing to report.
ALLOW_SHORT = {"open-questions.md", "defects.md", "change-log.md"}
MIN_SUBSTANTIVE_BYTES = 80

REQUIRED_FILES = {
    "01-requirements": ("requirements.md", "traceability.md", "open-questions.md"),
    "02-design": ("basic-design.md", "detailed-design.md"),
    "03-build": ("task-plan.md", "unit-test-plan.md"),
    "04-integration-test": ("test-plan.md", "test-cases.md", "defects.md"),
    "05-uat-delivery": ("uat-plan.md", "uat-results.md", "release-notes.md", "handover.md"),
}

PLACEHOLDER_PATTERN = re.compile(
    r"\bTBD\b|\bTODO\b|\bFIXME\b|\bXXX\b|lorem ipsum|<[a-z][a-z0-9 _/-]{2,}>|\[\.\.\.\]|未記入|要記入",
    re.IGNORECASE,
)

ID_HEADING_PATTERN = re.compile(
    r"^#{2,6}\s.*(?<![A-Za-z0-9])(REQ|NFR|DSN|TSK|UT|IT|ST|UAT)[-_]\d{1,4}(?![A-Za-z0-9])"
)
ACCEPTANCE_PATTERN = re.compile(r"acceptance|受入|受け入れ|完了条件", re.IGNORECASE)

# Blocks headed by these prefixes must state how the item is accepted or verified.
ACCEPTANCE_REQUIRED_IN = {
    "01-requirements": {"REQ", "NFR"},
    "05-uat-delivery": {"UAT"},
}


def finding(kind: str, where: str, detail: str) -> dict:
    return {"type": kind, "where": where, "detail": detail}


def check_presence(sdlc_dir: Path, phase: str) -> list[dict]:
    findings = []
    for relative in ALWAYS_REQUIRED:
        if not (sdlc_dir / relative).is_file():
            findings.append(finding("missing_file", f"docs/sdlc/{relative}", "required by every phase"))
    for name in REQUIRED_FILES.get(phase, ()):
        path = sdlc_dir / phase / name
        if not path.is_file():
            findings.append(finding("missing_file", f"docs/sdlc/{phase}/{name}", f"required to exit {phase}"))
        elif name not in ALLOW_SHORT and path.stat().st_size < MIN_SUBSTANTIVE_BYTES:
            findings.append(finding("empty_file", f"docs/sdlc/{phase}/{name}", "file is effectively empty"))
    return findings


def check_placeholders(sdlc_dir: Path, phase: str) -> list[dict]:
    findings = []
    phase_dir = sdlc_dir / phase
    if not phase_dir.is_dir():
        return findings
    for path in sorted(phase_dir.rglob("*.md")):
        if "evidence" in path.relative_to(phase_dir).parts:
            continue
        relative = path.relative_to(sdlc_dir.parent.parent).as_posix()
        for line_no, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            match = PLACEHOLDER_PATTERN.search(line)
            if match:
                findings.append(
                    finding("placeholder", f"{relative}:{line_no}", f"unresolved placeholder: {match.group(0)!r}")
                )
    return findings


def check_acceptance_criteria(sdlc_dir: Path, phase: str) -> list[dict]:
    prefixes = ACCEPTANCE_REQUIRED_IN.get(phase)
    if not prefixes:
        return []

    findings = []
    phase_dir = sdlc_dir / phase
    for path in sorted(phase_dir.glob("*.md")):
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        relative = path.relative_to(sdlc_dir.parent.parent).as_posix()
        blocks: list[tuple[str, int, list[str]]] = []
        for line_no, line in enumerate(lines, 1):
            match = ID_HEADING_PATTERN.match(line)
            if match:
                blocks.append((line.strip(), line_no, []))
            elif blocks:
                blocks[-1][2].append(line)
        for heading, line_no, body in blocks:
            prefix = re.search(
                r"(?<![A-Za-z0-9])(REQ|NFR|DSN|TSK|UT|IT|ST|UAT)[-_]\d{1,4}(?![A-Za-z0-9])", heading
            ).group(1)
            if prefix in prefixes and not ACCEPTANCE_PATTERN.search("\n".join(body)):
                findings.append(
                    finding(
                        "missing_acceptance_criteria",
                        f"{relative}:{line_no}",
                        f"{heading} has no acceptance criterion (受入条件)",
                    )
                )
    return findings


def check_dod_section(sdlc_dir: Path, phase: str) -> list[dict]:
    dod = sdlc_dir / "00-kickoff" / "dod.md"
    if not dod.is_file():
        return []
    text = dod.read_text(encoding="utf-8", errors="ignore")
    if phase not in text:
        return [finding("missing_dod", "docs/sdlc/00-kickoff/dod.md", f"no DoD section for {phase}")]
    return []


LABELS = {
    "missing_file": "Missing artifact",
    "empty_file": "Empty artifact",
    "placeholder": "Unresolved placeholder",
    "missing_acceptance_criteria": "No acceptance criterion",
    "missing_dod": "No DoD for phase",
}


def write_evidence(out_dir: Path, report: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "artifact-consistency.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = [
        f"# 整合性検証 (Artifact Consistency) — {report['phase']}",
        "",
        f"- **Verdict**: {report['summary']['verdict']}",
        f"- **Generated**: {report['generated_at']}",
        f"- **Findings**: {report['summary']['findings']}",
        "",
    ]
    if report["findings"]:
        lines += ["| Finding | Where | Detail |", "|---|---|---|"]
        lines += [
            f"| {LABELS.get(f['type'], f['type'])} | `{f['where']}` | {f['detail']} |"
            for f in report["findings"]
        ]
    else:
        lines.append("All required artifacts exist, are filled in, and carry their acceptance criteria. ✅")
    (out_dir / "artifact-consistency.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Artifact consistency check.")
    parser.add_argument("--phase", required=True, help="e.g. 02-design")
    parser.add_argument("--root", default=".", help="project root (default: .)")
    parser.add_argument("--out", help="evidence dir (default: <root>/docs/sdlc/<phase>/evidence)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    sdlc_dir = root / "docs" / "sdlc"
    if not sdlc_dir.is_dir():
        print(f"error: {sdlc_dir} not found — run kickoff scaffolding first", file=sys.stderr)
        return 2

    findings = (
        check_presence(sdlc_dir, args.phase)
        + check_dod_section(sdlc_dir, args.phase)
        + check_placeholders(sdlc_dir, args.phase)
        + check_acceptance_criteria(sdlc_dir, args.phase)
    )

    report = {
        "phase": args.phase,
        "root": str(root),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "summary": {
            "findings": len(findings),
            "by_type": {t: sum(1 for f in findings if f["type"] == t) for t in {f["type"] for f in findings}},
            "verdict": "FAIL" if findings else "PASS",
        },
        "findings": findings,
    }

    out_dir = Path(args.out) if args.out else sdlc_dir / args.phase / "evidence"
    write_evidence(out_dir, report)

    for item in findings[:20]:
        print(f"❌ {LABELS.get(item['type'], item['type'])}: {item['where']} — {item['detail']}")
    if len(findings) > 20:
        print(f"… {len(findings) - 20} more")
    print(f"\nverdict: {report['summary']['verdict']}  →  {out_dir}/artifact-consistency.md")
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
