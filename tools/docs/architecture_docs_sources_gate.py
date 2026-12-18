#!/usr/bin/env python3
"""Check the documentation build reads checked-in documentation sources.

Reads <root>/docs/Doxyfile.in, <root>/docs/conf.py.in, <root>/docs/pages/*.md,
and <root>/cmake/docs.cmake. The Doxyfile names docs/pages, the configuration
file exists, the pages carry Markdown, and the build file declares a custom
target. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: architecture_docs_sources_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    doxyfile = root / "docs" / "Doxyfile.in"
    if not doxyfile.is_file():
        findings.append("docs/Doxyfile.in is missing")
    elif "docs/pages" not in doxyfile.read_text(encoding="utf-8", errors="ignore"):
        findings.append("docs/Doxyfile.in does not read docs/pages")
    if not (root / "docs" / "conf.py.in").is_file():
        findings.append("docs/conf.py.in is missing")
    pages_dir = root / "docs" / "pages"
    pages = sorted(pages_dir.glob("*.md")) if pages_dir.is_dir() else []
    if not pages:
        findings.append("docs/pages holds no Markdown source")
    docs_cmake = root / "cmake" / "docs.cmake"
    if not docs_cmake.is_file():
        findings.append("cmake/docs.cmake is missing")
    elif "add_custom_target(" not in docs_cmake.read_text(encoding="utf-8", errors="ignore"):
        findings.append("cmake/docs.cmake declares no add_custom_target(")
    if findings:
        print("the documentation sources are incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
