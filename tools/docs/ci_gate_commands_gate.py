#!/usr/bin/env python3
"""Check the CI workflow runs the required gate commands.

Reads <root>/.github/workflows/ci.yml. The lint, prose-lint, and
static-analysis jobs name every format, spell, drift, time-source, prose,
clang-tidy, and cppcheck command. Exit 0 clean, 1 with a finding, 2 on a usage
or parse error.
"""
from __future__ import annotations

import sys
from pathlib import Path

REQUIRED = {
    "lint": ("cmake/lint.cmake", "cmake/spell.cmake",
             "tools/docs/example_drift.py", "test/time_source_gate.sh"),
    "prose-lint": ("cmake/prose_lint.cmake",
                   '-D PYTHON_COMMAND="$PWD/.venv/bin/python"'),
    "static-analysis": ("clang-tidy", "cppcheck"),
}


def job_text(jobs: dict, name: str) -> str:
    return "\n".join(str(step.get("run") or "")
                     for step in ((jobs.get(name) or {}).get("steps") or []))


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: ci_gate_commands_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / ".github" / "workflows" / "ci.yml"
    if not path.is_file():
        print(f"ci_gate_commands_gate: {path} is missing", file=sys.stderr)
        return 2
    import yaml
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"ci_gate_commands_gate: {path} is not valid YAML: {exc}", file=sys.stderr)
        return 2
    jobs = data.get("jobs") if isinstance(data, dict) else None
    if not isinstance(jobs, dict):
        jobs = {}
    findings: list[str] = []
    for name, tokens in REQUIRED.items():
        text = job_text(jobs, name)
        for token in tokens:
            if token not in text:
                findings.append(f"{name} job omits {token}")
    if findings:
        print("the CI workflow is missing gate commands: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
