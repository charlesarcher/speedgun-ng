#!/usr/bin/env python3
"""Run gate: decide records from a ctest JUnit file (055 C2).

A record is decided only when its deciding case prints PASS, its ctest entry
passed, and the case line appears exactly once. A FAIL, SKIP, pair of BEGIN
lines, absent line, unknown case, or entry with declared cases but no case line
fails the gate. The coverage line is 100.0% only when every static gate passes
and every record is decided.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c
import rdct_deciding
import rdct_criteria
import rdct_design
import rdct_pins
import rdct_sweep

CASE = re.compile(r"^RDCT-CASE ([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*) (BEGIN|PASS|FAIL|SKIP)(?: (.*))?$")
CASE_RE = re.compile(r"^case:([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*)$")


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def load_store(root: Path) -> list[dict]:
    records: list[dict] = []
    directory = requirements_dir(root)
    if not directory.exists():
        return records
    for path in sorted(directory.rglob("*.yaml")):
        try:
            data = c.load_yaml(path)
        except Exception:
            continue
        if isinstance(data, dict) and "metadata" in data:
            records.extend(rec for rec in data.get("requirements") or [] if isinstance(rec, dict))
    return records


def load_inventory(root: Path) -> dict[str, dict]:
    path = requirements_dir(root) / "test_inventory.yaml"
    if not path.exists():
        return {}
    data = c.load_yaml(path) or {}
    return {entry["id"]: entry for entry in data.get("tests") or [] if entry.get("id")}


def parse_junit(path: Path) -> dict[str, dict]:
    tree = ET.parse(path)
    out: dict[str, dict] = {}
    for case in tree.iter("testcase"):
        name = case.get("name", "")
        state = "passed"
        if case.find("skipped") is not None or case.get("status") in {"disabled", "notrun", "not-run"}:
            state = "skipped"
        if case.find("failure") is not None or case.find("error") is not None:
            state = "failed"
        out.setdefault(name, {"state": state, "lines": []})
        if out[name]["state"] != "failed":
            out[name]["state"] = state
        text = ""
        node = case.find("system-out")
        if node is not None and node.text:
            text = node.text
        for line in text.splitlines():
            match = CASE.match(line.strip())
            if match:
                out[name]["lines"].append(
                    {"test": match.group(1), "case": match.group(2), "state": match.group(3), "reason": match.group(4) or ""}
                )
    return out


def gate_findings(root: Path, skip: bool) -> tuple[list[str], bool]:
    lines: list[str] = []
    ok = True
    if skip:
        lines.append("rdct static: skipped")
        return lines, ok
    cache_file = None
    cache_key = None
    try:
        if root.resolve() == c.ROOT.resolve():
            cache_key = c.source_hash()
            cache_file = root / "build" / "generated" / "rdct" / (
                "static-gates-" + cache_key + ".json")
            if cache_file.is_file():
                data = json.loads(cache_file.read_text(encoding="utf-8"))
                if data.get("key") == cache_key:
                    return list(data.get("lines") or []), bool(data.get("ok"))
    except Exception:
        cache_file = None
    checks = [
        ("deciding", lambda: rdct_deciding.errors(root)),
        ("criteria", lambda: rdct_criteria.errors(root)),
        ("design", lambda: rdct_design.errors(root)),
        ("pins", lambda: rdct_pins.errors(root)),
    ]
    for name, call in checks:
        found = call()
        ok = ok and not found
        lines.append(f"rdct {name}: {len(found)} findings")
    sweep = rdct_sweep.findings()
    ok = ok and not sweep
    lines.append(f"rdct sweep: {len(sweep)} findings")
    for name, script in (("ears", "check_ears.py"), ("baseline", "rdct_baseline.py")):
        command = [sys.executable, str(c.ROOT / "tools" / "rdct" / script)]
        if name == "ears":
            command += ["--store", str(requirements_dir(root)), "--schemas", str(c.ROOT / "datamodel" / "schemas")]
        else:
            command += ["--check"]
        result = subprocess.run(command, cwd=root, capture_output=True, text=True)
        findings = [line for line in result.stdout.splitlines() if line.strip()]
        ok = ok and result.returncode == 0
        lines.append(f"rdct {name}: {len(findings)} findings")
    if cache_file is not None and cache_key is not None:
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = cache_file.with_name(cache_file.name + f".{os.getpid()}")
            tmp.write_text(json.dumps({"key": cache_key, "lines": lines,
                                       "ok": ok}), encoding="utf-8")
            os.replace(tmp, cache_file)
        except Exception:
            pass
    return lines, ok


def evaluate(junit: Path, root: Path, area: str | None) -> tuple[list[str], int, int, bool]:
    records = load_store(root)
    inventory = load_inventory(root)
    if not records:
        return ["VERIFY-EMPTY: no requirement records"], 0, 0, False
    if area:
        scope = [r for r in records if r.get("area") == area]
    else:
        scope = records
    runs = parse_junit(junit)
    findings: list[str] = []
    decided = 0
    cited: set[str] = set()
    for rec in scope:
        rid = rec.get("id", "<missing>")
        deciding = (rec.get("verification") or {}).get("deciding")
        if not isinstance(deciding, str) or not CASE_RE.match(deciding):
            findings.append(f"VERIFY-DECIDING-FORM {rid}: {deciding!r} is not case:<ctest>::<case>")
            continue
        match = CASE_RE.match(deciding)
        entry_name, case = match.group(1), match.group(2)
        cited.add(deciding)
        entry = inventory.get(entry_name)
        if entry is not None and case not in (entry.get("cases") or []):
            findings.append(f"VERIFY-CASE-UNDECLARED {rid}: {deciding} is not in the inventory")
        run = runs.get(entry_name)
        if run is None:
            findings.append(f"VERIFY-NO-RUN {rid}: ctest entry {entry_name} is absent from the run log")
            continue
        if run["state"] == "skipped":
            findings.append(f"VERIFY-ENTRY-SKIPPED {rid}: {entry_name} finished skipped")
            continue
        lines = [line for line in run["lines"] if line["test"] == entry_name and line["case"] == case]
        terminal = [line for line in lines if line["state"] in {"PASS", "FAIL", "SKIP"}]
        begins = [line for line in lines if line["state"] == "BEGIN"]
        if len(terminal) > 1:
            findings.append(f"VERIFY-DUPLICATE {rid}: {deciding} printed {len(terminal)} terminal lines")
            continue
        if begins and not terminal:
            findings.append(f"VERIFY-BEGIN-NO-END {rid}: BEGIN without an end line for {deciding}")
            continue
        if not terminal:
            findings.append(f"VERIFY-NO-LINE {rid}: no PASS, FAIL, or SKIP line for {deciding}")
            continue
        if len(begins) > 1:
            findings.append(f"VERIFY-BEGIN-NO-END {rid}: {len(begins)} BEGIN lines for {deciding}")
            continue
        if terminal[0]["state"] == "FAIL":
            findings.append(f"VERIFY-FAIL {rid}: {deciding} printed FAIL")
            continue
        if terminal[0]["state"] == "SKIP":
            findings.append(f"VERIFY-SKIP {rid}: {deciding} printed SKIP")
            continue
        if run["state"] != "passed":
            findings.append(f"VERIFY-ENTRY-FAILED {rid}: {entry_name} finished {run['state']}")
            continue
        decided += 1
    if not area:
        for name, run in runs.items():
            entry = inventory.get(name)
            if entry is None:
                continue
            declared = entry.get("cases") or []
            if declared and not run["lines"]:
                findings.append(f"VERIFY-ENTRY-NO-CASE {name}: the inventory declares cases but the entry printed none")
            for line in run["lines"]:
                if line["case"] not in declared:
                    findings.append(
                        f"VERIFY-UNKNOWN-CASE {name}::{line['case']}: the inventory does not declare the case"
                    )
        for name, entry in inventory.items():
            declared = entry.get("cases") or []
            run = runs.get(name)
            for case in declared:
                if not rdct_deciding.source_literal(root, entry, case):
                    findings.append(f"VERIFY-CASE-NO-SOURCE {name}::{case}: no source line declares the case")
                if run is None or not any(line["case"] == case for line in run["lines"]):
                    findings.append(f"VERIFY-CASE-NO-LINE {name}::{case}: the inventory declares the case but the run printed no line")
    return findings, decided, len(scope), True


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--junit", required=True)
    parser.add_argument("--area", default=None)
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--skip-static", action="store_true")
    parser.add_argument("--require", type=int, default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    junit = Path(args.junit)
    if not junit.exists():
        print(f"rdct verify-run: no run file {junit}; run ctest with --output-junit", file=sys.stderr)
        return 1
    root = Path(args.data_root).resolve() if args.data_root else c.ROOT
    findings, decided, total, loaded = evaluate(junit, root, args.area)
    if args.area:
        static_lines, static_ok = ([], True)
    else:
        static_lines, static_ok = gate_findings(root, args.skip_static)
    if not loaded:
        print("rdct verify-run: no records", file=sys.stderr)
        return 1
    if args.format == "json":
        print(json.dumps({"findings": findings, "decided": decided, "total": total, "static": static_lines}, indent=2))
    else:
        for line in findings:
            print(line)
        for line in static_lines:
            print(line)
    if total == 0:
        print(f"verify-run: 0 records for area {args.area}", file=sys.stderr)
        return 1
    pct = 100.0 * decided / total
    complete = decided == total and static_ok
    if args.area:
        print(f"{args.area}: {decided}/{total} records decided")
    elif pct == 100.0 and not static_ok:
        print(f"rdct coverage: {decided}/{total} (static gates fail)")
    else:
        print(f"rdct coverage: {decided}/{total} ({pct:.1f}%)")
    code = 0
    if findings or not complete:
        code = 1
    if args.require is not None and pct < args.require:
        code = 1
    return code


if __name__ == "__main__":
    raise SystemExit(main())
