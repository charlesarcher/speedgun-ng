#!/usr/bin/env python3
"""Bundle and merge coverage profiles across shards.

Each shard runs its tests with one GCOV_PREFIX per CTest entry, merges the
per-test profiles beside the build tree's .gcno files, and bundles the
resulting profile files.  The report job merges the four shard profile
trees with gcov-tool and captures one trace from the union.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_gcda


def _profile_paths(build_dir: Path) -> list[Path]:
    return sorted(
        path for path in build_dir.rglob("*")
        if path.is_file() and path.suffix in {".gcno", ".gcda"}
        and not path.relative_to(build_dir).parts[:1] == (".shard-profiles",))


def bundle(build_dir: Path, output: Path) -> int:
    build_dir = build_dir.resolve()
    output = output.resolve()
    files = _profile_paths(build_dir)
    if not files:
        print(f"coverage_profiles: no coverage profiles under {build_dir}", file=sys.stderr)
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("zstd"):
        proc = subprocess.Popen(
            ["zstd", "-q", "-f", "-o", str(output)],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        try:
            assert proc.stdin is not None
            with tarfile.open(fileobj=proc.stdin, mode="w|") as archive:
                for path in files:
                    archive.add(path, arcname=path.relative_to(build_dir).as_posix())
            proc.stdin.close()
            stderr = proc.stderr.read() if proc.stderr else b""
            if proc.wait() != 0:
                print(f"coverage_profiles: zstd failed: {stderr.decode(errors='replace')}",
                      file=sys.stderr)
                return 1
        finally:
            if proc.poll() is None:
                proc.kill()
            if proc.stderr:
                proc.stderr.close()
        return 0
    with tarfile.open(output, "w:gz") as archive:
        for path in files:
            archive.add(path, arcname=path.relative_to(build_dir).as_posix())
    return 0


def _extract_members(archive: tarfile.TarFile, destination: Path) -> None:
    for member in archive:
        if not member.isfile():
            continue
        rel = Path(member.name)
        if rel.is_absolute() or ".." in rel.parts:
            raise SystemExit(f"coverage_profiles: unsafe archive member {member.name}")
        if rel.suffix not in {".gcno", ".gcda"}:
            continue
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        source = archive.extractfile(member)
        if source is None:
            continue
        target.write_bytes(source.read())


def _extract_archive(archive_path: Path, destination: Path) -> None:
    if not archive_path.is_file():
        raise SystemExit(f"coverage_profiles: missing archive {archive_path}")
    with archive_path.open("rb") as handle:
        magic = handle.read(4)
    if magic == b"\x28\xb5\x2f\xfd" and shutil.which("zstd"):
        proc = subprocess.Popen(["zstd", "-dc", str(archive_path)],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            assert proc.stdout is not None
            with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
                _extract_members(archive, destination)
            stderr = proc.stderr.read() if proc.stderr else b""
            if proc.wait() != 0:
                raise SystemExit(
                    f"coverage_profiles: zstd extraction failed: {stderr.decode(errors='replace')}")
        finally:
            if proc.poll() is None:
                proc.kill()
            if proc.stderr:
                proc.stderr.close()
        return
    with tarfile.open(archive_path, "r:*") as archive:
        _extract_members(archive, destination)


def merge(build_dir: Path, archives: list[Path]) -> int:
    build_dir = build_dir.resolve()
    if not archives:
        print("coverage_profiles: no shard archives", file=sys.stderr)
        return 1
    work = build_dir / ".shard-profiles"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    try:
        shard_trees: list[Path] = []
        gcno_by_relative: dict[Path, Path] = {}
        gcda_owner: dict[Path, Path] = {}
        for index, archive_path in enumerate(archives):
            shard_dir = work / f"shard-{index}"
            shard_dir.mkdir(parents=True, exist_ok=True)
            _extract_archive(archive_path, shard_dir)
            for path in _profile_paths(shard_dir):
                relative = path.relative_to(shard_dir)
                if path.suffix == ".gcno":
                    gcno_by_relative.setdefault(relative, path)
                else:
                    gcda_owner.setdefault(relative.with_suffix(""), path)
            if any(shard_dir.rglob("*.gcda")):
                shard_trees.append(shard_dir)
        for relative, gcno in gcno_by_relative.items():
            owner = gcda_owner.get(relative.with_suffix(""))
            chosen = gcno
            if owner is not None:
                companion = owner.with_suffix(".gcno")
                if companion.is_file():
                    chosen = companion
            target = build_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(chosen, target)
        merged = merge_gcda.merge_dirs(shard_trees, work / "merged")
        if merged is not None:
            for path in sorted(merged.rglob("*.gcda")):
                relative = path.relative_to(merged)
                target = build_dir / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: coverage_profiles.py bundle <build-dir> <output> |"
              " merge <build-dir> <archive>...", file=sys.stderr)
        return 2
    command = argv[1]
    if command == "bundle":
        if len(argv) != 4:
            print("coverage_profiles: bundle takes <build-dir> <output>", file=sys.stderr)
            return 2
        return bundle(Path(argv[2]), Path(argv[3]))
    if command == "merge":
        return merge(Path(argv[2]), [Path(item) for item in argv[3:]])
    print(f"coverage_profiles: unknown command {command}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
