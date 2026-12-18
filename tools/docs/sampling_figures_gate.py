#!/usr/bin/env python3
"""Check the overhead page carries both gated sampling figures within five percent.

Reads <root>/docs/pages/counters-overhead.md. The page carries the library
sampling path and gated core PMU group rows, and the last two runs of each
figure stay within five percent. Exit 0 clean, 1 with a finding, 2 on a
usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path

PAGE = "docs/pages/counters-overhead.md"
NAMES = ("library sampling path", "gated core PMU group")
PERCENT = 5.0


def _medians(text: str) -> dict[str, tuple[float, float]]:
    values: dict[str, list[float]] = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 5 or not cells[2].endswith(" t"):
            continue
        name = cells[0]
        if name not in NAMES:
            continue
        values.setdefault(name, []).append(float(cells[2][:-2]))
    return {name: (items[-2], items[-1]) for name, items in values.items()
            if len(items) >= 2}


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: sampling_figures_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / PAGE
    if not path.is_file():
        print(f"sampling_figures_gate: {path} is missing", file=sys.stderr)
        return 2
    pairs = _medians(path.read_text(encoding="utf-8", errors="ignore"))
    findings = []
    if len(pairs) != len(NAMES):
        findings.append(f"the overhead page carries {len(pairs)} gated figures, not {len(NAMES)}")
    for name, (baseline, current) in pairs.items():
        if baseline == 0:
            continue
        move = abs(current - baseline) / abs(baseline) * 100.0
        if move > PERCENT:
            findings.append(f"figure {name} moved {move:.1f} percent")
    if findings:
        print("; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
