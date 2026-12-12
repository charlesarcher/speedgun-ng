#!/usr/bin/env python3
"""Validate the process requirement file.

A process row is an obligation on the lane, not an EARS requirement. It
must not repeat an EARS requirement id, it must carry a statement, and its
verification method and criteria must be concrete. The gate has no deciding
case requirement because a process row is outside the EARS requirement
coverage denominator.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

PROCESS_METHODS = {"script_gate", "inspection", "analysis", "demonstration", "measurement"}
TEMPLATE = ("cited source file", "exercises", "golden example")
DEFAULT_PATH = Path("specs/055-rdct-upgrade/process-requirements.yaml")


def load(path: Path):
    import yaml
    if not path.exists():
        return None
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def product_ids(root: Path) -> set[str]:
    out: set[str] = set()
    for path in sorted((root / "datamodel" / "requirements").rglob("*.yaml")):
        try:
            data = c.load_yaml(path)
        except Exception:
            continue
        if isinstance(data, dict) and "metadata" in data:
            for rec in data.get("requirements") or []:
                if isinstance(rec, dict) and rec.get("id"):
                    out.add(str(rec["id"]))
    return out


def errors(path: Path, root: Path) -> list[str]:
    data = load(path)
    if not isinstance(data, dict):
        return [f"PROCESS-EMPTY {path}: no process document"]
    meta = data.get("metadata") or {}
    if meta.get("kind") != "process":
        return [f"PROCESS-KIND {path}: metadata.kind is not process"]
    rows = data.get("requirements")
    if not isinstance(rows, list) or not rows:
        return [f"PROCESS-EMPTY {path}: no process requirements"]
    product = product_ids(root)
    seen: set[str] = set()
    out: list[str] = []
    for rec in rows:
        if not isinstance(rec, dict):
            out.append(f"PROCESS-FORM {path}: a requirement is not an object")
            continue
        rid = str(rec.get("id") or "<missing>")
        if rid == "<missing>":
            out.append(f"PROCESS-ID {path}: a requirement has no id")
            continue
        if rid in seen:
            out.append(f"PROCESS-DUPLICATE {rid}: id appears more than once in the process file")
        seen.add(rid)
        if rid in product:
            out.append(f"PROCESS-PRODUCT {rid}: id also exists in the product store")
        if not c.ID_RE.match(rid):
            out.append(f"PROCESS-ID {rid}: invalid id")
        statement = str(rec.get("statement") or "").strip()
        if not statement:
            out.append(f"PROCESS-STATEMENT {rid}: statement is empty")
        verification = rec.get("verification") or {}
        method = verification.get("method")
        if method not in PROCESS_METHODS:
            out.append(f"PROCESS-METHOD {rid}: method {method!r} is not a process method")
        criteria = str(verification.get("criteria") or "").strip()
        if not criteria:
            out.append(f"PROCESS-CRITERIA {rid}: criteria is empty")
        else:
            low = criteria.lower()
            if rid in criteria or re.search(r"SG-[A-Z]+-[A-Z]+-\d", criteria):
                out.append(f"PROCESS-CRITERIA {rid}: criteria names a record id")
            for phrase in TEMPLATE:
                if phrase in low:
                    out.append(f"PROCESS-CRITERIA {rid}: criteria uses the template phrase {phrase}")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--path", default=None)
    args = parser.parse_args(argv)
    root = Path(args.data_root).resolve() if args.data_root else c.ROOT
    path = Path(args.path) if args.path else root / DEFAULT_PATH
    found = errors(path, root)
    for line in found:
        print(line)
    print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
