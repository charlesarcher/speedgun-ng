"""Build the thread-sanitized recorder test in a scratch tree.

A direct instrumented compile of the recorder test and the counters
sources avoids configuring a second CMake tree and linking the harness.
The generated PMU table objects come from the already built lane library.
"""

import concurrent.futures
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _export_dir(root: Path, build_root: Path) -> Path | None:
    for candidate in (build_root / "export", root / "build" / "export",
                      root / "build" / "tsan" / "export"):
        if (candidate / "speedgun-ng" / "speedgun-ng_export.hpp").is_file():
            return candidate
    return None


def _generated_sources(root: Path, build_root: Path) -> list[Path]:
    for candidate in (build_root / "generated" / "pmu_events",
                      root / "build" / "generated" / "pmu_events"):
        if candidate.is_dir():
            sources = sorted(candidate.glob("*.cpp"))
            if sources:
                return sources
    return []

def main(argv=None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    root = Path(args[0]).resolve()
    build_root = Path(args[1]).resolve()
    scratch = build_root / "tsan-scratch"
    binary = scratch / "test" / "counters_recorder_test"
    if binary.is_file() and os.access(binary, os.X_OK):
        print(f"built {binary}")
        return 0
    compiler = os.environ.get("CXX", "c++")
    with tempfile.TemporaryDirectory(prefix="rdct-tsan-cap-",
                                     dir=str(build_root)) as cap:
        source = Path(cap) / "cap.cpp"
        source.write_text("int main() { return 0; }\n", encoding="utf-8")
        probe = subprocess.run(
            [compiler, "-fsanitize=thread", str(source),
             "-o", str(Path(cap) / "cap")], capture_output=True, text=True)
        if probe.returncode != 0:
            print("thread sanitizer runtime absent; scratch build skipped")
            return 0
    export = _export_dir(root, build_root)
    if export is None:
        print("missing speedgun-ng export header directory", file=sys.stderr)
        return 1
    generated = _generated_sources(root, build_root)
    if not generated:
        print("missing generated PMU table sources", file=sys.stderr)
        return 1
    flags = [
        "-std=c++23", "-O0", "-g", "-DNDEBUG",
        "-fsanitize=thread", "-fno-omit-frame-pointer", "-fno-common",
        "-DSG_CONTRACTS_SEMANTIC=2", "-DSPEEDGUN_NG_STATIC_DEFINE",
        "-I", str(root / "include"), "-isystem", str(export),
        "-I", str(root / "source"),
        "-I", str(root / "external" / "simdjson" / "include"),
        "-I", str(root / "external" / "simdjson" / "src"),
    ]
    sources = [root / "test" / "source" / "counters_recorder_test.cpp",
               *sorted((root / "source" / "counters").rglob("*.cpp")),
               *generated,
               root / "external" / "simdjson" / "src" / "simdjson.cpp"]
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".tsan-objects-",
                                     dir=str(scratch)) as objects_dir:
        objects: list[Path] = []
        work: list[tuple[Path, Path]] = []
        for index, source in enumerate(sources):
            obj = Path(objects_dir) / f"unit-{index:03d}.o"
            objects.append(obj)
            work.append((source, obj))
        ccache = shutil.which("ccache")
        cc_prefix = [ccache] if ccache else []
        lld_flags = ["-fuse-ld=lld"] if shutil.which("ld.lld") else []

        def compile_one(item: tuple[Path, Path]) -> subprocess.CompletedProcess[str]:
            source, obj = item
            return subprocess.run(
                [*cc_prefix, compiler, *flags, "-c", str(source), "-o", str(obj)],
                cwd=root, capture_output=True, text=True)
        with concurrent.futures.ThreadPoolExecutor(
                max_workers=min(4, os.cpu_count() or 1)) as pool:
            results = list(pool.map(compile_one, work))
        for result in results:
            if result.returncode != 0:
                print(result.stdout + result.stderr)
                return result.returncode
        binary.parent.mkdir(parents=True, exist_ok=True)
        command = [compiler, "-fsanitize=thread", "-fno-omit-frame-pointer", *lld_flags,
                   *[str(obj) for obj in objects], "-ldl", "-lm", "-lrt",
                   "-o", str(binary)]
        build = subprocess.run(command, cwd=root, capture_output=True, text=True)
        if build.returncode != 0:
            print(build.stdout + build.stderr)
            return build.returncode
    if not binary.is_file():
        print(f"missing {binary}", file=sys.stderr)
        return 1
    print(f"built {binary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
