#!/usr/bin/env python3
"""Zero-tolerance pin gate (055 C1).

No file whose name carries baseline or pin may stand under
datamodel/requirements. A file that also holds a non-empty error list is
reported with that count.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def errors(data_root: str | Path | None = None) -> list[str]:
    root = Path(data_root).resolve() if data_root else c.ROOT
    directory = requirements_dir(root)
    if not directory.exists():
        return ["PIN-EMPTY: no datamodel/requirements directory under " + str(root)]
    out: list[str] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        tokens = [part for part in re.split(r"[-_.]", path.stem.lower()) if part]
        if "baseline" not in tokens and "pin" not in tokens:
            continue
        rel = path.relative_to(root).as_posix()
        out.append(f"PIN-EXISTS {rel}: no pin or baseline file may exist")
        try:
            import json as json_module
            data = json_module.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict) and data.get("errors"):
            out.append(f"PIN-NONEMPTY-ERRORS {rel}: {len(data['errors'])} recorded errors")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors(args.data_root)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
        print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
