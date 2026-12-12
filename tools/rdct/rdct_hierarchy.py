"""Named hierarchy checks for RDCT records."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

CHECKS = ["TIER-LOCATION", "CHAIN", "TEST-LINK", "TEST-EXISTS", "COVERAGE-BLOCK", "COVERAGE-MICROARCH", "CHILDLESS", "TEST-ORPHAN"]


def errors(test_orphan: bool = False) -> list[str]:
    out: list[str] = []
    recs = c.all_requirements()
    by_id = {r["id"]: r for r in recs if r.get("id")}
    tests = {t["id"]: t for t in c.all_tests()}
    children: dict[str, list[str]] = {}
    for rec in recs:
        rid = rec.get("id", "<missing>")
        tier = rec.get("tier")
        if tier not in {"program", "architecture", "block", "microarchitecture"}:
            out.append(f"TIER-LOCATION {rid}: tier {tier!r} is invalid")
        rel = rec.get("relationships") or {}
        for parent in rel.get("satisfies", []) or []:
            if parent not in by_id:
                out.append(f"CHAIN {rid}: satisfies link {parent} does not exist")
            children.setdefault(parent, []).append(rid)
        if tier != "program" and not rel.get("satisfies"):
            out.append(f"CHAIN {rid}: no satisfies link")
        if tier == "microarchitecture" and not rel.get("satisfies"):
            out.append(f"COVERAGE-MICROARCH {rid}: no parent link")
        method = (rec.get("verification") or {}).get("method")
        if method in {"test", "simulation", "rtl_sim", "script_gate"}:
            verified = rel.get("verified_by", [])
            if not verified:
                out.append(f"TEST-LINK {rid}: method {method} has no verified_by")
            for tid in verified:
                if tid.startswith("case:"):
                    rest = tid[len("case:"):]
                    if "::" not in rest:
                        out.append(f"TEST-EXISTS {rid}: case verifier {tid} has no ctest name")
                        continue
                    ctest_name, case_name = rest.split("::", 1)
                    entry = tests.get(ctest_name)
                    if entry is None or case_name not in (entry.get("cases") or []):
                        out.append(f"TEST-EXISTS {rid}: case {tid} is absent")
                    continue
                name = tid[len("test:"):] if tid.startswith("test:") else tid
                if name not in tests:
                    out.append(f"TEST-EXISTS {rid}: test {tid} is absent")
    for rec in recs:
        rid = rec.get("id", "")
        tier = rec.get("tier")
        if tier in {"program", "architecture", "block"} and not children.get(rid):
            out.append(f"CHILDLESS {rid}: parent has no child")
        if tier == "block" and not children.get(rid):
            out.append(f"COVERAGE-BLOCK {rid}: no child link")
    if test_orphan:
        used = set()
        for rec in recs:
            used.update((rec.get("relationships") or {}).get("verified_by", []) or [])
        for tid in sorted(tests):
            if tid not in used:
                out.append(f"TEST-ORPHAN {tid}: test verifies no requirement")
    for ledger in ("charter_ledger.yaml", "approval_ledger.yaml"):
        if not (c.REQUIREMENTS / ledger).exists():
            out.append(f"LEDGER-MISSING {ledger}: absent")
    roots_path = c.REQUIREMENTS / "roots.yaml"
    if roots_path.exists():
        data = c.load_yaml(roots_path) or {}
        listed = set(data.get("roots", []) or [])
        actual = set()
        for path in c.REQUIREMENTS.rglob("*.yaml"):
            rel = path.relative_to(c.ROOT).as_posix()
            if path.name in {"roots.yaml", "test_inventory.yaml", "charter_ledger.yaml", "approval_ledger.yaml"}:
                continue
            if "baseline" in path.parts:
                continue
            actual.add(rel)
        for rel in sorted(actual - listed):
            out.append(f"ROOTS-MISSING {rel}: not listed in roots.yaml")
        for rel in sorted(listed - actual):
            out.append(f"ROOTS-STALE {rel}: listed but absent")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-orphan", action="store_true")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors(args.test_orphan)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
