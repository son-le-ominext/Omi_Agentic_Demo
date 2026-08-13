#!/usr/bin/env python3
"""All-item traceability check (トレーサビリティ全件チェック) for the Omi Agentic SDLC.

Reads the RTM at docs/sdlc/01-requirements/traceability.md, then verifies for the
current phase that every requirement is linked downstream, every referenced ID
actually exists in the repository, implementation IDs are anchored in code or
tests, and nothing exists outside the RTM.

Usage:
    python3 check_traceability.py --phase 03-build
    python3 check_traceability.py --phase 05-uat-delivery --root /path/to/repo

Exit code 0 when there are no gaps, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# Underscores count as delimiters so IDs embedded in identifiers match:
# "test_login_lockout_UT_018" -> UT-018
ID_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(REQ|NFR|DSN|ADR|TSK|UT|IT|ST|UAT|DEF)[-_](\d{1,4})(?![A-Za-z0-9])"
)

RTM_PREFIXES = {"REQ", "NFR", "DSN", "TSK", "UT", "IT", "ST", "UAT"}
CODE_ANCHORED_PREFIXES = {"TSK", "UT", "IT", "ST"}

COLUMNS = ("id", "title", "design", "tasks", "unit", "integration", "uat", "status")

# Columns each row type must have filled, by the phase that has been reached.
REQUIRED_BY_PHASE = {
    "01-requirements": {"REQ": (), "NFR": ()},
    "02-design": {"REQ": ("design",), "NFR": ("design",)},
    "03-build": {"REQ": ("design", "tasks", "unit"), "NFR": ("design", "tasks")},
    "04-integration-test": {
        "REQ": ("design", "tasks", "unit", "integration"),
        "NFR": ("design", "tasks", "integration"),
    },
    "05-uat-delivery": {
        "REQ": ("design", "tasks", "unit", "integration", "uat"),
        "NFR": ("design", "tasks", "integration"),
    },
}

IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env", "__pycache__",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", "dist", "build", "target",
    "coverage", "htmlcov", ".next", ".nuxt", "vendor", ".gradle", ".idea", ".tox",
    # Framework skill/templates ship example IDs (REQ-014, UT-018, …) that must not
    # pollute product RTM orphan detection.
    ".cursor", ".claude",
}
IGNORE_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".pdf", ".zip", ".gz", ".tar",
    ".jar", ".class", ".so", ".dylib", ".dll", ".exe", ".bin", ".lock", ".woff",
    ".woff2", ".ttf", ".mp4", ".mp3", ".xlsx", ".docx", ".pptx",
}
MAX_FILE_BYTES = 2_000_000


def canonical(prefix: str, number: str) -> str:
    return f"{prefix}-{int(number)}"


def display(prefix: str, number: str) -> str:
    return f"{prefix}-{number}"


def parse_rtm(rtm_path: Path) -> tuple[list[dict], list[dict]]:
    """Return (rows, gaps-found-while-parsing)."""
    gaps: list[dict] = []
    if not rtm_path.is_file():
        return [], [{"type": "missing_rtm", "id": "-", "detail": f"RTM not found: {rtm_path}"}]

    rows: list[dict] = []
    seen: dict[str, int] = {}
    for line_no, raw in enumerate(rtm_path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < len(COLUMNS) or not ID_PATTERN.fullmatch(cells[0]):
            continue

        row = dict(zip(COLUMNS, cells[: len(COLUMNS)]))
        row["line"] = line_no
        match = ID_PATTERN.fullmatch(row["id"])
        row["prefix"] = match.group(1)
        row["key"] = canonical(match.group(1), match.group(2))

        if row["key"] in seen:
            gaps.append({
                "type": "duplicate_id",
                "id": row["id"],
                "detail": f"declared on lines {seen[row['key']]} and {line_no}",
            })
        seen[row["key"]] = line_no
        rows.append(row)

    if not rows:
        gaps.append({
            "type": "empty_rtm",
            "id": "-",
            "detail": f"no parsable RTM rows in {rtm_path} — check the column order",
        })
    return rows, gaps


def cell_ids(cell: str) -> list[tuple[str, str]]:
    if cell in {"", "—", "-", "–", "N/A", "n/a", "TBD"}:
        return []
    return [(m.group(1), m.group(2)) for m in ID_PATTERN.finditer(cell)]


def scan_repository(root: Path) -> tuple[dict[str, list[str]], dict[str, str]]:
    """Map canonical ID -> locations, plus canonical ID -> as-written form."""
    index: dict[str, list[str]] = defaultdict(list)
    written: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS and not d.startswith(".venv")]
        # Machine-written evidence quotes IDs; indexing it would make the report
        # find its own output on the next run.
        if Path(dirpath).relative_to(root).as_posix().startswith("docs/sdlc"):
            dirnames[:] = [d for d in dirnames if d != "evidence"]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() in IGNORE_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            relative = path.relative_to(root).as_posix()
            for line_no, line in enumerate(text.splitlines(), 1):
                for match in ID_PATTERN.finditer(line):
                    key = canonical(match.group(1), match.group(2))
                    index[key].append(f"{relative}:{line_no}")
                    written.setdefault(key, display(match.group(1), match.group(2)))
    return index, written


def outside_sdlc_docs(locations: list[str]) -> list[str]:
    return [loc for loc in locations if not loc.startswith("docs/sdlc/")]


def check(rows: list[dict], index: dict[str, list[str]], written: dict[str, str], phase: str) -> list[dict]:
    gaps: list[dict] = []
    requirements = REQUIRED_BY_PHASE.get(phase, REQUIRED_BY_PHASE["05-uat-delivery"])
    declared: set[str] = set()

    for row in rows:
        if row["status"].lower().startswith("withdrawn"):
            declared.add(row["key"])
            continue
        declared.add(row["key"])

        for column in requirements.get(row["prefix"], ()):
            if not cell_ids(row.get(column, "")):
                gaps.append({
                    "type": "missing_link",
                    "id": row["id"],
                    "detail": f"'{column}' is empty at phase {phase} (RTM line {row['line']})",
                })

        for column in ("design", "tasks", "unit", "integration", "uat"):
            for prefix, number in cell_ids(row.get(column, "")):
                key = canonical(prefix, number)
                declared.add(key)
                locations = index.get(key, [])
                if not locations:
                    gaps.append({
                        "type": "missing_reference",
                        "id": display(prefix, number),
                        "detail": f"referenced by {row['id']} but found nowhere in the repository",
                    })
                elif prefix in CODE_ANCHORED_PREFIXES and not outside_sdlc_docs(locations):
                    gaps.append({
                        "type": "not_anchored_in_code",
                        "id": display(prefix, number),
                        "detail": f"only appears in docs/sdlc/ — tag the code or test with {display(prefix, number)}",
                    })

    for key, locations in sorted(index.items()):
        prefix = key.split("-", 1)[0]
        if prefix in RTM_PREFIXES and key not in declared:
            gaps.append({
                "type": "orphan_id",
                "id": written.get(key, key),
                "detail": f"used at {locations[0]} but not declared in the RTM",
            })

    return gaps


GAP_LABELS = {
    "missing_rtm": "RTM missing",
    "empty_rtm": "RTM unparsable",
    "duplicate_id": "Duplicate ID",
    "missing_link": "Missing downstream link",
    "missing_reference": "Referenced ID does not exist",
    "not_anchored_in_code": "Not anchored in code",
    "orphan_id": "Orphan ID (outside RTM)",
}


def write_evidence(out_dir: Path, report: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "traceability.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    summary = report["summary"]
    lines = [
        f"# トレーサビリティ検証 (Traceability) — {report['phase']}",
        "",
        f"- **Verdict**: {summary['verdict']}",
        f"- **Generated**: {report['generated_at']}",
        f"- **RTM**: {report['rtm']}",
        f"- **Rows checked**: {summary['rows']} (all items, no sampling)",
        f"- **Gaps**: {summary['gaps']}",
        "",
    ]
    if report["gaps"]:
        lines += ["| Gap | ID | Detail |", "|---|---|---|"]
        lines += [
            f"| {GAP_LABELS.get(g['type'], g['type'])} | `{g['id']}` | {g['detail']} |"
            for g in report["gaps"]
        ]
    else:
        lines.append("Every requirement is linked end to end and every ID resolves. ✅")
    (out_dir / "traceability.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="All-item traceability check.")
    parser.add_argument("--phase", required=True, help="e.g. 03-build")
    parser.add_argument("--root", default=".", help="project root (default: .)")
    parser.add_argument("--rtm", help="path to the RTM (default: <root>/docs/sdlc/01-requirements/traceability.md)")
    parser.add_argument("--out", help="evidence dir (default: <root>/docs/sdlc/<phase>/evidence)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: root not found: {root}", file=sys.stderr)
        return 2

    rtm_path = Path(args.rtm) if args.rtm else root / "docs" / "sdlc" / "01-requirements" / "traceability.md"
    rows, gaps = parse_rtm(rtm_path)
    if rows:
        index, written = scan_repository(root)
        gaps += check(rows, index, written, args.phase)

    report = {
        "phase": args.phase,
        "root": str(root),
        "rtm": str(rtm_path),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "summary": {
            "rows": len(rows),
            "gaps": len(gaps),
            "by_type": {t: sum(1 for g in gaps if g["type"] == t) for t in {g["type"] for g in gaps}},
            "verdict": "FAIL" if gaps else "PASS",
        },
        "gaps": gaps,
    }

    out_dir = Path(args.out) if args.out else root / "docs" / "sdlc" / args.phase / "evidence"
    write_evidence(out_dir, report)

    for gap in gaps[:20]:
        print(f"❌ {GAP_LABELS.get(gap['type'], gap['type'])}: {gap['id']} — {gap['detail']}")
    if len(gaps) > 20:
        print(f"… {len(gaps) - 20} more")
    print(
        f"\nverdict: {report['summary']['verdict']} "
        f"({len(rows)} rows, {len(gaps)} gaps)  →  {out_dir}/traceability.md"
    )
    return 0 if not gaps else 1


if __name__ == "__main__":
    sys.exit(main())
