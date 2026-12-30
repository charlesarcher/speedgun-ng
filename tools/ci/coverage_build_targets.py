#!/usr/bin/env python3
"""Print the CMake targets that one coverage shard builds and runs.

A coverage shard needs the library plus the test and example binaries its
CTest entries use.  Building the whole tree in every shard repeats every
compile and link four times; this helper narrows each shard to its own
targets while keeping the library and any binary named by a test script.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from ctest_shards import select_shards, show_json


def target_names(binary_dir: Path) -> set[str]:
    names: set[str] = set()
    for subdir in ("test", "example", "tools"):
        for path in (binary_dir / subdir / "CMakeFiles").glob("*.dir"):
            names.add(path.name.removesuffix(".dir"))
    ninja = binary_dir / "build.ninja"
    if ninja.is_file():
        for line in ninja.read_text(encoding="utf-8", errors="ignore").splitlines():
            match = re.match(r"^build (?:test|example|tools)/([A-Za-z0-9_.-]+): (?:CXX|C)_EXECUTABLE_LINKER", line)
            if match:
                names.add(match.group(1))
    names.update(("speedgun-ng_speedgun-ng", "speedgun-ng_harness"))
    return names


def test_commands(binary_dir: Path) -> dict[str, list[str]]:
    commands: dict[str, list[str]] = {}
    for path in binary_dir.rglob("CTestTestfile.cmake"):
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            match = re.match(r'add_test\("([^"]+)"\s+(.*)\)\s*$', line)
            if not match:
                continue
            args = re.findall(r'"((?:[^"\\]|\\.)*)"', match.group(2))
            commands.setdefault(match.group(1),
                                [arg.replace('\\"', '"') for arg in args])
    return commands


def add_script_targets(path: Path, targets: set[str], result: set[str]) -> None:
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8", errors="ignore")
    for name in targets:
        if re.search(r"(?<![A-Za-z0-9_])" + re.escape(name)
                     + r"(?![A-Za-z0-9_])", text):
            result.add(name)
    if path.name == "example_run.sh":
        result.update(name for name in targets if name.startswith("docs_"))


def add_test_targets(binary_dir: Path, test: dict, targets: set[str],
                     result: set[str], all_tests: list[dict],
                     commands: dict[str, list[str]], seen: set[str]) -> None:
    name = str(test.get("name", ""))
    if name in seen:
        return
    seen.add(name)
    for value in test.get("command") or commands.get(name, []):
        if not isinstance(value, str):
            continue
        for kind in ("test", "example", "tools"):
            marker = str(binary_dir / kind) + "/"
            if marker in value:
                target = value.split(marker, 1)[1].split("/", 1)[0]
                if target in targets:
                    result.add(target)
        suffix = Path(value).suffix
        if suffix in (".py", ".sh"):
            path = Path(value)
            add_script_targets(path, targets, result)
            if path.is_file():
                text = path.read_text(encoding="utf-8", errors="ignore")
                if "^counters_" in text:
                    for other in all_tests:
                        if str(other.get("name", "")).startswith("counters_"):
                            add_test_targets(binary_dir, other, targets,
                                             result, all_tests, commands,
                                             seen)
                if "purity_scan|nm_proof" in text:
                    for other in all_tests:
                        other_name = str(other.get("name", ""))
                        if ("purity_scan" in other_name
                                or "nm_proof" in other_name):
                            add_test_targets(binary_dir, other, targets,
                                             result, all_tests, commands,
                                             seen)


def shard_targets(binary_dir: Path, shard: int, count: int) -> list[str]:
    targets = target_names(binary_dir)
    result: set[str] = {"speedgun-ng_speedgun-ng", "speedgun-ng_harness"}
    data = show_json(binary_dir)
    all_tests = data.get("tests", [])
    commands = test_commands(binary_dir)
    tests = select_shards(binary_dir, count)[shard]
    seen: set[str] = set()
    for test in tests:
        add_test_targets(binary_dir, test, targets, result, all_tests,
                         commands, seen)
    return sorted(result)


def makefile2_paths(binary_dir: Path, targets: list[str]) -> list[str]:
    wanted = set(targets)
    paths: dict[str, str] = {}
    for cmake_files in (binary_dir / "CMakeFiles",
                        binary_dir / "test" / "CMakeFiles",
                        binary_dir / "example" / "CMakeFiles",
                        binary_dir / "tools" / "CMakeFiles"):
        for path in cmake_files.glob("*.dir"):
            name = path.name.removesuffix(".dir")
            if name in wanted:
                paths.setdefault(name, path.relative_to(binary_dir).as_posix()
                                 + "/all")
    missing = sorted(wanted - paths.keys())
    if missing:
        raise SystemExit("unknown build targets: " + ", ".join(missing))
    return [paths[name] for name in targets]


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print("usage: coverage_build_targets.py <binary-dir> <shard> <count>"
              " [--makefile2]", file=sys.stderr)
        return 2
    binary_dir = Path(argv[1]).resolve()
    targets = shard_targets(binary_dir, int(argv[2]), int(argv[3]))
    if "--makefile2" in argv[4:]:
        targets = makefile2_paths(binary_dir, targets)
    print(" ".join(targets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
