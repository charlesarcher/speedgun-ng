#!/usr/bin/env python3
"""Scan hunt and graph test sources for sleeps, clocks, and kernel events.

Reads <root>/test/source/harness_hunt*.cpp and harness_graph*.cpp. A sleep
or clock token in sleep_scan.PATTERN, or a perf_event_open call, is a
finding. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sleep_scan

KERNEL_EVENT = re.compile(r"perf_event_open\s*\(|SYS_perf_event_open")


def scan_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    findings = []
    if sleep_scan.PATTERN.search(text):
        findings.append(f"{path.name}: sleep or clock token")
    if KERNEL_EVENT.search(text):
        findings.append(f"{path.name}: kernel event call")
    return findings


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: hunt_event_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if (root / "sources").is_dir():
        sources = sorted(path for path in (root / "sources").iterdir()
                         if path.is_file())
    else:
        sources = sorted((root / "test" / "source").glob("harness_hunt*.cpp"))
        sources += sorted((root / "test" / "source").glob("harness_graph*.cpp"))
    if not sources:
        print(f"hunt_event_gate: no hunt or graph test sources in {root}", file=sys.stderr)
        return 2
    findings = []
    for path in sources:
        findings += scan_file(path)
    for finding in findings:
        print(finding)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
