#!/usr/bin/env python3
"""Check the HdrHistogram_c bracket options and its build tree.

Reads <root>/CMakeLists.txt and the <root>/build/_hdrhistogram tree. The
import_hdrhistogram bracket consumes the tree with add_subdirectory and
EXCLUDE_FROM_ALL, switches off shared, program, and install options, and the
build tree holds a static archive with no shared library. Exit 0 clean, 1 with
a finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path

REQUIRED = (
    "add_subdirectory(",
    "EXCLUDE_FROM_ALL",
    "set(BUILD_SHARED_LIBS OFF)",
    "set(HDR_HISTOGRAM_BUILD_SHARED OFF)",
    "set(HDR_HISTOGRAM_BUILD_STATIC ON)",
    "set(HDR_HISTOGRAM_INSTALL_SHARED OFF)",
    "set(HDR_HISTOGRAM_INSTALL_STATIC OFF)",
    "set(HDR_HISTOGRAM_BUILD_PROGRAMS OFF)",
)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) not in (1, 2):
        print("usage: hdrhistogram_bracket_options_gate.py <root> [<build>]",
              file=sys.stderr)
        return 2
    root = Path(args[0])
    build = Path(args[1]) if len(args) == 2 else root / "build"
    findings: list[str] = []
    cmake = root / "CMakeLists.txt"
    if not cmake.is_file():
        findings.append("CMakeLists.txt is missing")
    else:
        text = cmake.read_text(encoding="utf-8", errors="ignore")
        start = text.find("function(import_hdrhistogram)")
        end = text.find("endfunction()", start) if start >= 0 else -1
        bracket = text[start:end + 13] if start >= 0 and end > start else ""
        if not bracket:
            findings.append("CMakeLists.txt lacks function(import_hdrhistogram)")
        else:
            for token in REQUIRED:
                if token not in bracket:
                    findings.append(f"import_hdrhistogram bracket lacks {token}")
            if "set(HDR_LOG_REQUIRED OFF)" in bracket:
                findings.append("import_hdrhistogram bracket disables HDR_LOG_REQUIRED")
    build_dir = build / "_hdrhistogram"
    if not build_dir.is_dir():
        findings.append("build/_hdrhistogram is missing")
        contents: list[str] = []
        archive = None
    else:
        contents = sorted(path.name for path in build_dir.iterdir())
        archives = sorted(build_dir.rglob("*hdr_histogram*.a"))
        archive = archives[0] if archives else None
        if archive is None:
            findings.append("build/_hdrhistogram holds no static hdr_histogram archive")
        shared = list(build_dir.rglob("*.so")) + list(build_dir.rglob("*.dylib"))
        if shared:
            findings.append("build/_hdrhistogram holds a shared library")
    print(f"hdrhistogram bracket build directory: {build_dir}")
    print(f"hdrhistogram bracket contents: {', '.join(contents)}")
    print(f"hdrhistogram bracket static archive: {archive}")
    if findings:
        print("the hdrhistogram bracket options are incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
