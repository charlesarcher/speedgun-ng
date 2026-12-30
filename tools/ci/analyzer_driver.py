#!/usr/bin/env python3
"""Run the configured analyzers over one static-analysis scope.

The workflow configures ci-ubuntu with compile_commands.json enabled. This
driver reads that database, selects the translation units of one scope, and
runs the same clang-tidy and cppcheck command lines CMake would run, through
the exact analyzer result cache. It does not compile or link the targets.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyzer_cache as cache

CXX_SUFFIXES = (".cpp", ".cc", ".cxx", ".C")
VENDORED_OUTPUT_PREFIXES = (
    "_yaml-cpp/",
    "_simdjson/",
    "_zlib/",
    "_hdrhistogram/",
)
LIBRARY_OUTPUT_PREFIXES = (
    "CMakeFiles/speedgun-ng_speedgun-ng.dir/",
    "CMakeFiles/speedgun-ng_harness.dir/",
)


def _hwloc_version(source_dir: Path) -> tuple[str, str, str, str, str]:
    version_file = source_dir / "external" / "hwloc" / "VERSION"
    fields: dict[str, str] = {}
    for line in version_file.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            fields[key.strip()] = value.strip().strip('"')
    major = fields.get("major", "0")
    minor = fields.get("minor", "0")
    release = fields.get("release", "0")
    greek = fields.get("greek", "")
    if fields.get("snapshot") == "1" and fields.get("snapshot_version"):
        snapshot = fields["snapshot_version"].replace("${major}", major).replace(
            "${minor}", minor).replace("${release}", release).replace("${greek}", greek)
    else:
        snapshot = f"{major}.{minor}"
        if release != "0":
            snapshot += f".{release}"
        if greek:
            snapshot += greek
    return major, minor, release, greek, snapshot


def _hwloc_config_text(source_dir: Path) -> str:
    major, minor, release, greek, snapshot = _hwloc_version(source_dir)
    path = source_dir / "external" / "hwloc" / "include" / "hwloc" / "autogen" / "config.h.in"
    text = path.read_text(encoding="utf-8")
    text = "/* include/hwloc/autogen/config.h.  Generated from config.h.in by configure.  */\n" + text
    replacements = [
        ("#undef HWLOC_VERSION\n", f'#define HWLOC_VERSION "{snapshot}"\n'),
        ("#undef HWLOC_VERSION_MAJOR\n", f"#define HWLOC_VERSION_MAJOR {major}\n"),
        ("#undef HWLOC_VERSION_MINOR\n", f"#define HWLOC_VERSION_MINOR {minor}\n"),
        ("#undef HWLOC_VERSION_RELEASE\n", f"#define HWLOC_VERSION_RELEASE {release}\n"),
        ("#undef HWLOC_VERSION_GREEK\n", f'#define HWLOC_VERSION_GREEK "{greek}"\n'),
        ("#undef HWLOC_LINUX_SYS\n", "#define HWLOC_LINUX_SYS 1\n"),
        ("#undef HWLOC_HAVE_CPU_SET\n", "#define HWLOC_HAVE_CPU_SET 1\n"),
        ("#undef HWLOC_HAVE_WINDOWS_H\n", "/* #undef HWLOC_HAVE_WINDOWS_H */\n"),
        ("#undef hwloc_pid_t\n", "#define hwloc_pid_t pid_t\n"),
        ("#undef hwloc_thread_t\n", "#define hwloc_thread_t pthread_t\n"),
        ("#  undef HWLOC_HAVE_STDINT_H\n", "#  define HWLOC_HAVE_STDINT_H 1\n"),
        ("#undef HWLOC_HAVE_32BITS_PCI_DOMAIN\n",
         "/* #undef HWLOC_HAVE_32BITS_PCI_DOMAIN */\n"),
        ("#undef HWLOC_SYM_TRANSFORM\n", "#define HWLOC_SYM_TRANSFORM 1\n"),
        ("#undef HWLOC_SYM_PREFIX\n", "#define HWLOC_SYM_PREFIX sg_\n"),
        ("#undef HWLOC_SYM_PREFIX_CAPS\n", "#define HWLOC_SYM_PREFIX_CAPS SG_\n"),
    ]
    for component in (
        "HWLOC_PCI_COMPONENT_BUILTIN",
        "HWLOC_OPENCL_COMPONENT_BUILTIN",
        "HWLOC_CUDA_COMPONENT_BUILTIN",
        "HWLOC_NVML_COMPONENT_BUILTIN",
        "HWLOC_RSMI_COMPONENT_BUILTIN",
        "HWLOC_LEVELZERO_COMPONENT_BUILTIN",
        "HWLOC_GL_COMPONENT_BUILTIN",
        "HWLOC_XML_LIBXML_COMPONENT_BUILTIN",
    ):
        replacements.append(
            (f"#undef {component}\n", f"/* #undef {component} */\n")
        )
    for old, new in replacements:
        if old in text:
            text = text.replace(old, new, 1)
    return text


def ensure_hwloc_headers(entries: list[dict], source_dir: Path) -> None:
    include_dirs: set[Path] = set()
    for entry in entries:
        for token in compile_tokens(entry):
            if "hwloc_vendor-prefix-" in token and token.endswith("/stage/include"):
                include_dirs.add(Path(token))
    source_include = source_dir / "external" / "hwloc" / "include"
    for include_dir in include_dirs:
        if (include_dir / "hwloc.h").is_file():
            continue
        include_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source_include, include_dir, dirs_exist_ok=True)
        config = include_dir / "hwloc" / "autogen" / "config.h"
        config.write_text(_hwloc_config_text(source_dir), encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="analyzer_driver.py")
    parser.add_argument("--scope", required=True, choices=("library", "tests", "examples"))
    parser.add_argument("--build-dir", default="build")
    parser.add_argument("--source-dir", default=None)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    return parser.parse_args(argv)


def is_cxx(entry: dict) -> bool:
    return str(entry.get("file", "")).endswith(CXX_SUFFIXES)


def normalized_output(entry: dict) -> str:
    return Path(str(entry.get("output", ""))).as_posix()


def classify(entry: dict) -> str | None:
    out = normalized_output(entry)
    if out.startswith(VENDORED_OUTPUT_PREFIXES):
        return "vendored"
    source = Path(str(entry.get("file", ""))).as_posix()
    if out.startswith(LIBRARY_OUTPUT_PREFIXES):
        if "/generated/pmu_events/" in source:
            return "generated"
        return "library"
    if out.startswith("test/CMakeFiles/"):
        return "test"
    if out.startswith("example/CMakeFiles/"):
        return "example"
    if source.startswith("/") or "/external/" in source:
        return None
    return None


def select_entries(all_entries: list[dict], scope: str) -> tuple[list[dict], list[dict]]:
    cxx = [entry for entry in all_entries if is_cxx(entry)]
    by_kind: dict[str, list[dict]] = {}
    for entry in cxx:
        kind = classify(entry)
        if kind is not None:
            by_kind.setdefault(kind, []).append(entry)
    vendored = by_kind.get("vendored", [])
    library = by_kind.get("library", [])
    generated = by_kind.get("generated", [])
    tests = by_kind.get("test", [])
    examples = by_kind.get("example", [])
    if scope == "library":
        units = library + generated + vendored
        analyzable = library
    elif scope == "tests":
        units = tests + vendored
        analyzable = tests
    else:
        units = examples + vendored
        analyzable = examples
    return units, analyzable


def real_tool(name: str) -> str | None:
    wrapper = (Path(__file__).resolve().parent / "analyzer_wrapper.sh").resolve()
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if not directory:
            continue
        candidate = Path(directory) / name
        if not candidate.is_file() or not os.access(candidate, os.X_OK):
            continue
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        if resolved == wrapper:
            continue
        return str(candidate)
    return None


def compile_tokens(entry: dict) -> list[str]:
    return shlex.split(str(entry["command"]))


def tidy_args(entry: dict, source_dir: Path) -> list[str]:
    tokens = compile_tokens(entry)
    output = str(entry["output"])
    if "-o" in tokens:
        at = tokens.index("-o")
        object_arg = tokens[at + 1]
        if "-MD" not in tokens:
            tokens = (
                tokens[:at]
                + ["-MD", "-MT", output, "-MF", object_arg + ".d"]
                + tokens[at:]
            )
    prefix = [
        f"--header-filter=^{source_dir}/",
        f"--exclude-header-filter=^{source_dir}/external/",
        "--extra-arg-before=--driver-mode=g++",
        str(entry["file"]),
        "--",
    ]
    return prefix + tokens


def cppcheck_args(entry: dict) -> list[str]:
    tokens = compile_tokens(entry)
    args = ["--inline-suppr"]
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token in ("-D", "-U", "-I") and index + 1 < len(tokens):
            args.extend((token, tokens[index + 1]))
            index += 2
            continue
        if token.startswith(("-D", "-U", "-I")) and len(token) > 2:
            args.append(token)
        index += 1
    args.append(str(entry["file"]))
    return args


def run_entry(
    entry: dict,
    source_dir: Path,
    tidy: str,
    cppcheck: str,
    root: Path,
) -> tuple[int, bytes]:
    cwd = str(entry.get("directory") or source_dir)
    chunks: list[bytes] = []
    status = 0
    try:
        for tool, real, args in (
            ("clang-tidy", tidy, tidy_args(entry, source_dir)),
            ("cppcheck", cppcheck, cppcheck_args(entry)),
        ):
            rc, out, err = cache.run_cached(tool, real, args, root, cwd=cwd)
            chunks.extend((out, err))
            if rc:
                status = rc
    except Exception as exc:  # noqa: BLE001 - report the failure in the log
        status = 1
        chunks.append(f"analyzer driver failure: {exc}\n".encode())
    return status, b"".join(chunks)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    source_dir = Path(args.source_dir or Path(__file__).resolve().parents[2]).resolve()
    build_dir = Path(args.build_dir)
    commands_path = build_dir / "compile_commands.json"
    if not commands_path.is_file():
        sys.stderr.write(f"analyzer_driver: missing {commands_path}\n")
        return 2
    root = cache.cache_root()
    if root is None:
        sys.stderr.write("analyzer_driver: SPEEDGUN_ANALYZER_CACHE is unset\n")
        return 2
    tidy = real_tool("clang-tidy")
    cppcheck = real_tool("cppcheck")
    if tidy is None or cppcheck is None:
        sys.stderr.write("analyzer_driver: clang-tidy or cppcheck is missing from PATH\n")
        return 2
    entries = json.loads(commands_path.read_text(encoding="utf-8"))
    units, analyzable = select_entries(entries, args.scope)
    if args.shards > 1:
        if args.shard < 0 or args.shard >= args.shards:
            sys.stderr.write(f"analyzer_driver: invalid shard {args.shard}/{args.shards}\n")
            return 2
        analyzable_sorted = sorted(analyzable, key=normalized_output)
        analyzable = [e for idx, e in enumerate(analyzable_sorted) if idx % args.shards == args.shard]
        kept = {normalized_output(e) for e in analyzable}
        units = [e for e in units if normalized_output(e) in kept]
    ensure_hwloc_headers(entries, source_dir)
    cache.FILE_HASH_MEMO = {}
    results: dict[str, tuple[int, bytes]] = {}
    failures = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {
            pool.submit(run_entry, entry, source_dir, tidy, cppcheck, root): entry
            for entry in analyzable
        }
        for future in concurrent.futures.as_completed(futures):
            entry = futures[future]
            status, output = future.result()
            results[normalized_output(entry)] = (status, output)
            if status:
                failures += 1
    total = len(units)
    for number, entry in enumerate(units, 1):
        out = normalized_output(entry)
        print(f"[{number * 100 // max(total, 1):3d}%] Building CXX object {out}")
        result = results.get(out)
        if result is None:
            continue
        _, payload = result
        if payload:
            sys.stdout.flush()
            sys.stdout.buffer.write(payload)
            sys.stdout.buffer.flush()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
