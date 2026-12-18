#!/usr/bin/env python3
"""Regenerate test_inventory.yaml from ctest -N and RDCT-CASE lines."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

CASE = re.compile(r"RDCT-CASE\s+([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*)")
CPP = re.compile(r"RdctCase\s+\w+\s*\(\s*\"([a-z0-9_]+)\"\s*,\s*\"([a-z0-9_]+(?:\.[a-z0-9_]+)*)\"")
SHELL = re.compile(r"rdct_case_(?:begin|pass|fail|skip)\s+\"([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*)\"")


def ctest_names(build_dir: str = "build") -> list[str]:
    out = subprocess.run(["ctest", "--test-dir", build_dir, "-N"], cwd=c.ROOT,
                         check=True, capture_output=True, text=True).stdout
    return re.findall(r"^\s*Test\s+#\d+:\s+(\S+)$", out, re.M)


def check(inventory: Path, build_dir: str = "build") -> int:
    """Report every live ctest name the inventory omits."""
    data = c.load_yaml(inventory) or {}
    listed = {entry.get("id") for entry in data.get("tests") or [] if entry.get("id")}
    live = ctest_names(build_dir)
    missing = [name for name in live if name not in listed]
    for name in missing:
        print(f"INVENTORY-MISSING {name}: the live ctest name is absent from the inventory")
    print(f"inventory-check: {len(live)} live names, {len(missing)} missing")
    return 0 if not missing else 1


def all_files() -> list[Path]:
    roots = [c.ROOT / "test", c.ROOT / "cmake", c.ROOT / "tools"]
    files = []
    for root in roots:
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in {".cpp", ".hpp", ".sh", ".py", ".cmake", ".txt"}:
                continue
            if "fixtures" in path.parts or "prose-gate-fixture" in path.parts:
                continue
            files.append(path)
    return files


def sources_for(name: str, files: list[Path]) -> list[str]:
    found = []
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        is_registration = path.name == "CMakeLists.txt" or path.suffix == ".cmake"
        if is_registration and (f"add_test(NAME {name}" in text or f"NAME {name}" in text):
            found.append(path.relative_to(c.ROOT).as_posix())
        elif f"RDCT-CASE {name}::" in text or f"{name}::" in text:
            found.append(path.relative_to(c.ROOT).as_posix())
        elif re.search(rf"RdctCase\s+\w+\s*\(\s*\"{re.escape(name)}\",", text):
            found.append(path.relative_to(c.ROOT).as_posix())
    return sorted(set(found))


def cases_for(name: str, files: list[Path]) -> list[str]:
    cases = set()
    for path in files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in CASE.finditer(text):
            if match.group(1) == name:
                cases.add(match.group(2))
        for match in CPP.finditer(text):
            if match.group(1) == name:
                cases.add(match.group(2))
        for match in SHELL.finditer(text):
            if match.group(1) == name:
                cases.add(match.group(2))
        is_registration = path.name == "CMakeLists.txt" or path.suffix == ".cmake"
        if f"RDCT-CASE {name}::" in text or f"{name}::" in text or (is_registration and f"add_test(NAME {name}" in text):
            for match in re.finditer(r"@case\s*\ndef\s+([a-z0-9_]+)", text):
                cases.add(match.group(1))
            for match in re.finditer(r"case_begin\s+([a-z0-9_]+(?:\.[a-z0-9_]+)*)", text):
                cases.add(match.group(1))
            for match in re.finditer(r"(?:check|case)\(\s*['\"]([a-z0-9_]+(?:\.[a-z0-9_]+)*)['\"]", text):
                cases.add(match.group(1))
        for match in re.finditer(r"rdct=\(\s*['\"]([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*)['\"]", text):
            if match.group(1) == name:
                cases.add(match.group(2))
        for match in re.finditer(rf"['\"]{re.escape(name)}::([a-z0-9_]+(?:\.[a-z0-9_]+)*)['\"]", text):
            cases.add(match.group(1))
    return sorted(cases)


def regen() -> int:
    files = all_files()
    old = c.load_yaml(c.REQUIREMENTS / "test_inventory.yaml") or {}
    support = {entry["id"]: entry.get("supporting", False) for entry in old.get("tests", [])}
    tests = []
    for name in sorted(set(ctest_names())):
        srcs = sources_for(name, files)
        cases = cases_for(name, files)
        if not srcs:
            # A test registered in cmake/rdct.cmake or test/CMakeLists.txt
            # carries the registration file as its source.
            for rel in ("cmake/rdct.cmake", "test/CMakeLists.txt"):
                path = c.ROOT / rel
                if path.exists() and f"add_test(NAME {name}" in path.read_text(encoding="utf-8"):
                    srcs = [rel]
                    break
        entry = {"id": name, "kind": "ctest", "path": srcs[0] if srcs else "", "sources": srcs or ["test/CMakeLists.txt"], "cases": cases}
        if support.get(name):
            entry["supporting"] = True
        tests.append(entry)
    c.dump_yaml(c.REQUIREMENTS / "test_inventory.yaml", {"tests": tests})
    print(f"inventory: {len(tests)} entries, {sum(len(t['cases']) for t in tests)} cases")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--regen", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--inventory", default=str(c.REQUIREMENTS / "test_inventory.yaml"))
    parser.add_argument("--build-dir", default="build")
    args = parser.parse_args(argv)
    if args.regen:
        return regen()
    if args.check:
        return check(Path(args.inventory), args.build_dir)
    print(regen.__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
