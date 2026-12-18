#!/usr/bin/env python3
"""Check the hunt rank docs example and its promotion round trip.

The structural tokens stand, but they are no longer the whole check: the gate
also runs the built example and diffs its report against the recorded expected
file, so a promotion token that stands only in a comment or an expected file
that drifts from the real run both exit 1. The recorded values stay as
recorded; the version line and the benchmark timings are the only fields a
live run answers differently.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

SOURCE = "example/docs/hunt_rank.cpp"
EXPECTED = "example/docs/hunt_rank.expected"
EXAMPLE_CMAKE = "example/CMakeLists.txt"
PROMOTION = "toCounterSet"
PROMOTED_LINE = "hunt_rank: promoted"
RUN_TOKENS = ("run_docs_", "example_run")
BEGIN_MARKER = "# sg-example:begin report"
END_MARKER = "# sg-example:end report"
VERSION_LINE = re.compile(r"^speedgun-ng \S+ build=\S+$")


def _example_binary(root: Path) -> Path:
    override = os.environ.get("SG_HUNT_RANK_EXAMPLE_BIN", "")
    if override:
        return Path(override)
    build_dir = os.environ.get("SG_BUILD_DIR", "") or os.environ.get("RDCT_BUILD_DIR", "")
    base = Path(build_dir) if build_dir else root / "build"
    return base / "example" / "docs_hunt_rank"


def _report_lines(text: str) -> list[str]:
    lines = text.splitlines()
    start = next((index for index, line in enumerate(lines)
                  if line.strip() == BEGIN_MARKER), None)
    end = next((index for index, line in enumerate(lines)
                if line.strip() == END_MARKER), None)
    body = lines if start is None or end is None or end < start else lines[start + 1:end]
    return [line for line in body if line.strip()]


def _kind(line: str) -> str:
    if VERSION_LINE.match(line):
        return "version"
    if line.startswith("bmHunt/"):
        return "bench"
    return "fixed"


def _diff_findings(expected_lines: list[str], actual: str) -> list[str]:
    lines = [line for line in actual.splitlines() if line.strip()]
    e_version = [line for line in expected_lines if _kind(line) == "version"]
    a_version = [line for line in lines if _kind(line) == "version"]
    e_bench = [line for line in expected_lines if _kind(line) == "bench"]
    a_bench = [line for line in lines if _kind(line) == "bench"]
    e_fixed = [line for line in expected_lines if _kind(line) == "fixed"]
    a_fixed = [line for line in lines if _kind(line) == "fixed"]
    findings: list[str] = []
    if len(e_version) != len(a_version) or len(e_bench) != len(a_bench):
        findings.append(f"the run report holds {len(a_version)} version and {len(a_bench)}"
                        f" benchmark lines; the record holds {len(e_version)} and {len(e_bench)}")
    for number, (recorded, run) in enumerate(
            zip((line.split()[0] for line in e_bench),
                (line.split()[0] for line in a_bench)), 1):
        if recorded != run:
            findings.append(f"benchmark line {number}: the run answers {run}"
                            f" and the record holds {recorded}")
    if e_fixed != a_fixed:
        missing = [line for line in e_fixed if line not in a_fixed]
        extra = [line for line in a_fixed if line not in e_fixed]
        if missing or extra:
            for line in missing:
                findings.append(f"the record holds '{line[:70]}' and the run does not answer it")
            for line in extra:
                findings.append(f"the run answers '{line[:70]}' and the record does not hold it")
        else:
            findings.append("the recorded report lines and the run lines differ in order")
    return findings


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: hunt_rank_example_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    source = root / SOURCE
    if not source.is_file():
        findings.append(f"{SOURCE} is missing")
    else:
        text = source.read_text(encoding="utf-8", errors="ignore")
        for token in ("speedgunMain", PROMOTION, PROMOTED_LINE):
            if token not in text:
                findings.append(f"{SOURCE} lacks {token}")
    expected = root / EXPECTED
    if not expected.is_file():
        findings.append(f"{EXPECTED} is missing")
    elif PROMOTED_LINE not in expected.read_text(encoding="utf-8", errors="ignore"):
        findings.append(f"{EXPECTED} lacks {PROMOTED_LINE}")
    example_cmake = root / EXAMPLE_CMAKE
    if not example_cmake.is_file():
        findings.append(f"{EXAMPLE_CMAKE} is missing")
    else:
        cmake_text = example_cmake.read_text(encoding="utf-8", errors="ignore")
        for token in RUN_TOKENS:
            if token not in cmake_text:
                findings.append(f"{EXAMPLE_CMAKE} lacks {token}")
    binary = _example_binary(root)
    if not binary.is_file():
        findings.append(f"the example binary is missing: {binary};"
                        " build the docs_hunt_rank target first")
    elif expected.is_file():
        try:
            run = subprocess.run([str(binary), "--min-time=0.01"],
                                 capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            run = None
            findings.append("the example run times out")
        if run is not None:
            if run.returncode != 0:
                findings.append(f"the example run exits {run.returncode}")
            else:
                recorded = _report_lines(expected.read_text(encoding="utf-8", errors="ignore"))
                findings.extend(_diff_findings(recorded, run.stdout))
    if findings:
        print("the hunt rank example is incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
