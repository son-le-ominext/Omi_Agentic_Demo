#!/usr/bin/env python3
"""Run a phase's DoD checks and write machine-readable evidence.

Stack-agnostic: reads .sdlc/dod.json when present, otherwise detects the project's
own test/lint/typecheck/build commands from its manifests.

Usage:
    python3 run_checks.py --phase 03-build
    python3 run_checks.py --phase 03-build --list
    python3 run_checks.py --phase 01-requirements --only tests,lint --root /path/to/repo

Exit code 0 when every required check passed, 1 otherwise. A required check that
cannot run counts as a failure, never as a pass.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

OUTPUT_TAIL_LINES = 60
DEFAULT_TIMEOUT_S = 1800


def exists(root: Path, *names: str) -> bool:
    return any((root / name).exists() for name in names)


def glob_exists(root: Path, pattern: str) -> bool:
    return next(root.glob(pattern), None) is not None


def npm_scripts(root: Path) -> dict[str, str]:
    manifest = root / "package.json"
    if not manifest.is_file():
        return {}
    try:
        return json.loads(manifest.read_text(encoding="utf-8")).get("scripts", {}) or {}
    except (json.JSONDecodeError, OSError):
        return {}


def make_targets(root: Path) -> set[str]:
    makefile = next((root / name for name in ("Makefile", "makefile") if (root / name).is_file()), None)
    if makefile is None:
        return set()
    try:
        lines = makefile.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return set()
    return {
        line.split(":", 1)[0].strip()
        for line in lines
        if ":" in line and not line.startswith(("\t", " ", "#", ".")) and line.split(":", 1)[0].strip()
    }


def detect_checks(root: Path) -> list[dict]:
    """Detect check commands from whatever the project actually uses."""
    checks: list[dict] = []

    def add(name: str, cmd: str, required: bool = True, family: str = "tests") -> None:
        if not any(c["name"] == name for c in checks):
            checks.append({"name": name, "cmd": cmd, "required": required, "family": family})

    scripts = npm_scripts(root)
    if scripts:
        runner = "pnpm" if (root / "pnpm-lock.yaml").is_file() else "yarn" if (root / "yarn.lock").is_file() else "npm run"
        for script, name, family in (
            ("test", "tests", "tests"),
            ("lint", "lint", "consistency"),
            ("typecheck", "types", "consistency"),
            ("type-check", "types", "consistency"),
            ("build", "build", "consistency"),
        ):
            if script in scripts:
                add(name, f"{runner} {script}", family=family)

    if exists(root, "pyproject.toml", "setup.cfg", "setup.py", "requirements.txt", "pytest.ini", "tox.ini"):
        config_text = ""
        for name in ("pyproject.toml", "setup.cfg", "tox.ini"):
            path = root / name
            if path.is_file():
                config_text += path.read_text(encoding="utf-8", errors="ignore")
        add("tests", "pytest -q", family="tests")
        if "ruff" in config_text:
            add("lint", "ruff check .", family="consistency")
        elif "flake8" in config_text or (root / ".flake8").is_file():
            add("lint", "flake8 .", family="consistency")
        if "mypy" in config_text or (root / "mypy.ini").is_file():
            add("types", "mypy .", family="consistency")
        if "black" in config_text:
            add("format", "black --check .", required=False, family="consistency")

    if (root / "go.mod").is_file():
        add("tests", "go test ./...", family="tests")
        add("vet", "go vet ./...", family="consistency")

    if (root / "Cargo.toml").is_file():
        add("tests", "cargo test", family="tests")
        add("lint", "cargo clippy -- -D warnings", family="consistency")

    if (root / "pom.xml").is_file():
        add("tests", "mvn -B test", family="tests")
    elif glob_exists(root, "build.gradle*"):
        add("tests", "./gradlew test", family="tests")

    if (root / "composer.json").is_file():
        add("tests", "composer test", family="tests")

    if glob_exists(root, "*.sln") or glob_exists(root, "**/*.csproj"):
        add("tests", "dotnet test", family="tests")

    targets = make_targets(root)
    for target, name, family in (("test", "tests", "tests"), ("lint", "lint", "consistency"), ("check", "check", "consistency")):
        if target in targets:
            add(name, f"make {target}", family=family)

    return checks


def load_config(root: Path, config_path: Path | None, phase: str) -> tuple[list[dict], str]:
    path = config_path or (root / ".sdlc" / "dod.json")
    if not path.is_file():
        return detect_checks(root), "detected"
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        print(f"error: cannot read {path}: {error}", file=sys.stderr)
        sys.exit(2)
    phase_config = (config.get("phases") or {}).get(phase) or {}
    checks = phase_config.get("checks") or config.get("default_checks") or []
    if not checks:
        return detect_checks(root), "detected"
    for check in checks:
        check.setdefault("required", True)
        check.setdefault("family", "tests")
    return checks, f"config:{path}"


def command_available(cmd: str) -> bool:
    """Pre-flight check so a missing tool reports as 'unavailable', not a vague failure."""
    if any(token in cmd for token in ("&&", "||", ";", "|", "$(", "`")):
        return True  # composed shell command — let the shell resolve it
    parts = cmd.split()
    if not parts:
        return False
    executable = parts[0]
    if executable.startswith("./") or "/" in executable:
        return (Path(executable).exists() or shutil.which(executable) is not None)
    return shutil.which(executable) is not None


def run_check(check: dict, root: Path, timeout: int) -> dict:
    name, cmd = check["name"], check["cmd"]
    result = {
        "name": name,
        "cmd": cmd,
        "family": check.get("family", "tests"),
        "required": bool(check.get("required", True)),
    }
    if not command_available(cmd):
        result.update(
            status="unavailable",
            exit_code=None,
            duration_s=0.0,
            output_tail=f"executable not found on PATH: {cmd.split()[0]}",
        )
        return result

    started = time.monotonic()
    try:
        completed = subprocess.run(
            cmd,
            shell=True,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "CI": "1"},
        )
        output = (completed.stdout or "") + (completed.stderr or "")
        exit_code = completed.returncode
        status = "passed" if exit_code == 0 else "failed"
    except subprocess.TimeoutExpired:
        output, exit_code, status = f"timed out after {timeout}s", None, "failed"

    tail = "\n".join(output.splitlines()[-OUTPUT_TAIL_LINES:])
    result.update(
        status=status,
        exit_code=exit_code,
        duration_s=round(time.monotonic() - started, 2),
        output_tail=tail,
    )
    return result


def summarise(results: list[dict]) -> dict:
    blocking = [
        r for r in results if r["required"] and r["status"] in {"failed", "unavailable"}
    ]
    return {
        "total": len(results),
        "passed": sum(1 for r in results if r["status"] == "passed"),
        "failed": sum(1 for r in results if r["status"] == "failed"),
        "unavailable": sum(1 for r in results if r["status"] == "unavailable"),
        "blocking": [r["name"] for r in blocking],
        "verdict": "FAIL" if blocking else "PASS",
    }


ICONS = {"passed": "✅", "failed": "❌", "unavailable": "⚠️"}


def write_evidence(out_dir: Path, report: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "machine-verification.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    summary = report["summary"]
    lines = [
        f"# 機械検証 (Machine Verification) — {report['phase']}",
        "",
        f"- **Verdict**: {summary['verdict']}",
        f"- **Generated**: {report['generated_at']}",
        f"- **Check source**: {report['check_source']}",
        f"- **Result**: {summary['passed']} passed, {summary['failed']} failed, "
        f"{summary['unavailable']} unavailable of {summary['total']}",
        "",
        "| Check | Family | Required | Result | Exit | Duration |",
        "|---|---|---|---|---|---|",
    ]
    for r in report["checks"]:
        icon = ICONS.get(r["status"], "?")
        lines.append(
            f"| `{r['name']}` | {r['family']} | {'yes' if r['required'] else 'no'} | "
            f"{icon} {r['status']} | {r['exit_code']} | {r['duration_s']}s |"
        )
    failures = [r for r in report["checks"] if r["status"] != "passed"]
    if failures:
        lines += ["", "## Failure output"]
        for r in failures:
            lines += ["", f"### {r['name']} — `{r['cmd']}`", "", "```", r["output_tail"], "```"]
    (out_dir / "machine-verification.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run DoD checks and write evidence.")
    parser.add_argument("--phase", required=True, help="e.g. 03-build")
    parser.add_argument("--root", default=".", help="project root (default: .)")
    parser.add_argument("--config", help="path to dod.json (default: <root>/.sdlc/dod.json)")
    parser.add_argument("--out", help="evidence dir (default: <root>/docs/sdlc/<phase>/evidence)")
    parser.add_argument("--only", help="comma-separated check names to run")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_S, help="per-check timeout in seconds")
    parser.add_argument("--list", action="store_true", help="print resolved checks and exit")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: root not found: {root}", file=sys.stderr)
        return 2

    checks, source = load_config(root, Path(args.config) if args.config else None, args.phase)
    if args.only:
        wanted = {name.strip() for name in args.only.split(",")}
        checks = [c for c in checks if c["name"] in wanted]

    if args.list:
        print(f"check source: {source}")
        for c in checks:
            print(f"  {c['name']:<10} {'required' if c['required'] else 'optional':<9} {c['cmd']}")
        if not checks:
            print("  (none detected — add .sdlc/dod.json)")
        return 0

    if not checks:
        print(
            "error: no checks resolved. Define them in .sdlc/dod.json — "
            "an unverifiable phase cannot pass its DoD.",
            file=sys.stderr,
        )
        return 2

    if source == "detected":
        print(
            "note: no .sdlc/dod.json for this phase — running commands detected from the "
            "project's own manifests. Add .sdlc/dod.json to pin the real CI commands.",
            file=sys.stderr,
        )

    results = [run_check(c, root, args.timeout) for c in checks]
    report = {
        "phase": args.phase,
        "root": str(root),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "check_source": source,
        "summary": summarise(results),
        "checks": results,
    }

    out_dir = Path(args.out) if args.out else root / "docs" / "sdlc" / args.phase / "evidence"
    write_evidence(out_dir, report)

    summary = report["summary"]
    for r in results:
        print(f"{ICONS.get(r['status'], '?')} {r['name']}: {r['status']} ({r['duration_s']}s)")
    print(f"\nverdict: {summary['verdict']}  →  {out_dir}/machine-verification.md")
    if summary["blocking"]:
        print(f"blocking: {', '.join(summary['blocking'])}")
    return 0 if summary["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
