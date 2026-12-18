#!/usr/bin/env python3
"""Check the counter acceptance wording in the option table and guide pages.

Reads <root>/source/harness/options.cpp, <root>/README.md, and
<root>/docs/pages/harness.md. The option description, README counter row, and
guide counter section each name raw event code acceptance and the hunter
refusal. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path

OBSERVABLE = "raw event code"
REFUSALS = ("refuses raw", "refusing raw")
OPTIONS_MARKER = "--hunt refuses raw codes"
README_PREFIX = "| `--counter` |"
GUIDE_MARKER = "`--counter` names one catalog"
GUIDE_ROW = "| `counter` |"


def text_ok(text: str) -> bool:
    return OBSERVABLE in text and any(word in text for word in REFUSALS)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: counter_acceptance_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    options_path = root / "source" / "harness" / "options.cpp"
    if not options_path.is_file():
        findings.append("source/harness/options.cpp is missing")
    else:
        options = options_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        line = next((item for item in options if OPTIONS_MARKER in item), "")
        if not line:
            findings.append("source/harness/options.cpp lacks --hunt refuses raw codes")
        elif not text_ok(line):
            findings.append("source/harness/options.cpp counter description omits raw event code or hunter refusal")
    readme_path = root / "README.md"
    if not readme_path.is_file():
        findings.append("README.md is missing")
    else:
        readme = readme_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        row = next((item for item in readme if item.startswith(README_PREFIX)), "")
        if not row:
            findings.append("README.md lacks | `--counter` | row")
        elif not text_ok(row):
            findings.append("README.md --counter row omits raw event code or hunter refusal")
    guide_path = root / "docs" / "pages" / "harness.md"
    if not guide_path.is_file():
        findings.append("docs/pages/harness.md is missing")
    else:
        guide_lines = guide_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        start = next((i for i, line in enumerate(guide_lines)
                      if line.startswith(GUIDE_MARKER)), -1)
        guide_prose = " ".join(guide_lines[start:start + 8]) if start >= 0 else ""
        guide_row = next((line for line in guide_lines if line.startswith(GUIDE_ROW)), "")
        guide = guide_prose + " " + guide_row
        if start < 0 or not guide_row:
            findings.append("docs/pages/harness.md lacks the counter section or counter option row")
        elif not text_ok(guide):
            findings.append("docs/pages/harness.md counter section omits raw event code or hunter refusal")
    if findings:
        print("counter acceptance docs are incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
