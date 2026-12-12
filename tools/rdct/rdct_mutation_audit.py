#!/usr/bin/env python3
"""Mutation audit record gate (055 C3).

The audit report must name a seed, carry at least 50 rows, and every row must
name a record in the store, its current deciding case, an existing file:line,
a mutation, and the result killed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

MIN_ROWS = 50
SEED = re.compile(r"\bseeds?\b[^\n]{0,40}?(\d{4,})", re.I)
FILE_LINE = re.compile(r"^(?P<file>[^\s:`]+)(?::(?P<line>\d+)(?:-\d+)?)?$")
HEADER = ("record", "case", "file", "mutation", "result")


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def load_store(root: Path) -> dict[str, str]:
    import yaml
    out: dict[str, str] = {}
    directory = requirements_dir(root)
    if not directory.exists():
        return out
    for path in sorted(directory.rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out[rec["id"]] = str((rec.get("verification") or {}).get("deciding") or "")
    return out


def cells(line: str) -> list[str]:
    return [part.strip().strip("`") for part in line.strip().strip("|").split("|")]


def data_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        values = cells(stripped)
        if len(values) < 5:
            continue
        if all(set(v) <= set("-: ") for v in values if v):
            continue
        if values[0].lower() == "record":
            continue
        rows.append(values)
    return rows


def errors(md_path: str | Path | None = None, data_root: str | Path | None = None) -> list[str]:
    root = Path(data_root).resolve() if data_root else c.ROOT
    path = Path(md_path) if md_path else root / "specs" / "055-rdct-upgrade" / "mutation-audit.md"
    if not path.exists():
        return [f"MUTATION-FILE-MISSING: {path}"]
    text = path.read_text(encoding="utf-8", errors="replace")
    out: list[str] = []
    final_seed = re.search(r"Final seed:\s*(\d{4,})", text, re.I)
    seed_match = final_seed or SEED.search(text)
    if not seed_match:
        out.append("MUTATION-SEED: the audit names no seed")
    rows = data_rows(text)
    if seed_match and root == c.ROOT and path == c.ROOT / "specs" / "055-rdct-upgrade" / "mutation-audit.md":
        import subprocess
        sample = subprocess.run([sys.executable, str(root / "tools" / "rdct" / "rdct"),
                                 "sample", "--count", "50", "--seed", seed_match.group(1)],
                                cwd=root, capture_output=True, text=True)
        sampled = [line.strip() for line in sample.stdout.splitlines() if line.strip()]
        listed = [row[0] for row in rows]
        if sampled != listed:
            out.append("MUTATION-SAMPLE: the table IDs do not equal the final-seed sample")
    if len(rows) < MIN_ROWS:
        out.append(f"MUTATION-ROWS: {len(rows)} rows, need {MIN_ROWS}")
    if not rows:
        out.append("MUTATION-EMPTY: the audit holds no table rows")
    store = load_store(root)
    for number, row in enumerate(rows, start=1):
        rid, case, location, mutation, result = row[:5]
        where = f"row {number} ({rid or '?'})"
        if rid not in store:
            out.append(f"MUTATION-UNKNOWN-RECORD {where}: record is not in the store")
        elif case != store[rid]:
            out.append(f"MUTATION-CASE-MISMATCH {where}: {case} is not the deciding case {store[rid]}")
        match = FILE_LINE.match(location)
        if not location or not match or not match.group("line"):
            out.append(f"MUTATION-FILE-LINE {where}: {location!r} is not file:line")
        elif not (root / match.group("file")).exists():
            out.append(f"MUTATION-FILE-MISSING {where}: {match.group('file')} does not exist")
        elif not 1 <= int(match.group("line")) <= len((root / match.group("file")).read_text(encoding="utf-8", errors="ignore").splitlines()):
            out.append(f"MUTATION-LINE-RANGE {where}: line {match.group('line')} is past the end of {match.group('file')}")
        if not mutation:
            out.append(f"MUTATION-MUTATION {where}: mutation is empty")
        if result.lower() != "killed":
            out.append(f"MUTATION-RESULT {where}: result is {result!r}, not killed")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default=None)
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors(args.path, args.data_root)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
        print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
