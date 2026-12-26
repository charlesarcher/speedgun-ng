#!/usr/bin/env python3
"""Merge per-shard GCOV_PREFIX trees into the coverage build tree.

Each shard ctest process runs with a distinct GCOV_PREFIX.  The runtime
writes its gcda files under that prefix, mirroring the absolute object
path.  gcov-tool merge adds the counters of identical profiles, and the
merged profiles are copied back beside their gcno files so the existing
coverage target captures one trace with the same counters a serial run
would produce.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def merge_dirs(dirs: list[Path]) -> Path | None:
    existing = [path for path in dirs
                if path.is_dir() and any(path.rglob("*.gcda"))]
    if not existing:
        return None
    if len(existing) == 1:
        return existing[0]
    work = Path(tempfile.mkdtemp(prefix="merge-gcda-"))
    current = existing
    step = 0
    while len(current) > 1:
        nxt: list[Path] = []
        for index in range(0, len(current), 2):
            if index + 1 >= len(current):
                nxt.append(current[index])
                continue
            output = work / f"step-{step}"
            output.mkdir(parents=True, exist_ok=True)
            step += 1
            merged = subprocess.run(
                ["gcov-tool", "merge", "-o", str(output),
                 str(current[index]), str(current[index + 1])],
                capture_output=True, text=True)
            if merged.returncode != 0:
                shutil.rmtree(work, ignore_errors=True)
                raise SystemExit("gcov-tool merge failed: " + merged.stderr[-400:])
            nxt.append(output)
        current = nxt
    return current[0]


def direct_prefix(build_dir: Path, work: Path,
                  prefix_root: Path) -> Path | None:
    direct = [path for path in build_dir.rglob("*.gcda")
              if not path.resolve().is_relative_to(prefix_root)]
    if not direct:
        return None
    prefix = work / "direct"
    prefix.mkdir(parents=True, exist_ok=True)
    for path in direct:
        target = prefix / str(path.resolve()).lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return prefix


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: merge_gcda.py <build-dir> <prefix-root>", file=sys.stderr)
        return 2
    build_dir = Path(argv[1]).resolve()
    prefix_root = Path(argv[2]).resolve()
    dirs = sorted(path for path in prefix_root.iterdir() if path.is_dir()) \
        if prefix_root.is_dir() else []
    work = Path(tempfile.mkdtemp(prefix="gcda-work-"))
    cleanup = work / "direct"
    direct = direct_prefix(build_dir, work, prefix_root)
    if direct is not None:
        dirs.append(direct)
    merged = merge_dirs(dirs)
    if merged is not None:
        for path in merged.rglob("*.gcda"):
            relative = path.relative_to(merged)
            target = Path("/") / relative
            try:
                target.relative_to(build_dir)
            except ValueError:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
