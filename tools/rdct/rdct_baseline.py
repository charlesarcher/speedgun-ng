"""Baseline ratchet for RDCT validation errors."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c
import rdct_validate as rv
import rdct_hierarchy as rh
import rdct_usecases as ru
import rdct_design as rd

BASELINE = c.REQUIREMENTS / "baseline" / "validate_requirements_baseline.json"


def collect() -> list[str]:
    lines = []
    lines.extend(rv.errors())
    lines.extend(rh.errors())
    lines.extend(ru.errors())
    lines.extend(rd.errors())
    try:
        import rdct_prose as rp
        lines.extend(rp.errors())
    except Exception as exc:
        lines.append(f"PROSE-CHECK-ERROR: {exc}")
    return sorted(set(lines))


def collect_for(prefix: str) -> list[str]:
    if prefix.startswith("REQ-"):
        return rv.errors(prefix)
    if prefix.startswith("CHAIN"):
        return rh.errors()
    if prefix.startswith("UC-"):
        return ru.errors()
    if prefix.startswith("PROSE-"):
        import rdct_prose as rp
        return rp.errors()
    return collect()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--filter", default="")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    current = [e for e in collect_for(args.filter) if e.startswith(args.filter)]
    if args.format == "json":
        print(json.dumps({"errors": current, "count": len(current)}, indent=2))
    else:
        for line in current:
            print(line)
    return 0 if not current else 1


if __name__ == "__main__":
    raise SystemExit(main())
