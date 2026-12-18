#!/usr/bin/env python3
"""Refuse a contract registry entry with no enforcement function.

Reads <root>/tools/dbc/macros.yaml and exits 1 when the registry is empty or
holds an entry without an enforcement_function. Every contract macro maps to
one enforcement function, so a mapping without one cannot decide enforcement.
Exit 2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover - environment guard
    sys.stderr.write(
        "the contracts registry gate needs the uv environment; run uv sync: "
        f"{exc}\n"
    )
    raise SystemExit(2) from exc


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: contracts_registry_gate.py <root>", file=sys.stderr)
        return 2
    registry = Path(args[0]) / "tools" / "dbc" / "macros.yaml"
    if not registry.is_file():
        print(f"contracts_registry_gate: {registry} is missing", file=sys.stderr)
        return 2
    try:
        data = yaml.safe_load(registry.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"contracts_registry_gate: {registry} is not valid YAML: {exc}",
              file=sys.stderr)
        return 2
    if not data:
        print("the contract registry holds no entries")
        return 1
    missing = [entry.get("macro", "?") for entry in data
               if "enforcement_function" not in entry]
    if missing:
        print("registry entries carry no enforcement_function: "
              + ", ".join(str(name) for name in missing))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
