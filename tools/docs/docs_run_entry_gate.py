#!/usr/bin/env python3
"""Check every docs example runs through speedgunMain and an example run target.

Reads <root>/example/docs/*.cpp and <root>/example/CMakeLists.txt. Every
source names speedgunMain; the build file carries add_docs_example, run_docs_,
and run-examples, and no docs_snippets target. Exit 0 clean, 1 with a finding,
2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: docs_run_entry_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    docs_dir = root / "example" / "docs"
    sources = sorted(docs_dir.glob("*.cpp")) if docs_dir.is_dir() else []
    if not sources:
        findings.append("example/docs holds no .cpp source")
    for path in sources:
        if "speedgunMain" not in path.read_text(encoding="utf-8", errors="ignore"):
            findings.append(f"{path.relative_to(root)} lacks speedgunMain")
    cmake = root / "example" / "CMakeLists.txt"
    if not cmake.is_file():
        findings.append("example/CMakeLists.txt is missing")
    else:
        text = cmake.read_text(encoding="utf-8", errors="ignore")
        for token in ("add_docs_example", "run_docs_", "run-examples"):
            if token not in text:
                findings.append(f"example/CMakeLists.txt lacks {token}")
        if "docs_snippets" in text:
            findings.append("example/CMakeLists.txt carries docs_snippets")
    if findings:
        print("the docs example run entry is incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
