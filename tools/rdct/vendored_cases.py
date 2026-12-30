#!/usr/bin/env python3
"""Vendored integration cases.

One case per vendored check. Each case runs the behavior its record states:
a git pin, a scratch configure, a compile failure, a build artifact test, or a
symbol audit. No numbered alias shares one check, and no case decides more
than three records.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "build"

PINS = {
    "external/hwloc": "b5660dff631a171a96a4b3abf5a170c9cf62d6ef",
    "external/simdjson": "f5de14f09256982933af2849beb43778bd421ca7",
    "external/hdrhistogram_c": "18c7a324383dded1451d15621cd018b0048057d0",
    "external/zlib": "da607da739fa6047df13e66a2af6b8bec7c2a498",
    "external/yaml-cpp": "56e3bb550c91fd7005566f19c079cb7a503223cf",
    "external/quill": "eb802a37c7d585840324886a3d8648c9c2159952",
}

COMPONENTS = {
    "hwloc": dict(path="external/hwloc", label="hwloc",
                  license=["external/hwloc/COPYING"],
                  purity="tools/hwloc/hwloc_purity_scan.sh",
                  symbol="tools/hwloc/hwloc_nm_proof.sh",
                  gate="source/hwloc/hwloc_gate.cpp",
                  include=["external/hwloc/include"], build_dir="", archive="libhwloc"),
    "simdjson": dict(path="external/simdjson", label="simdjson",
                     license=["external/simdjson/LICENSE"],
                     purity="tools/simdjson/simdjson_purity_scan.sh",
                     symbol="tools/simdjson/simdjson_nm_proof.sh",
                     gate="source/simdjson/simdjson_gate.cpp",
                     include=["external/simdjson/include"], build_dir="_simdjson",
                     archive="libsimdjson"),
    "hdrhistogram": dict(path="external/hdrhistogram_c", label="hdrhistogram_c",
                         license=["external/hdrhistogram_c/LICENSE.txt", "external/hdrhistogram_c/COPYING.txt", "external/zlib/LICENSE"],
                         purity="tools/hdrhistogram/hdrhistogram_purity_scan.sh",
                         symbol="tools/hdrhistogram/hdrhistogram_nm_proof.sh",
                         gate="source/hdrhistogram/hdrhistogram_gate.cpp",
                         include=["external/hdrhistogram_c/include"],
                         build_dir="_hdrhistogram", archive="libhdr_histogram"),
    "zlib": dict(path="external/zlib", label="zlib",
                 license=["external/zlib/LICENSE"],
                 purity="tools/zlib/zlib_purity_scan.sh",
                 symbol="tools/zlib/zlib_nm_proof.sh",
                 gate="source/zlib/zlib_gate.cpp",
                 include=["external/zlib", "_zlib"], build_dir="_zlib", archive="libz"),
    "yaml_cpp": dict(path="external/yaml-cpp", label="yaml-cpp",
                     license=["external/yaml-cpp/LICENSE"],
                     purity="tools/yaml/yaml_purity_scan.sh",
                     symbol="tools/yaml/yaml_nm_proof.sh",
                     gate="source/yaml/yaml_gate.cpp",
                     include=["external/yaml-cpp/include"], build_dir="_yaml-cpp",
                     archive="libyaml-cpp"),
    "quill": dict(path="external/quill", label="quill",
                  license=["external/quill/LICENSE"],
                  purity="tools/quill/quill_purity_scan.sh", symbol=None,
                  gate="source/quill/quill_gate.cpp",
                  include=["external/quill/include"], build_dir="_quill", archive=None),
}

# A fake system install per consumer component: the package config, target
# and header that find_package(<package>) would resolve. The consumer cases
# plant one under a temporary prefix and require the log to name no path
# below it.
SYSTEM_PACKAGES = {
    "hwloc": dict(package="hwloc", target="hwloc::hwloc",
                  header="hwloc.h", token="hwloc"),
    "simdjson": dict(package="simdjson", target="simdjson::simdjson",
                     header="simdjson.h", token="simdjson"),
    "hdrhistogram": dict(package="hdrhistogram", target="hdrhistogram::hdrhistogram",
                         header="hdr/hdr_histogram.h", token="hdr"),
    "yaml_cpp": dict(package="yaml-cpp", target="yaml-cpp::yaml-cpp",
                     header="yaml-cpp/yaml.h", token="yaml"),
    "quill": dict(package="quill", target="quill::quill",
                  header="quill/Backend.h", token="quill"),
}

SYMBOL_TOKENS = {"hwloc": "hwloc", "simdjson": "simdjson", "hdrhistogram": "hdr",
                 "zlib": "zlib", "yaml_cpp": "yaml", "quill": "quill"}


WRONG_HEADERS = {
    "hwloc": {"hwloc.h": "#ifndef WRONG_HWLOC_H\n#define WRONG_HWLOC_H\n"
                         "#define HWLOC_VERSION_MAJOR 3\n#define HWLOC_VERSION_MINOR 0\n"
                         "#define HWLOC_VERSION_RELEASE 0\n"
                         "int hwloc_get_api_version(void);\n#endif\n"},
    "simdjson": {"simdjson.h": "#ifndef WRONG_SIMDJSON_H\n#define WRONG_SIMDJSON_H\n"
                               "namespace simdjson {\nconstexpr int SIMDJSON_VERSION_MAJOR = 3;\n"
                               "constexpr int SIMDJSON_VERSION_MINOR = 0;\n"
                               "constexpr int SIMDJSON_VERSION_REVISION = 0;\n"
                               "auto get_active_implementation() -> int;\n}\n#endif\n"},
    "hdrhistogram": {"hdr/hdr_histogram.h": "#ifndef WRONG_HDR_H\n#define WRONG_HDR_H\n"
                                             "auto hdr_alloc(void) -> void*;\n#endif\n",
                     "hdr/hdr_histogram_version.h": "#ifndef WRONG_HDR_VERSION_H\n"
                                                    "#define WRONG_HDR_VERSION_H\n"
                                                    "#define HDR_HISTOGRAM_VERSION \"0.10.0\"\n#endif\n"},
    "zlib": {"zlib.h": "#ifndef WRONG_ZLIB_H\n#define WRONG_ZLIB_H\n"
                       "#define ZLIB_VERSION \"1.2.0\"\n#define ZLIB_VERNUM 0x1200u\n"
                       "const char* zlibVersion(void);\n#endif\n"},
    "quill": {"quill/Backend.h": "#ifndef WRONG_QUILL_BACKEND_H\n#define WRONG_QUILL_BACKEND_H\n"
                                 "namespace quill {\nconstexpr int VersionMajor = 12;\n"
                                 "constexpr int VersionMinor = 0;\nconstexpr int VersionPatch = 0;\n"
                                 "constexpr int Version = 120000;\n"
                                 "namespace v13 { constexpr int VersionMajor = 12; }\n}\n#endif\n"},
}


def quill_version_plant(major: int, minor: int, patch: int, packed: int,
                        namespace: str) -> dict[str, str]:
    """One planted Backend header that changes exactly one version fact."""
    return {"quill/Backend.h":
            "#ifndef WRONG_QUILL_BACKEND_H\n#define WRONG_QUILL_BACKEND_H\n"
            "namespace quill {\n"
            f"constexpr int VersionMajor = {major};\n"
            f"constexpr int VersionMinor = {minor};\n"
            f"constexpr int VersionPatch = {patch};\n"
            f"constexpr int Version = {packed};\n"
            f"namespace {namespace} {{ constexpr int VersionMajor = {major}; }}\n"
            "}\n#endif\n"}


# One plant per version fact, each with every other fact at the pinned value:
# a gate that checks only the major version passes all but the first, and a
# gate that checks the constants but not the inline namespace passes the rest.
QUILL_VERSION_PLANTS = {
    "major": quill_version_plant(12, 0, 0, 130000, "v13"),
    "minor": quill_version_plant(13, 1, 0, 130000, "v13"),
    "patch": quill_version_plant(13, 0, 1, 130000, "v13"),
    "packed": quill_version_plant(13, 0, 0, 130001, "v13"),
    "namespace": quill_version_plant(13, 0, 0, 130000, "v12"),
}

_CACHE = {}


def read(rel: str) -> str:
    path = ROOT / rel
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def run(command, cwd=None, env=None, timeout=180):
    return subprocess.run(command, cwd=str(cwd or ROOT), capture_output=True,
                          text=True, env=env, timeout=timeout)


def git(*args):
    return run(["git", "-c", "safe.directory=" + str(ROOT), *args])


_CACHE_LOCKS: dict[object, threading.Lock] = {}
_CACHE_LOCKS_GUARD = threading.Lock()


def cached(key, factory):
    if key in _CACHE:
        return _CACHE[key]
    with _CACHE_LOCKS_GUARD:
        lock = _CACHE_LOCKS.setdefault(key, threading.Lock())
    with lock:
        if key not in _CACHE:
            _CACHE[key] = factory()
    return _CACHE[key]


def include_dirs(component: str) -> list[Path]:
    dirs = []
    if component == "hwloc":
        staged = sorted(BUILD.glob("hwloc_vendor-prefix-*/stage/include"))
        if staged:
            dirs.append(staged[0])
    for rel in COMPONENTS[component]["include"]:
        if rel.startswith("external/"):
            dirs.append(ROOT / rel)
        else:
            dirs.append(BUILD / rel)
    return dirs


def pin_ok(path: str) -> bool:
    proc = git("ls-tree", "HEAD", path)
    if proc.returncode != 0 or "commit" not in proc.stdout:
        return False
    fields = proc.stdout.split("\t")[0].split()
    return bool(fields) and fields[-1] == PINS[path]


def license_ok(*rels: str) -> bool:
    for rel in rels:
        if not (ROOT / rel).is_file():
            return False
        owner = next((value["path"] for value in COMPONENTS.values()
                      if rel.startswith(value["path"] + "/")), None)
        if owner is None:
            return False
        inside = rel[len(owner) + 1:]
        listing = subprocess.run(
            ["git", "-c", "safe.directory=" + str(ROOT / owner), "-C", owner,
             "ls-files", "--error-unmatch", "--", inside],
            cwd=str(ROOT), capture_output=True)
        if listing.returncode != 0:
            return False
        with tempfile.TemporaryDirectory(prefix="rdct-archive-") as tmp:
            target = Path(tmp) / "source.tar"
            archive = subprocess.run(
                ["git", "-c", "safe.directory=" + str(ROOT / owner), "-C", owner,
                 "archive", "--format=tar", "--output", str(target), "HEAD", "--", inside],
                cwd=str(ROOT), capture_output=True)
            if archive.returncode != 0 or not target.is_file():
                return False
            listed = run(["tar", "-tf", str(target)])
            if inside not in listed.stdout:
                return False
    return True


def repin_ok(label: str, submodule: str, bump: str) -> bool:
    page = read("docs/pages/building.md")
    start = page.find("### " + label)
    if start < 0:
        return False
    section = page[start:start + 800]
    return ("git -C " + submodule + " checkout") in section and bump.lower() in section.lower()


DOC_SECTIONS = {
    "hwloc": ("external/hwloc", "Bump"),
    "simdjson": ("external/simdjson", "Bump"),
    "hdrhistogram_c": ("external/hdrhistogram_c", "Bump"),
    "yaml-cpp": ("external/yaml-cpp", "bump"),
    "quill": ("external/quill", "bump"),
}


def docs_all_ok() -> bool:
    return all(repin_ok(label, path, bump) for label, (path, bump) in DOC_SECTIONS.items())


def pristine_ok(component: str) -> bool:
    status = git("-C", COMPONENTS[component]["path"], "status", "--porcelain")
    if status.returncode != 0 or status.stdout.strip():
        return False
    build_dir = COMPONENTS[component]["build_dir"]
    if build_dir:
        return (BUILD / build_dir).is_dir()
    return any(BUILD.glob("hwloc_vendor-prefix-*"))


def script_ok(script: str, build: bool = False) -> bool:
    path = ROOT / script
    if not path.exists():
        return False
    command = ["bash", str(path), str(ROOT)] + ([str(BUILD)] if build else [])
    return run(command).returncode == 0


def script_text(script: str, build: bool = False) -> str:
    path = ROOT / script
    if not path.exists():
        return ""
    command = ["bash", str(path), str(ROOT)] + ([str(BUILD)] if build else [])
    proc = run(command)
    return proc.stdout + proc.stderr


def scratch_source(component: str) -> Path:
    name = Path(COMPONENTS[component]["path"]).name
    tmp = Path(tempfile.mkdtemp(prefix="rdct-bracket-"))
    (tmp / "external").mkdir()
    for entry in (ROOT / "external").iterdir():
        if entry.name == name:
            continue
        os.symlink(entry, tmp / "external" / entry.name, target_is_directory=entry.is_dir())
    (tmp / "external" / name).mkdir()
    shutil.copy(ROOT / "CMakeLists.txt", tmp / "CMakeLists.txt")
    shutil.copytree(ROOT / "cmake", tmp / "cmake")
    return tmp


def empty_ok(component: str) -> bool:
    def build():
        tmp = scratch_source(component)
        proc = run(["cmake", "-S", str(tmp), "-B", str(tmp / "b"),
                    "-DCMAKE_BUILD_TYPE=Release"])
        text = re.sub(r"\s+", " ", proc.stdout + proc.stderr)
        return (proc.returncode != 0
                and "git submodule update --init" in text
                and COMPONENTS[component]["path"] in text)
    return cached("empty:" + component, build)


def host_tool_ok() -> bool:
    def build():
        tmp = Path(tempfile.mkdtemp(prefix="rdct-tools-"))
        (tmp / "external").mkdir()
        for entry in (ROOT / "external").iterdir():
            os.symlink(entry, tmp / "external" / entry.name,
                       target_is_directory=entry.is_dir())
        shutil.copy(ROOT / "CMakeLists.txt", tmp / "CMakeLists.txt")
        shutil.copytree(ROOT / "cmake", tmp / "cmake")
        proc = run(["cmake", "-S", str(tmp), "-B", str(tmp / "b"),
                    "-DCMAKE_BUILD_TYPE=Release",
                    "-DIAS_PROG_AUTOCONF=", "-DIAS_PROG_AUTOMAKE=",
                    "-DIAS_PROG_LIBTOOL="])
        text = re.sub(r"\s+", " ", proc.stdout + proc.stderr)
        return (proc.returncode != 0 and "host tools missing" in text
                and "autoconf" in text and "automake" in text and "libtool" in text)
    return cached("host-tools", build)


def yaml_version_ok() -> bool:
    def build():
        tmp = Path(tempfile.mkdtemp(prefix="rdct-yamlver-"))
        (tmp / "external").mkdir()
        for entry in (ROOT / "external").iterdir():
            if entry.name == "yaml-cpp":
                continue
            os.symlink(entry, tmp / "external" / entry.name, target_is_directory=entry.is_dir())
        shutil.copytree(ROOT / "external" / "yaml-cpp", tmp / "external" / "yaml-cpp", symlinks=True)
        declaration = tmp / "external" / "yaml-cpp" / "CMakeLists.txt"
        text = declaration.read_text(encoding="utf-8", errors="ignore")
        changed = re.sub(r"(project\(\s*YAML_CPP[^)]*VERSION\s+)([0-9.]+)",
                         r"\g<1>0.8.0", text, count=1)
        if changed == text:
            return False
        declaration.write_text(changed, encoding="utf-8")
        shutil.copy(ROOT / "CMakeLists.txt", tmp / "CMakeLists.txt")
        shutil.copytree(ROOT / "cmake", tmp / "cmake")
        proc = run(["cmake", "-S", str(tmp), "-B", str(tmp / "b"),
                    "-DCMAKE_BUILD_TYPE=Release"])
        plain = re.sub(r"\s+", " ", proc.stdout + proc.stderr)
        return (proc.returncode != 0 and "declares version 0.8.0" in plain
                and "expected 0.9.0" in plain)
    return cached("yaml-version", build)


def quill_scratch():
    def build():
        tmp = Path(tempfile.mkdtemp(prefix="rdct-quill-"))
        proc = run(["cmake", "-S", str(ROOT), "-B", str(tmp),
                    "-DCMAKE_BUILD_TYPE=Debug",
                    "-DQUILL_BUILD_TESTS=ON", "-DQUILL_ENABLE_INSTALL=ON",
                    "-DQUILL_BUILD_EXAMPLES=ON"])
        return tmp, proc
    return cached("quill-scratch", build)


def gate_command(component: str, scratch: Path | None) -> list[str]:
    command = [os.environ.get("CXX", "c++"), "-std=c++23", "-fsyntax-only"]
    if scratch is not None:
        command += ["-I", str(scratch)]
    for directory in include_dirs(component):
        command += ["-I", str(directory)]
    command += [str(ROOT / COMPONENTS[component]["gate"])]
    return command


def gate_compiles(component: str, scratch: Path | None) -> bool:
    return run(gate_command(component, scratch)).returncode == 0


def gate_plant_exit(component: str, headers: dict[str, str]) -> int:
    """Compile the gate against one planted header set, return the exit code."""
    with tempfile.TemporaryDirectory(prefix="rdct-gate-plant-") as tmp:
        scratch = Path(tmp)
        for name, body in headers.items():
            path = scratch / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        return run(gate_command(component, scratch)).returncode


def gate_ok(component: str) -> bool:
    if not gate_compiles(component, None):
        return False
    headers = WRONG_HEADERS.get(component)
    if not headers:
        return False
    with tempfile.TemporaryDirectory(prefix="rdct-gate-") as tmp:
        scratch = Path(tmp)
        for name, body in headers.items():
            path = scratch / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        return not gate_compiles(component, scratch)


def gate_diagnostic(component: str) -> tuple[bool, str]:
    headers = WRONG_HEADERS.get(component, {})
    with tempfile.TemporaryDirectory(prefix="rdct-gate-diag-") as tmp:
        scratch = Path(tmp)
        for name, body in headers.items():
            path = scratch / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        command = [os.environ.get("CXX", "c++"), "-std=c++23", "-fsyntax-only",
                   "-I", str(scratch)]
        for directory in include_dirs(component):
            command += ["-I", str(directory)]
        command += [str(ROOT / COMPONENTS[component]["gate"])]
        proc = run(command)
        return proc.returncode != 0, proc.stdout + proc.stderr


def quill_gate_versions_ok() -> bool:
    """The pinned header compiles, and each single-fact plant fails alone."""
    ok = gate_ok("quill")
    for fact, headers in QUILL_VERSION_PLANTS.items():
        status = gate_plant_exit("quill", headers)
        print(f"quill gate {fact} version fact: exit {status}")
        ok = ok and status != 0
    return ok


def stamp_ok() -> bool:
    base = {"COMPILER": "gcc", "COMPILER_VERSION": "1", "BUILD_TYPE": "Release",
            "SANITIZER": "OFF", "SUBMODULE_SHA": "abc", "CONFIGURE_ARGS": "--a"}
    changed = {"COMPILER": "clang", "COMPILER_VERSION": "2", "BUILD_TYPE": "Debug",
               "SANITIZER": "ON", "SUBMODULE_SHA": "def", "CONFIGURE_ARGS": "--b"}

    def arguments(values):
        return ("COMPILER {COMPILER} COMPILER_VERSION {COMPILER_VERSION} "
                "BUILD_TYPE {BUILD_TYPE} SANITIZER {SANITIZER} "
                "SUBMODULE_SHA {SUBMODULE_SHA} CONFIGURE_ARGS {CONFIGURE_ARGS}").format(**values)

    lines = ["include(" + str(ROOT / "cmake/vendor_stamp.cmake") + ")",
             "speedgun_vendor_stamp_prefix(BASE " + arguments(base) + ")",
             "message(STATUS \"PREFIX BASE=${BASE}\")",
             "speedgun_vendor_stamp_prefix(AGAIN " + arguments(base) + ")",
             "if(NOT BASE STREQUAL AGAIN)",
             "  message(FATAL_ERROR \"the same fields changed the prefix\")",
             "endif()"]
    for field in base:
        variant = dict(base)
        variant[field] = changed[field]
        lines += ["speedgun_vendor_stamp_prefix(V_" + field + " " + arguments(variant) + ")",
                  "message(STATUS \"PREFIX " + field + "=${V_" + field + "}\")",
                  "if(BASE STREQUAL V_" + field + ")",
                  "  message(FATAL_ERROR \"the " + field + " change kept the prefix\")",
                  "endif()"]
    with tempfile.TemporaryDirectory(prefix="rdct-stamp-") as tmp:
        script = Path(tmp) / "stamp.cmake"
        script.write_text("\n".join(lines) + "\n", encoding="utf-8")
        proc = run(["cmake", "-P", str(script)])
        if proc.returncode != 0:
            return False
        prefixes = dict(re.findall(r"PREFIX (\w+)=(\S+)", proc.stdout + proc.stderr))
        values = set(prefixes.values())
        return (len(prefixes) == 7 and len(values) == 7
                and all(re.fullmatch(r"[0-9a-f]{8}", value) for value in values))


OPTIONAL_FEATURES_PROBE = """#include "private/autogen/config.h"
#if defined(HWLOC_HAVE_CAIRO) || defined(HWLOC_HAVE_CUDART) || \
    defined(HWLOC_HAVE_CUDA) || defined(HWLOC_HAVE_GL) || \
    defined(HWLOC_HAVE_LEVELZERO) || defined(HWLOC_HAVE_LIBUDEV) || \
    defined(HWLOC_HAVE_LIBXML2) || defined(HWLOC_HAVE_NVML) || \
    defined(HWLOC_HAVE_OPENCL) || defined(HWLOC_HAVE_PLUGINS) || \
    defined(HWLOC_HAVE_RSMI) || defined(HWLOC_HAVE_LINUXPCI)
#error optional hwloc feature enabled
#endif
#include <hwloc.h>
#if defined(HWLOC_PCI_COMPONENT_BUILTIN) || \
    defined(HWLOC_OPENCL_COMPONENT_BUILTIN) || \
    defined(HWLOC_CUDA_COMPONENT_BUILTIN) || \
    defined(HWLOC_NVML_COMPONENT_BUILTIN) || \
    defined(HWLOC_RSMI_COMPONENT_BUILTIN) || \
    defined(HWLOC_LEVELZERO_COMPONENT_BUILTIN) || \
    defined(HWLOC_GL_COMPONENT_BUILTIN) || \
    defined(HWLOC_XML_LIBXML_COMPONENT_BUILTIN)
#error optional hwloc component builtin
#endif
int main(void) { return hwloc_get_api_version() == 0; }
"""


def hwloc_stage_tree(root: Path) -> tuple[Path | None, str]:
    build_make = root / "CMakeFiles" / "hwloc_vendor-ep.dir" / "build.make"
    prefixes: list[str] = []
    if build_make.is_file():
        prefixes = sorted(set(re.findall(
            r"hwloc_vendor-prefix-[0-9a-f]+",
            build_make.read_text(encoding="utf-8", errors="ignore"))))
        if len(prefixes) > 1:
            return None, "multiple hwloc_vendor-prefix references in build.make"
        if len(prefixes) == 1:
            return root / prefixes[0] / "stage", ""
    dirs = sorted(path for path in root.glob("hwloc_vendor-prefix-*") if path.is_dir())
    if len(dirs) != 1:
        return None, "no unique hwloc_vendor-prefix directory"
    return dirs[0] / "stage", ""


def optional_features_detail(root: Path = BUILD) -> tuple[bool, str]:
    stage, reason = hwloc_stage_tree(root)
    if stage is None:
        return False, reason
    public = stage / "include" / "hwloc" / "autogen" / "config.h"
    private = stage / "include" / "private" / "autogen" / "config.h"
    archive = stage / "lib" / "libhwloc_embedded.a"
    if not all(path.is_file() for path in (public, private, archive)):
        return False, "missing generated hwloc stage headers or embedded archive"
    public_text = public.read_text(encoding="utf-8", errors="ignore")
    private_text = private.read_text(encoding="utf-8", errors="ignore")
    if "#define HWLOC_SYM_PREFIX sg_" not in public_text:
        return False, "generated hwloc config does not define HWLOC_SYM_PREFIX sg_"
    if re.search(r"^\s*#\s*define\s+HWLOC_[A-Z0-9_]+_COMPONENT_BUILTIN\b",
                 public_text, re.M):
        return False, "generated hwloc config defines an optional builtin component"
    for name in ("CAIRO", "CUDART", "CUDA", "GL", "LEVELZERO", "LIBUDEV",
                 "LIBXML2", "NVML", "OPENCL", "PLUGINS", "RSMI", "LINUXPCI"):
        if re.search(r"^\s*#\s*define\s+HWLOC_HAVE_" + name + r"\b",
                     private_text, re.M):
            return False, f"generated hwloc config enables HWLOC_HAVE_{name}"
    with tempfile.TemporaryDirectory(prefix="rdct-hwloc-optional-") as tmp:
        source = Path(tmp) / "probe.c"
        binary = Path(tmp) / "probe"
        source.write_text(OPTIONAL_FEATURES_PROBE, encoding="utf-8")
        compile_run = subprocess.run(
            ["cc", "-std=c11", "-I", str(stage / "include"), str(source),
             str(archive), "-lm", "-lpthread", "-o", str(binary)],
            capture_output=True, text=True, check=False)
        if compile_run.returncode != 0:
            return False, (f"compile probe failed exit {compile_run.returncode}: "
                           + compile_run.stderr.strip()[:200])
        run_probe = subprocess.run([str(binary)], capture_output=True,
                                   text=True, check=False)
        if run_probe.returncode != 0:
            return False, f"probe failed exit {run_probe.returncode}"
    return True, "compile exit 0; probe exit 0"


def optional_features_ok(root: Path = BUILD) -> bool:
    return optional_features_detail(root)[0]


def bootstrap_ok() -> bool:
    status = git("-C", COMPONENTS["hwloc"]["path"], "status", "--porcelain")
    copies = sorted(BUILD.glob("hwloc_vendor-prefix-*/src/configure"))
    return status.returncode == 0 and not status.stdout.strip() and bool(copies)


def module_text() -> str:
    return read("cmake/import_autotools_submodule.cmake")


def hwloc_target_dry_run() -> bool:
    return run(["cmake", "--build", str(BUILD), "--target", "hwloc_vendor-ep",
                "--", "-n"]).returncode == 0


def module_inputs_documented_ok() -> bool:
    text = module_text()
    return all(name in text for name in ("NAME", "SUBMODULE_DIR", "BOOTSTRAP",
                                          "CONFIGURE_ARGS", "ARCHIVE", "MERGE_INTO"))


def module_static_ok(root: str) -> bool:
    return (module_inputs_documented_ok()
            and "include(import_autotools_submodule)" in root
            and "list(APPEND CMAKE_MODULE_PATH" in root
            and root.count("import_autotools_submodule(") == 1)


def module_reusable_ok() -> bool:
    return module_static_ok(read("CMakeLists.txt")) and hwloc_target_dry_run()


def module_build_invariants_ok() -> bool:
    text = module_text()
    commands = sorted(BUILD.glob("hwloc_vendor-prefix-*/tmp/*-cfgcmd.txt"))
    recorded = commands[0].read_text(encoding="utf-8", errors="ignore") if commands else ""
    return (hwloc_target_dry_run()
            and "CONFIGURE_HANDLED_BY_BUILD ON" in text
            and "BUILD_BYPRODUCTS" in text
            and 'UPDATE_COMMAND ""' in text
            and "DOWNLOAD_COMMAND" in text
            and "http://" not in recorded and "https://" not in recorded)


def platform_blocks_ok() -> bool:
    text = module_text()
    return (hwloc_target_dry_run() and "if(WIN32)" in text
            and "elseif(UNIX OR APPLE)" in text
            and "Supported set: Linux" in text)


def private_prefix_ok() -> bool:
    install = install_tree()
    stages = sorted(BUILD.glob("hwloc_vendor-prefix-*"))
    cache = BUILD / "CMakeCache.txt"
    prefix = ""
    if cache.is_file():
        match = re.search(r"^CMAKE_INSTALL_PREFIX:PATH=(.+)$",
                          cache.read_text(encoding="utf-8", errors="ignore"), re.M)
        prefix = match.group(1) if match else ""
    return (install["ok"] and all("hwloc" not in name for name in install["files"])
            and bool(stages) and bool(prefix)
            and not any(str(stage) in prefix for stage in stages))


def install_tree():
    def build():
        prefix = BUILD / "rdct-scratch" / "install-prefix"
        shutil.rmtree(prefix, ignore_errors=True)
        prefix.mkdir(parents=True, exist_ok=True)
        proc = run(["cmake", "--install", str(BUILD), "--prefix", str(prefix)])
        files = sorted(path.relative_to(prefix).as_posix()
                       for path in prefix.rglob("*") if path.is_file())
        texts = []
        for path in prefix.rglob("*"):
            if path.is_file() and path.suffix in {".cmake", ".txt", ".pc"}:
                texts.append(path.read_text(encoding="utf-8", errors="ignore"))
        return {"ok": proc.returncode == 0, "prefix": prefix, "files": files,
                "text": "\n".join(texts)}
    return cached("install", build)


def export_text() -> str:
    paths = sorted((BUILD / "export").rglob("*.cmake"))
    paths += sorted((BUILD / "CMakeFiles" / "Export").rglob("*Targets*.cmake"))
    return "".join(path.read_text(encoding="utf-8", errors="ignore") for path in paths)


def listing_clean(files: list[str], *tokens: str) -> bool:
    joined = "\n".join(files).lower()
    return all(token.lower() not in joined for token in tokens)


def text_clean(text: str, *tokens: str) -> bool:
    lowered = text.lower()
    return all(token.lower() not in lowered for token in tokens)


LEAK_PLANTS = {
    "hdr_histogram": ("include/hdr/hdr_histogram.h", "hdr_histogram_static"),
    "zlib": ("include/zlib.h", "zlibstatic"),
}


def install_leak_probe(token: str) -> bool:
    """A scratch prefix that plants the token must fail both checks.

    The clean prefix passes the file and text scans; writing the header
    and the export line makes each scan report the token, so a real leak
    cannot pass as a clean install.
    """
    header, target = LEAK_PLANTS[token]
    with tempfile.TemporaryDirectory(prefix="rdct-install-leak-") as tmp:
        prefix = Path(tmp)
        config = prefix / "lib" / "cmake" / "planted" / "plantedConfig.cmake"
        config.parent.mkdir(parents=True)
        config.write_text("set(planted_FOUND TRUE)\n", encoding="utf-8")
        files = [path.relative_to(prefix).as_posix()
                 for path in prefix.rglob("*") if path.is_file()]
        clean = (listing_clean(files, token)
                 and text_clean(config.read_text(encoding="utf-8"), token))
        planted_header = prefix / header
        planted_header.parent.mkdir(parents=True, exist_ok=True)
        planted_header.write_text("/* planted vendored header */\n", encoding="utf-8")
        config.write_text("add_library(" + target + " STATIC IMPORTED)\n",
                          encoding="utf-8")
        files = [path.relative_to(prefix).as_posix()
                 for path in prefix.rglob("*") if path.is_file()]
        return (clean
                and not listing_clean(files, token)
                and not text_clean(config.read_text(encoding="utf-8"), token))


def install_clean(*tokens: str) -> bool:
    install = install_tree()
    if not install["ok"]:
        return False
    return listing_clean(install["files"], *tokens)


def export_clean(*tokens: str) -> bool:
    install = install_tree()
    if not install["ok"]:
        return False
    return text_clean(export_text() + "\n" + install["text"], *tokens)


def link_lines() -> list[str]:
    found = [path.read_text(encoding="utf-8", errors="ignore")
             for path in sorted((BUILD / "test").glob("CMakeFiles/*/link.txt"))]
    if found:
        return found
    ninja = BUILD / "build.ninja"
    if not ninja.is_file():
        return []
    lines: list[str] = []
    header = ""
    for raw in ninja.read_text(encoding="utf-8", errors="ignore").splitlines():
        if raw.startswith("build test/") and "_EXECUTABLE_LINKER" in raw:
            header = raw.strip()
        elif raw.startswith("build "):
            header = ""
        elif header and raw.startswith("  LINK_LIBRARIES ="):
            lines.append(header + " " + raw.strip())
    return lines


def link_ok(component: str) -> bool:
    archive = COMPONENTS[component]["archive"]
    lines = link_lines()
    exported = export_text()
    if not lines or (archive is None and component != "quill"):
        return False
    token = "quill_dependency_check" if component == "quill" else archive
    real = any(token in line for line in lines) and token not in exported
    planted = [line.replace(token, "system_archive") for line in lines]
    return real and not any(token in line for line in planted)


def report_link(component: str, token: str | None = None) -> None:
    """Print the first link command that names the component's token."""
    token = token or COMPONENTS[component]["archive"]
    for line in link_lines():
        if token and token in line:
            print(f"{component} link line: {line}")
            return


def link_probe_flags() -> list[str]:
    """The instrumentation flags the vendored archives were compiled with."""
    flags = consumer_flags().split()
    return [flag for flag in flags
            if flag.startswith(("-fsanitize", "--coverage", "-fprofile-update",
                                "-fno-omit-frame-pointer"))]


LINK_PROBE_SOURCE = """#include <hdr/hdr_histogram.h>
#include <zlib.h>

int main(void)
{
    struct hdr_histogram *histogram = NULL;
    if (hdr_init(1, 1000, 3, &histogram) != 0)
    {
        return 1;
    }
    hdr_close(histogram);
    return zlibVersion()[0] == 0 ? 1 : 0;
}
"""


def link_probe() -> bool:
    """Link and run a tiny consumer of the two vendored archives.

    The probe calls hdr_init and zlibVersion, so dropping either archive
    leaves an undefined reference: the negative links show the dependency
    is load-bearing rather than a name in the link command.
    """
    hdr_archive = next(iter(sorted(
        (BUILD / COMPONENTS["hdrhistogram"]["build_dir"]).rglob("*hdr_histogram*.a"))), None)
    zlib_archive = BUILD / COMPONENTS["zlib"]["build_dir"] / "libz.a"
    if hdr_archive is None or not zlib_archive.is_file():
        return False
    with tempfile.TemporaryDirectory(prefix="rdct-link-") as tmp:
        source = Path(tmp) / "probe.c"
        source.write_text(LINK_PROBE_SOURCE, encoding="utf-8")
        binary = Path(tmp) / "probe"
        command = [os.environ.get("CC", "cc"), "-std=c11", "-DZ_PREFIX",
                   *link_probe_flags()]
        for directory in include_dirs("hdrhistogram") + include_dirs("zlib"):
            command += ["-I", str(directory)]
        command += [str(source), str(hdr_archive), str(zlib_archive),
                    "-lm", "-o", str(binary)]
        built = run(command)
        if built.returncode != 0 or not binary.is_file():
            return False
        ran = run([str(binary)])
        if ran.returncode != 0:
            return False
        for archive in (str(hdr_archive), str(zlib_archive)):
            dropped = run([item for item in command if item != archive])
            if (dropped.returncode == 0
                    or "undefined reference" not in dropped.stdout + dropped.stderr):
                return False
        return True


def _ccache_options() -> list[str]:
    if shutil.which("ccache") and os.environ.get("CCACHE_DISABLE") != "1":
        return ["-DCMAKE_CXX_COMPILER_LAUNCHER=ccache",
                "-DCMAKE_C_COMPILER_LAUNCHER=ccache"]
    return []


def shared_build():
    def build():
        tmp = BUILD / "rdct-scratch" / "shared-build"
        tmp.mkdir(parents=True, exist_ok=True)
        configure = run(["cmake", "-S", str(ROOT), "-B", str(tmp),
                         "-DBUILD_SHARED_LIBS=ON", "-DCMAKE_BUILD_TYPE=Release",
                         *_ccache_options()])
        if configure.returncode != 0:
            return None
        built = run(["cmake", "--build", str(tmp), "-j",
                     str(min(8, os.cpu_count() or 4)),
                     "--target", "speedgun-ng_speedgun-ng"], timeout=900)
        library = tmp / "libspeedgun-ng.so"
        return library if built.returncode == 0 and library.exists() else None
    return cached("shared", build)


def dynamic_symbols() -> list[str]:
    library = shared_build()
    if library is None:
        return []
    proc = run(["nm", "-D", "--defined-only", str(library)])
    names = []
    for line in proc.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 3:
            names.append(fields[-1])
    return names


def shared_absent(pattern: str) -> bool:
    names = dynamic_symbols()
    return bool(names) and not any(re.search(pattern, name, re.I) for name in names)


def shared_quill_ok() -> bool:
    names = dynamic_symbols()
    if not names:
        return False
    allow = {"_ZN5quill3v136detail13get_thread_idEv",
             "_ZN5quill3v136detail15get_thread_nameB5cxx11Ev"}
    actual = {name for name in names if re.search(r"5quill|8fmtquill", name)}
    return actual <= allow and not any("8fmtquill" in name for name in actual)


def shared_quill_namespace_ok() -> bool:
    names = dynamic_symbols()
    if not names:
        return False
    allow = {"_ZN5quill3v136detail13get_thread_idEv",
             "_ZN5quill3v136detail15get_thread_nameB5cxx11Ev"}
    quill = {name for name in names if "5quill" in name}
    return quill <= allow and not any("8fmtquill" in name for name in names)


def _ninja_block_lines(tree: Path, prefix: str) -> list[str]:
    ninja = tree / "build.ninja"
    if not ninja.is_file():
        return []
    in_block = False
    collected: list[str] = []
    for line in ninja.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("build "):
            in_block = prefix in line
        elif in_block and line.startswith("  "):
            collected.append(line.strip())
    return collected


def consumer_flags() -> str:
    """The project unit's compile flags, so the consumer links its archive."""
    makefile = BUILD / "CMakeFiles" / "speedgun-ng_speedgun-ng.dir" / "flags.make"
    if makefile.is_file():
        for line in makefile.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("CXX_FLAGS ="):
                return line.split("=", 1)[1].strip()
        return ""
    for line in _ninja_block_lines(BUILD, "CMakeFiles/speedgun-ng_speedgun-ng.dir/"):
        if line.startswith("FLAGS ="):
            return line.split("=", 1)[1].strip()
    return ""


def planted_system_package(root: Path, component: str) -> Path:
    """A fake system install that find_package(<package>) resolves."""
    spec = SYSTEM_PACKAGES[component]
    sysroot = root / ("rdct-system-" + component)
    include = sysroot / "include"
    header = include / spec["header"]
    header.parent.mkdir(parents=True, exist_ok=True)
    header.write_text("// planted system header\n", encoding="utf-8")
    config = (sysroot / "lib" / "cmake" / spec["package"]
              / (spec["package"] + "Config.cmake"))
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(
        "set(" + spec["package"] + "_FOUND TRUE)\n"
        "if(NOT TARGET " + spec["target"] + ")\n"
        "  add_library(" + spec["target"] + " INTERFACE IMPORTED)\n"
        "  set_target_properties(" + spec["target"] + " PROPERTIES"
        ' INTERFACE_INCLUDE_DIRECTORIES "' + str(include) + '")\n'
        "endif()\n", encoding="utf-8")
    return sysroot


def planted_package_probe(root: Path, component: str, sysroot: Path) -> bool:
    """Confirm the planted package resolves before the consumer runs."""
    spec = SYSTEM_PACKAGES[component]
    source = root / "probe"
    source.mkdir(parents=True, exist_ok=True)
    (source / "CMakeLists.txt").write_text(
        "cmake_minimum_required(VERSION 3.20)\n"
        "project(planted-" + component + " LANGUAGES CXX)\n"
        "find_package(" + spec["package"] + " CONFIG REQUIRED)\n"
        'message(STATUS "planted:' + spec["package"] + '=${'
        + spec["package"] + '_DIR}")\n'
        "add_executable(probe main.cpp)\n"
        "target_link_libraries(probe PRIVATE " + spec["target"] + ")\n",
        encoding="utf-8")
    (source / "main.cpp").write_text("int main() { return 0; }\n", encoding="utf-8")
    proc = run(["cmake", "-S", str(source), "-B", str(root / "probe-build"),
                "-DCMAKE_PREFIX_PATH=" + str(sysroot)])
    log = proc.stdout + proc.stderr
    return (proc.returncode == 0
            and "planted:" + spec["package"] + "=" in log
            and str(sysroot) in log)


def consumer(component: str | None = None):
    def build():
        install = install_tree()
        if not install["ok"]:
            return {"ok": False, "log": "install failed"}
        root = BUILD / "rdct-scratch" / (
            "consumer-base"
            if component is None
            else "consumer-" + hashlib.sha256(component.encode()).hexdigest()[:8])
        shutil.rmtree(root, ignore_errors=True)
        root.mkdir(parents=True, exist_ok=True)
        prefixes = [str(install["prefix"])]
        sysroot = None
        if component is not None:
            sysroot = planted_system_package(root, component)
            if not planted_package_probe(root, component, sysroot):
                return {"ok": False,
                        "log": "the planted system package is not discoverable"}
            prefixes.append(str(sysroot))
        flags = consumer_flags()
        instrument = (["-DCMAKE_CXX_FLAGS=" + flags,
                       "-DCMAKE_EXE_LINKER_FLAGS=" + flags] if flags else [])
        configure = run(["cmake", "-S", str(ROOT / "test" / "consumer"),
                         "-B", str(root / "build"),
                         "-DCMAKE_PREFIX_PATH=" + ";".join(prefixes),
                         "-DCMAKE_BUILD_TYPE=Release", *instrument,
                         *_ccache_options()])
        compiled = run(["cmake", "--build", str(root / "build"), "-j", "4",
                        "--verbose"])
        log = (configure.stdout + configure.stderr + compiled.stdout
               + compiled.stderr)
        binary = root / "build" / "consumer"
        if (configure.returncode != 0 or compiled.returncode != 0
                or not binary.is_file()):
            return {"ok": False, "log": log}
        ran = run([str(binary)], timeout=120)
        log += ran.stdout + ran.stderr
        ok = ran.returncode == 0 and "consumer:" in ran.stdout
        if component is not None:
            spec = SYSTEM_PACKAGES[component]
            ok = (ok
                  and str(install["prefix"]) in log
                  and str(sysroot) not in log
                  and spec["token"] not in log.lower())
        return {"ok": ok, "log": log}
    return cached(("consumer", component), build)


def consumer_ok(component: str | None = None) -> bool:
    return consumer(component)["ok"]



def consumer_no_resolution_ok() -> bool:
    result = consumer()
    if not result["ok"]:
        return False
    text = result["log"].lower()
    return not any(token in text for token in
                   ("hwloc", "simdjson", "hdr", "yaml", "quill", "zlib"))


def quill_runtime_ok() -> bool:
    binary = BUILD / "test" / "quill_dependency_check"
    if not binary.is_file():
        return False
    proc = run([str(binary)], timeout=120)
    return proc.returncode == 0 and "reached the log" in (proc.stdout + proc.stderr)


def resolved_tree(name: str) -> Path | None:
    """The build tree for a sibling configuration, or None when it is absent."""
    tree = (ROOT / "build" / name).resolve()
    if tree == BUILD:
        return BUILD
    return tree if tree.is_dir() else None


def instrumented(tree: Path, flag: str) -> bool:
    flags = tree / "CMakeFiles" / "speedgun-ng_speedgun-ng.dir" / "flags.make"
    if flags.is_file():
        return flag in flags.read_text(encoding="utf-8", errors="ignore")
    lines = _ninja_block_lines(tree, "CMakeFiles/speedgun-ng_speedgun-ng.dir/")
    return any(flag in line for line in lines)


def main_flags() -> str:
    text = "".join(path.read_text(encoding="utf-8", errors="ignore")
                   for path in (BUILD / "CMakeFiles").glob("speedgun-ng_speedgun-ng.dir/flags.make"))
    if text:
        return text
    return "\n".join(_ninja_block_lines(BUILD, "CMakeFiles/speedgun-ng_speedgun-ng.dir/"))


def quill_gate_compile() -> tuple[bool, str, str]:
    """Compile the quill gate unit into a scratch directory using the lane flags.

    Reading the real compiler and flag definitions from flags.make avoids
    deleting or rewriting objects in the main build tree while keeping every
    lane flag, including -isystem and sanitizer or coverage instrumentation.
    """
    def build():
        flags_path = (BUILD / "CMakeFiles" / "speedgun-ng_speedgun-ng.dir"
                      / "flags.make")
        compiler = os.environ.get("CXX", "c++")
        defines: list[str] = []
        includes: list[str] = []
        cxx_flags: list[str] = []
        if flags_path.is_file():
            for raw in flags_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw.strip()
                if line.startswith("# compile CXX with "):
                    compiler = line.split("# compile CXX with ", 1)[1].strip()
                elif line.startswith("CXX_DEFINES ="):
                    defines = shlex.split(line.split("=", 1)[1])
                elif line.startswith("CXX_INCLUDES ="):
                    includes = shlex.split(line.split("=", 1)[1])
                elif line.startswith("CXX_FLAGS ="):
                    cxx_flags = shlex.split(line.split("=", 1)[1])
        else:
            ninja_lines = _ninja_block_lines(
                BUILD, "CMakeFiles/speedgun-ng_speedgun-ng.dir/source/quill/quill_gate.cpp.o")
            if not ninja_lines:
                ninja_lines = _ninja_block_lines(
                    BUILD, "CMakeFiles/speedgun-ng_speedgun-ng.dir/")
            if not ninja_lines:
                return False, "", f"missing {flags_path} and build.ninja"
            cache_path = BUILD / "CMakeCache.txt"
            if cache_path.is_file():
                for raw in cache_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if raw.startswith("CMAKE_CXX_COMPILER:FILEPATH="):
                        compiler = raw.split("=", 1)[1].strip()
                        break
            for line in ninja_lines:
                if line.startswith("DEFINES =") and not defines:
                    defines = shlex.split(line.split("=", 1)[1])
                elif line.startswith("INCLUDES =") and not includes:
                    includes = shlex.split(line.split("=", 1)[1])
                elif line.startswith("FLAGS =") and not cxx_flags:
                    cxx_flags = shlex.split(line.split("=", 1)[1])
        source = str(ROOT / "source/quill/quill_gate.cpp")
        ccache = shutil.which("ccache")
        prefix = [ccache] if ccache else []
        with tempfile.TemporaryDirectory(prefix="rdct-quill-gate-") as tmp:
            out_obj = str(Path(tmp) / "quill_gate.cpp.o")
            cmd = [*prefix, compiler, *defines, *includes, *cxx_flags,
                   "-c", source, "-o", out_obj]
            proc = run(cmd, timeout=600)
            log = proc.stdout + proc.stderr
            rendered = " ".join(shlex.quote(part) for part in cmd)
            return proc.returncode == 0 and Path(out_obj).is_file(), rendered, log
    return cached("quill-gate-compile", build)


def quill_gate_flags(command: str) -> list[str]:
    """The compiler and its flag words, without output or dependency words."""
    tokens = shlex.split(command)
    for index, token in enumerate(tokens):
        if token in ("-MD", "-MMD", "-fsyntax-only", "-c", "-o"):
            return tokens[:index]
    return tokens


QUILL_WARNING_HEADER = """#ifndef QUILL_WARNING_PROBE_H
#define QUILL_WARNING_PROBE_H
namespace quill_warning_probe
{
inline auto unused() -> int
{
  int unused_variable = 0;
  return 0;
}
}  // namespace quill_warning_probe
#endif
"""

QUILL_WARNING_PROBE = """#include <quill/WarningProbe.h>

int main()
{
  return quill_warning_probe::unused();
}
"""

QUILL_PROJECT_PROBE = """int main()
{
  int unused_variable = 0;
  return 0;
}
"""


def quill_diagnostic_control(command: str) -> tuple[bool, str]:
    """Compile planted diagnostics with the gate unit's observed flags.

    A warning in a planted quill header must stay silent through -isystem
    and fail through -I, and a warning in the probe's own lines must fail
    while -Werror is present and pass when it is planted out. The four
    results together decide both the suppression and the gating clauses.
    """
    quill_include = str(ROOT / "external/quill/include")
    flags = quill_gate_flags(command)
    clean = []
    index = 0
    while index < len(flags):
        if (flags[index] == "-isystem" and index + 1 < len(flags)
                and flags[index + 1] == quill_include):
            index += 2
            continue
        clean.append(flags[index])
        index += 1
    with tempfile.TemporaryDirectory(prefix="rdct-quill-diag-") as tmp:
        scratch = Path(tmp)
        (scratch / "quill").mkdir()
        (scratch / "quill" / "WarningProbe.h").write_text(
            QUILL_WARNING_HEADER, encoding="utf-8")
        (scratch / "probe.cpp").write_text(QUILL_WARNING_PROBE, encoding="utf-8")
        (scratch / "project.cpp").write_text(QUILL_PROJECT_PROBE, encoding="utf-8")
        system = run(clean + ["-isystem", str(scratch), "-fsyntax-only",
                              str(scratch / "probe.cpp")])
        plain = run(clean + ["-I", str(scratch), "-fsyntax-only",
                             str(scratch / "probe.cpp")])
        project = run(clean + ["-fsyntax-only", str(scratch / "project.cpp")])
        loose = run([token for token in clean if token != "-Werror"]
                    + ["-fsyntax-only", str(scratch / "project.cpp")])
        plain_text = plain.stdout + plain.stderr
        project_text = project.stdout + project.stderr
        ok = (system.returncode == 0
              and plain.returncode != 0 and "unused variable" in plain_text
              and "WarningProbe.h" in plain_text
              and project.returncode != 0 and "unused variable" in project_text
              and loose.returncode == 0)
        return ok, plain_text + project_text


QUILL_LINK_PROBE_SOURCE = """#include <quill/Backend.h>
#include <speedgun-ng/simulation.hpp>
#include <cstdio>

int main()
{
  sg::simulationStart();
  std::printf("quill link probe: %d.%d.%d\\n", quill::VersionMajor,
              quill::VersionMinor, quill::VersionPatch);
  return quill::Version == 130000 ? 0 : 1;
}
"""


def quill_link_probe() -> bool:
    """Compile, link, and run a tiny consumer of the header-only quill.

    quill publishes no archive, so the load-bearing library is the project
    archive the consumer also calls. The full command must build and run;
    the relink without the archive must report an undefined reference.
    """
    archive = BUILD / "libspeedgun-ng.a"
    if not archive.is_file():
        return False
    with tempfile.TemporaryDirectory(prefix="rdct-quill-link-") as tmp:
        scratch = Path(tmp)
        source = scratch / "probe.cpp"
        source.write_text(QUILL_LINK_PROBE_SOURCE, encoding="utf-8")
        binary = scratch / "probe"
        command = [os.environ.get("CXX", "c++"), "-std=c++23",
                   "-DSG_CONTRACTS_SEMANTIC=2", "-DSPEEDGUN_NG_STATIC_DEFINE",
                   "-I", str(ROOT / "include"), "-isystem", str(BUILD / "export"),
                   "-isystem", str(ROOT / "external/quill/include"),
                   *link_probe_flags(), str(source), str(archive), "-o", str(binary)]
        built = run(command)
        if built.returncode != 0 or not binary.is_file():
            return False
        ran = run([str(binary)])
        if ran.returncode != 0 or "quill link probe: 13.0.0" not in ran.stdout:
            return False
        dropped = run([item for item in command if item != str(archive)])
        text = dropped.stdout + dropped.stderr
        return (dropped.returncode != 0 and "undefined reference" in text
                and "simulationStart" in text)


YAML_LINK_PROBE_SOURCE = """#include <yaml-cpp/yaml.h>

#include <cstdio>

int main()
{
  YAML::Node node = YAML::Load("key: 41");
  std::printf("yaml link probe: %d\\n", node["key"].as<int>() + 1);
  return node["key"].as<int>() == 41 ? 0 : 1;
}
"""


def yaml_cpp_link_probe() -> bool:
    """Compile and run a consumer of the built library's yaml-cpp members.

    libspeedgun-ng.a carries the merged yaml-cpp members, so the consumer
    links the archive alone and calls YAML::Load. The negative relink uses
    a copy with the yaml-cpp members removed: the same link must fail with
    an undefined YAML reference, which shows the members are load-bearing.
    """
    archive = BUILD / "libspeedgun-ng.a"
    yaml_archive = BUILD / COMPONENTS["yaml_cpp"]["build_dir"] / "libyaml-cpp.a"
    if not archive.is_file() or not yaml_archive.is_file():
        return False
    with tempfile.TemporaryDirectory(prefix="rdct-yaml-link-") as tmp:
        scratch = Path(tmp)
        source = scratch / "probe.cpp"
        source.write_text(YAML_LINK_PROBE_SOURCE, encoding="utf-8")
        binary = scratch / "probe"
        command = [os.environ.get("CXX", "c++"), "-std=c++23",
                   "-DYAML_CPP_STATIC_DEFINE",
                   "-isystem", str(ROOT / "external/yaml-cpp/include"),
                   *link_probe_flags(), str(source), str(archive), "-o", str(binary)]
        built = run(command)
        if built.returncode != 0 or not binary.is_file():
            return False
        ran = run([str(binary)])
        if ran.returncode != 0 or "yaml link probe: 42" not in ran.stdout:
            return False
        stripped = scratch / "libspeedgun-ng-no-yaml.a"
        shutil.copyfile(archive, stripped)
        members = run(["ar", "t", str(yaml_archive)]).stdout.split()
        if not members or run(["ar", "d", str(stripped), *members]).returncode != 0:
            return False
        dropped = [os.environ.get("CXX", "c++"), "-std=c++23",
                   "-DYAML_CPP_STATIC_DEFINE",
                   "-isystem", str(ROOT / "external/yaml-cpp/include"),
                   *link_probe_flags(), str(source), str(stripped),
                   "-o", str(scratch / "probe-dropped")]
        relinked = run(dropped)
        text = relinked.stdout + relinked.stderr
        return (relinked.returncode != 0 and "undefined reference" in text
                and "YAML::" in text)


def quill_no_clear_control() -> bool:
    """Configure the real import_quill function in a scratch project.

    The probe subtree stands in for a dependency that compiles targets, so
    a clear inside the bracket is visible in its generated flags. The good
    bracket keeps both sanitizer flags in the subtree; the planted bracket
    that clears the C++ variable loses it there while the target defined
    after the bracket keeps it.
    """
    text = read("CMakeLists.txt")
    start = text.find("function(import_quill)")
    if start < 0:
        return False
    end = text.find("endfunction()", start)
    if end < 0:
        return False
    bracket = text[start:end + len("endfunction()")]
    anchor = bracket.rfind("add_subdirectory(")
    if anchor < 0:
        return False

    def configure(clear: bool):
        with tempfile.TemporaryDirectory(prefix="rdct-quill-noclear-") as tmp:
            scratch = Path(tmp)
            (scratch / "external").mkdir()
            os.symlink(ROOT / "external/quill", scratch / "external" / "quill",
                       target_is_directory=True)
            inject = ('set(CMAKE_CXX_FLAGS_SANITIZE "")\n  ' if clear else "")
            inject += "add_subdirectory(probe_scope)\n  "
            function = bracket[:anchor] + inject + bracket[anchor:]
            (scratch / "CMakeLists.txt").write_text(
                "cmake_minimum_required(VERSION 3.25)\n"
                "project(quill_no_clear_probe C CXX)\n" + function
                + "\nimport_quill()\nadd_library(after_bracket after.cpp)\n",
                encoding="utf-8")
            (scratch / "after.cpp").write_text("int after(){return 0;}\n",
                                               encoding="utf-8")
            (scratch / "probe_scope").mkdir()
            (scratch / "probe_scope" / "CMakeLists.txt").write_text(
                "add_library(bracket_c probe.c)\n"
                "add_library(bracket_cxx probe.cpp)\n", encoding="utf-8")
            (scratch / "probe_scope" / "probe.c").write_text(
                "int c_probe(void){return 0;}\n", encoding="utf-8")
            (scratch / "probe_scope" / "probe.cpp").write_text(
                "int cxx_probe(){return 0;}\n", encoding="utf-8")
            build = scratch / "b"
            proc = run(["cmake", "-S", str(scratch), "-B", str(build),
                        "-DCMAKE_BUILD_TYPE=Sanitize",
                        "-DCMAKE_C_FLAGS_SANITIZE=-DMARKER_C",
                        "-DCMAKE_CXX_FLAGS_SANITIZE=-DMARKER_CXX",
                        "-DCMAKE_CXX_STANDARD=23"])
            flags = {}
            for path in build.rglob("flags.make"):
                for line in path.read_text(encoding="utf-8",
                                           errors="ignore").splitlines():
                    if line.startswith(("C_FLAGS =", "CXX_FLAGS =")):
                        kind, value = line.split("=", 1)
                        flags[(path.parent.name, kind.strip())] = value
            return proc.returncode == 0, flags

    good_ok, good = configure(False)
    bad_ok, bad = configure(True)
    return (good_ok and bad_ok
            and "-DMARKER_C" in good.get(("bracket_c.dir", "C_FLAGS"), "")
            and "-DMARKER_CXX" in good.get(("bracket_cxx.dir", "CXX_FLAGS"), "")
            and "-DMARKER_CXX" in good.get(("after_bracket.dir", "CXX_FLAGS"), "")
            and "-DMARKER_CXX" not in bad.get(("bracket_cxx.dir", "CXX_FLAGS"), "")
            and "-DMARKER_CXX" in bad.get(("after_bracket.dir", "CXX_FLAGS"), ""))


# Upstream rejects a build that defines both function-name macros
# (include/quill/LogMacros.h) and requires QUILL_DEFINE_SEQUENTIAL_THREAD_ID
# in exactly one translation unit (external/quill/CMakeLists.txt). The
# bracket must keep the three switches OFF and define no macro at all.
QUILL_BRACKET_OFF = ("QUILL_DISABLE_FUNCTION_NAME", "QUILL_DETAILED_FUNCTION_NAME",
                     "QUILL_USE_SEQUENTIAL_THREAD_ID")


def quill_macros_ok() -> bool:
    flags = main_flags()
    bracket = native_bracket_text("quill")
    pinned = bool(bracket) and all(
        re.search(r"set\(\s*" + name + r"\s+OFF\s*\)", bracket)
        for name in QUILL_BRACKET_OFF)
    defines = re.search(
        r"(?:-D\s*QUILL_[A-Z0-9_]+|(?:add|target)_compile_definitions\s*\([^)]*"
        r"QUILL_[A-Z0-9_]+)", bracket, re.S)
    return (bool(flags) and not re.search(r"-DQUILL_[A-Z0-9_]+", flags)
            and pinned and "QUILL_DEFINE_SEQUENTIAL_THREAD_ID" not in bracket
            and defines is None)


def quill_forbidden_macros(root: Path = ROOT) -> tuple[set[str], set[str]]:
    exclusive = set()
    for line in (root / "external/quill/include/quill/LogMacros.h").read_text(
            encoding="utf-8").splitlines():
        if "mutually exclusive" in line:
            exclusive.update(re.findall(r"QUILL_[A-Z0-9_]+", line))
    options, one_tu = set(), set()
    for line in (root / "external/quill/CMakeLists.txt").read_text(
            encoding="utf-8").splitlines():
        if line.lstrip().startswith("option(QUILL_"):
            match = re.match(r"\s*option\((QUILL_[A-Z0-9_]+)", line)
            if match:
                options.add(match.group(1))
        if "exactly one translation unit" in line:
            one_tu.update(re.findall(r"QUILL_[A-Z0-9_]+", line))
    forbidden = exclusive | one_tu
    return forbidden, options & forbidden


QUILL_TRUTHY_VALUES = {"1", "ON", "TRUE", "YES"}


def quill_cmake_commands(text: str):
    pos = 0
    while True:
        match = re.search(r"(?im)^[ \t]*(set|option)[ \t]*\(", text[pos:])
        if not match:
            return
        start = pos + match.start()
        index = pos + match.end()
        depth = 1
        quoted = False
        while index < len(text) and depth:
            char = text[index]
            if char == '"' and (index == 0 or text[index - 1] != "\\"):
                quoted = not quoted
            elif not quoted:
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
            index += 1
        if depth:
            return
        yield (match.group(1).lower(), text[pos + match.end():index - 1],
               text.count("\n", 0, start) + 1)
        pos = index


def quill_cmake_option_findings(text: str, source: str) -> list[str]:
    findings: list[str] = []
    for command, arguments, line in quill_cmake_commands(text):
        args = re.findall(r'"(?:[^"\\]|\\.)*"|[^\s()]+', arguments)
        if not args:
            continue
        name = args[0]
        if not re.fullmatch(r"QUILL_[A-Z0-9_]+", name):
            continue
        if command == "set":
            if len(args) < 2:
                continue
            value = args[1].strip('"')
        else:
            value = args[2].strip('"') if len(args) >= 3 else "OFF"
        if value.upper() in QUILL_TRUTHY_VALUES:
            findings.append(f"{source}:{line}: {name}={value}")
    return findings


def quill_project_cmake_files(root: Path = ROOT) -> list[Path]:
    return [root / "CMakeLists.txt", *sorted((root / "cmake").rglob("*.cmake"))]


def quill_project_option_findings(root: Path = ROOT) -> list[str]:
    findings: list[str] = []
    for path in quill_project_cmake_files(root):
        if path.is_file():
            findings.extend(quill_cmake_option_findings(
                path.read_text(encoding="utf-8", errors="ignore"),
                path.relative_to(root).as_posix()))
    return findings


def quill_policy_configure(planted: str = "") -> tuple[int, str]:
    source = quill_bracket_source(planted)
    scratch = ROOT / "build/rdct-scratch/quill-policy-fixture"
    if scratch.exists():
        shutil.rmtree(scratch)
    try:
        (scratch / "external").mkdir(parents=True)
        os.symlink(ROOT / "external/quill", scratch / "external/quill",
                   target_is_directory=True)
        (scratch / "CMakeLists.txt").write_text(source, encoding="utf-8")
        command = [
            "cmake", "-S", str(scratch), "-B", str(scratch / "b"),
            "--trace-expand",
            "--trace-source=" + str(scratch / "CMakeLists.txt"),
            "-DCMAKE_BUILD_TYPE=Debug",
            "-DQUILL_BUILD_TESTS=ON", "-DQUILL_ENABLE_INSTALL=ON",
            "-DQUILL_BUILD_EXAMPLES=ON",
        ]
        command += ["-D" + key + "=" + value for key, value in GATE_SETTINGS.items()]
        proc = run(command, timeout=300)
        return proc.returncode, proc.stdout + proc.stderr
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def quill_policy_trace_ok(rc: int, output: str, bracket_off: set[str]) -> bool:
    if rc != 0:
        return False
    if re.search(r"set\(\s*QUILL_[A-Z0-9_]+\s+(?:ON|1|TRUE|YES)\b[^)]*\)",
                 output, re.I):
        return False
    if re.search(
        r"(?:-D\s*QUILL_|(?:add|target)_compile_definitions\s*\([^)]*QUILL_)",
            output, re.S):
        return False
    return all(re.search(r"set\(\s*" + re.escape(name) + r"\s+OFF\s*\)", output)
               for name in bracket_off)


def quill_include_sources() -> list[str]:
    """Every project source that includes a quill header."""
    sources = []
    for base in ("include", "source"):
        for path in (ROOT / base).rglob("*"):
            if path.is_file() and path.suffix in {".hpp", ".h", ".cpp"}:
                if "#include <quill/" in path.read_text(encoding="utf-8",
                                                      errors="ignore"):
                    sources.append(path.relative_to(ROOT).as_posix())
    return sources


def quill_instrumentation_flags_ok(flags: str, quill_sources: list[str],
                                    sanitize_ok: bool, coverage_ok: bool) -> bool:
    return (quill_sources == ["source/quill/quill_gate.cpp"]
            and "-isystem " + str(ROOT / "external/quill/include") in flags
            and "-Werror" in flags and sanitize_ok and coverage_ok)


def quill_instrumentation_ok() -> bool:
    flags = main_flags()
    quill_sources = quill_include_sources()
    sanitize = resolved_tree("sanitize")
    coverage = resolved_tree("coverage")
    sanitize_ok = sanitize is None or instrumented(sanitize, "-fsanitize")
    coverage_ok = coverage is None or instrumented(coverage, "--coverage")
    return quill_instrumentation_flags_ok(flags, quill_sources, sanitize_ok, coverage_ok)



def quill_no_clear_ok() -> bool:
    text = read("CMakeLists.txt")
    start = text.find("function(import_quill)")
    end = text.find("endfunction()", start)
    bracket = text[start:end] if start >= 0 and end > start else ""
    return (bool(bracket) and "CMAKE_C_FLAGS_SANITIZE" not in bracket
            and "CMAKE_CXX_FLAGS_SANITIZE" not in bracket)


def quill_install_switches_ok() -> bool:
    if not install_clean("quill"):
        return False
    build_dir = BUILD / "_quill"
    artifacts = [path.name for path in build_dir.rglob("*")
                 if path.is_file() and re.search(r"quill.*(config|\.pc)|quill_tests|quill_example",
                                                 path.name)]
    return not artifacts


def quill_scratch_status() -> tuple[bool, str, str]:
    tmp, proc = quill_scratch()
    cache = (tmp / "CMakeCache.txt").read_text(encoding="utf-8", errors="ignore") \
        if (tmp / "CMakeCache.txt").is_file() else ""
    return proc.returncode == 0, cache, proc.stdout + proc.stderr


GATE_SETTINGS = {
    "CMAKE_CXX_FLAGS": "-Werror",
    "CMAKE_CXX_FLAGS_SANITIZE": "-fsanitize=address",
    "CMAKE_CXX_FLAGS_COVERAGE": "--coverage",
    "CMAKE_CXX_CLANG_TIDY": "clang-tidy",
    "CMAKE_CXX_CPPCHECK": "cppcheck",
}


def cache_value(text: str, key: str) -> str:
    match = re.search(r"^" + re.escape(key) + r":[^=]*=(.*)$", text, re.M)
    return match.group(1).strip() if match else ""


def preset_build_types(binary_dir: Path) -> set[str]:
    """The build types of every configure preset that names this tree."""
    data = json.loads(read("CMakePresets.json") or "{}")
    presets = {preset["name"]: preset
               for preset in data.get("configurePresets") or []
               if preset.get("name")}

    def resolve(name: str, field: str, seen: tuple[str, ...] = ()):
        if name in seen:
            return None
        preset = presets.get(name) or {}
        if field == "binaryDir":
            value = preset.get("binaryDir")
        else:
            value = (preset.get("cacheVariables") or {}).get(field)
        if value:
            return str(value)
        inherits = preset.get("inherits") or []
        if isinstance(inherits, str):
            inherits = [inherits]
        for parent in inherits:
            found = resolve(parent, field, seen + (name,))
            if found:
                return found
        return None

    found = set()
    for name in presets:
        directory = resolve(name, "binaryDir")
        if not directory:
            continue
        if Path(directory.replace("${sourceDir}", str(ROOT))).resolve() == binary_dir.resolve():
            value = resolve(name, "CMAKE_BUILD_TYPE")
            if value:
                found.add(value)
    return found


def quill_bracket_source(planted: str = "") -> str:
    text = read("CMakeLists.txt")
    start = text.find("function(import_quill)")
    end = text.find("endfunction()", start)
    if start < 0 or end <= start:
        return ""
    bracket = text[start:end + len("endfunction()")]
    if planted:
        bracket = bracket[:-len("endfunction()")] + planted + "\nendfunction()"
    return ("cmake_minimum_required(VERSION 3.25)\n"
            "project(rdct_quill_state CXX)\n" + bracket + "\nimport_quill()\n")


def quill_bracket_scratch(planted: str = ""):
    """Configure the real import_quill bracket with the gate settings set."""
    def build():
        source = quill_bracket_source(planted)
        if not source:
            return False, "", "the import_quill bracket is missing", ""
        scratch = Path(tempfile.mkdtemp(prefix="rdct-quill-state-"))
        (scratch / "external").mkdir()
        os.symlink(ROOT / "external/quill", scratch / "external" / "quill",
                   target_is_directory=True)
        (scratch / "CMakeLists.txt").write_text(source, encoding="utf-8")
        build_dir = scratch / "b"
        command = ["cmake", "-S", str(scratch), "-B", str(build_dir),
                   "-DCMAKE_BUILD_TYPE=Debug",
                   "-DQUILL_BUILD_TESTS=ON", "-DQUILL_ENABLE_INSTALL=ON",
                   "-DQUILL_BUILD_EXAMPLES=ON"]
        command += ["-D" + key + "=" + value for key, value in GATE_SETTINGS.items()]
        proc = run(command, timeout=300)
        cache_path = build_dir / "CMakeCache.txt"
        cache = (cache_path.read_text(encoding="utf-8", errors="ignore")
                 if cache_path.is_file() else "")
        return (proc.returncode == 0, cache, proc.stdout + proc.stderr,
                str(build_dir))
    return cached(("quill-state", planted), build)


def quill_state_cache_ok(cache: str) -> bool:
    options = re.findall(r"^(QUILL_[A-Z0-9_]+):BOOL=", cache, re.M)
    return (cache_value(cache, "CMAKE_BUILD_TYPE") == "Debug"
            and not [name for name in options if name != "QUILL_MASTER_PROJECT"]
            and all(cache_value(cache, key) == value
                    for key, value in GATE_SETTINGS.items()))


def build_type_matches_preset(text: str, binary_dir: Path) -> bool:
    value = cache_value(text, "CMAKE_BUILD_TYPE")
    return bool(value) and value in preset_build_types(binary_dir)


def main_build_type_ok() -> bool:
    cache = BUILD / "CMakeCache.txt"
    if not cache.is_file():
        return False
    return build_type_matches_preset(
        cache.read_text(encoding="utf-8", errors="ignore"), BUILD)


def quill_build_state_ok() -> bool:
    ok, cache, log, _ = quill_bracket_scratch()
    if not ok:
        return False
    good = main_build_type_ok() and quill_state_cache_ok(cache)
    late_type = quill_bracket_scratch(
        'set(CMAKE_BUILD_TYPE "Release" CACHE STRING "" FORCE)')
    late_gate = quill_bracket_scratch(
        'set(CMAKE_CXX_CPPCHECK "" CACHE STRING "" FORCE)')
    main_cache = BUILD / "CMakeCache.txt"
    main_text = (main_cache.read_text(encoding="utf-8", errors="ignore")
                 if main_cache.is_file() else "")
    main_fixture = not build_type_matches_preset(
        "CMAKE_BUILD_TYPE:STRING=Nonesuch\n", BUILD)
    option_fixture = not quill_state_cache_ok(
        cache + "\nQUILL_BUILD_TESTS:BOOL=ON\n")
    fixtures = (main_fixture and option_fixture
                and late_type[0] and not quill_state_cache_ok(late_type[1])
                and late_gate[0] and not quill_state_cache_ok(late_gate[1]))
    print("main cache build type: "
          + (cache_value(main_text, "CMAKE_BUILD_TYPE") or "<missing>")
          + "; preset types: " + ", ".join(sorted(preset_build_types(BUILD))))
    print("quill cache build type: " + cache_value(cache, "CMAKE_BUILD_TYPE")
          + "; boolean option entries: " + ", ".join(
              re.findall(r"^(QUILL_[A-Z0-9_]+):BOOL=", cache, re.M)))
    for key, value in GATE_SETTINGS.items():
        print(f"quill cache {key}: {cache_value(cache, key)!r}"
              f" (expected {value!r})")
    for line in log.splitlines():
        if line.startswith("QUILL_BUILD_MODULE:"):
            print("configure output: " + line)
            break
    return good and fixtures


def quill_policy_ok() -> bool:
    text = read("CMakeLists.txt")
    start = text.find("function(import_quill)")
    end = text.find("endfunction()", start)
    bracket = text[start:end] if start >= 0 and end > start else ""
    policy = bracket.find("set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)")
    consume = bracket.find("add_subdirectory(")
    ok, cache, log = quill_scratch_status()
    return (0 <= policy < consume and ok
            and not [name for name in re.findall(r"^(QUILL_[A-Z0-9_]+):BOOL=", cache, re.M) if name != "QUILL_MASTER_PROJECT"]
            and "QUILL_ENABLE_INSTALL: OFF" in log)


def quill_option_defaults_ok() -> bool:
    upstream = read("external/quill/CMakeLists.txt")
    options = set(re.findall(r"option\(\s*(QUILL_[A-Z0-9_]+)", upstream))
    options.discard("QUILL_VERBOSE_MAKEFILE")
    bracket = native_bracket_text("quill")
    pins = set(re.findall(r"set\((QUILL_[A-Z0-9_]+)\s+[^)]+\)", bracket))
    ok, cache, _ = quill_scratch_status()
    return ok and options <= pins and not [name for name in re.findall(r"^(QUILL_[A-Z0-9_]+):BOOL=", cache, re.M) if name != "QUILL_MASTER_PROJECT"]


def quill_interface_options_ok() -> bool:
    return quill_macros_ok() and "quill" not in (export_text() + install_tree()["text"]).lower()


def quill_bracket_ok() -> bool:
    bracket = native_bracket_text("quill")
    return ("add_subdirectory(" in bracket and "EXCLUDE_FROM_ALL" in bracket
            and "_quill" in bracket and (BUILD / "_quill").is_dir() and link_ok("quill"))


QUILL_BRACKET_CMAKE = """cmake_minimum_required(VERSION 3.25)
project(quill_bracket_probe CXX)
add_subdirectory("${QUILL_ROOT}" "${CMAKE_BINARY_DIR}/_quill" EXCLUDE_FROM_ALL)
add_executable(bracket_probe main.cpp)
target_link_libraries(bracket_probe PRIVATE quill::quill)
"""

QUILL_BRACKET_MAIN = """#include <quill/Backend.h>

#include <cstdio>

int main()
{
    std::printf("quill bracket: %d.%d.%d\\n", quill::VersionMajor,
                quill::VersionMinor, quill::VersionPatch);
    return quill::Version == 130000 ? 0 : 1;
}
"""


def quill_bracket_probe() -> bool:
    """Configure the bracket tree and consume its header from a scratch project.

    The repository configure executes import_quill itself. The scratch
    project then adds the vendored tree under EXCLUDE_FROM_ALL into a
    private binary directory, links quill::quill privately, and runs a
    program that includes <quill/Backend.h>.
    """
    configured, _cache, _log = quill_scratch_status()
    if not configured:
        return False
    with tempfile.TemporaryDirectory(prefix="rdct-quill-bracket-") as tmp:
        scratch = Path(tmp)
        (scratch / "CMakeLists.txt").write_text(QUILL_BRACKET_CMAKE, encoding="utf-8")
        (scratch / "main.cpp").write_text(QUILL_BRACKET_MAIN, encoding="utf-8")
        build = scratch / "build"
        configure = run(["cmake", "-S", str(scratch), "-B", str(build),
                         "-DQUILL_ROOT=" + str(ROOT / "external/quill"),
                         "-DCMAKE_BUILD_TYPE=Debug"])
        compiled = run(["cmake", "--build", str(build), "-j", "2"])
        binary = build / "bracket_probe"
        if configure.returncode != 0 or compiled.returncode != 0 or not binary.is_file():
            return False
        ran = run([str(binary)])
        return (ran.returncode == 0 and "quill bracket: 13.0.0" in ran.stdout
                and (build / "_quill").is_dir())


def quill_install_zero_ok() -> bool:
    if not install_clean("quill"):
        return False
    library = shared_build()
    if library is None:
        return False
    deps = run(["ldd", str(library)])
    return "quill" not in (deps.stdout + deps.stderr).lower()


def quill_export_clean_ok() -> bool:
    if not export_clean("quill"):
        return False
    library = shared_build()
    if library is None:
        return False
    deps = run(["ldd", str(library)])
    return "quill" not in (deps.stdout + deps.stderr).lower()


NATIVE_FUNCTIONS = {"simdjson": "import_simdjson", "hdrhistogram": "import_hdrhistogram",
                    "yaml_cpp": "import_yaml_cpp", "quill": "import_quill"}


def native_bracket_text(component: str) -> str:
    function = NATIVE_FUNCTIONS[component]
    text = read("CMakeLists.txt")
    start = text.find("function(" + function + ")")
    end = text.find("endfunction()", start)
    return text[start:end] if start >= 0 and end > start else ""


def native_bracket_options_ok(component: str) -> bool:
    cfg = COMPONENTS[component]
    bracket = native_bracket_text(component)
    build_dir = BUILD / cfg["build_dir"]
    if (not bracket or not build_dir.is_dir()
            or "add_subdirectory(" not in bracket or "EXCLUDE_FROM_ALL" not in bracket):
        return False
    shared = list(build_dir.rglob("*.so")) + list(build_dir.rglob("*.dylib"))
    if shared:
        return False
    if cfg["archive"]:
        return bool(list(build_dir.rglob("*" + cfg["archive"].removeprefix("lib") + "*.a")))
    return True


def bracket_probe_configure(component: str, defines: dict[str, str],
                            planted: tuple[str, ...] = (),
                            cache: tuple[str, ...] = ()):
    """Configure the real import bracket with a probe subtree inside it.

    The probe stands immediately before the bracket's add_subdirectory, so
    its compile definitions record the option values the vendored subtree
    inherits. `planted` removes bracket lines to simulate a defect, and
    `cache` sets the outer values the bracket must switch off.
    """
    bracket = native_bracket_text(component) + "\nendfunction()\n"
    for line in planted:
        if line not in bracket:
            return False, {}, None, f"planted line not found: {line!r}"
        bracket = bracket.replace(line, "")
    anchor = bracket.rfind("add_subdirectory(")
    if anchor < 0:
        return False, {}, None, "the bracket has no add_subdirectory"
    bracket = bracket[:anchor] + "add_subdirectory(probe_scope)\n  " + bracket[anchor:]
    scratch = Path(tempfile.mkdtemp(prefix="rdct-bracket-probe-"))
    submodule = Path(COMPONENTS[component]["path"]).name
    (scratch / "external").mkdir()
    os.symlink(ROOT / "external" / submodule, scratch / "external" / submodule,
               target_is_directory=True)
    (scratch / "CMakeLists.txt").write_text(
        "cmake_minimum_required(VERSION 3.25)\n"
        "project(rdct_bracket_probe C CXX)\n" + bracket + "\n"
        + NATIVE_FUNCTIONS[component] + "()\n", encoding="utf-8")
    scope = scratch / "probe_scope"
    scope.mkdir()
    definitions = "\n".join(f"  {name}=$<BOOL:${{{value}}}>"
                            for name, value in defines.items())
    (scope / "CMakeLists.txt").write_text(
        "add_library(probe_flags probe.cpp)\n"
        "target_compile_definitions(probe_flags PRIVATE\n"
        + definitions + "\n)\n", encoding="utf-8")
    (scope / "probe.cpp").write_text("int probe(){return 0;}\n", encoding="utf-8")
    build = scratch / "b"
    proc = run(["cmake", "-S", str(scratch), "-B", str(build),
                "-DCMAKE_BUILD_TYPE=Release", *cache], timeout=300)
    flags = {}
    flags_make = build / "probe_scope" / "CMakeFiles" / "probe_flags.dir" / "flags.make"
    if flags_make.is_file():
        for line in flags_make.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("CXX_DEFINES ="):
                for token in line.split("=", 1)[1].split():
                    if token.startswith("-D"):
                        name, _, value = token[2:].partition("=")
                        flags[name] = value
    return proc.returncode == 0, flags, build, proc.stdout + proc.stderr


def simdjson_bracket_control() -> bool:
    """The simdjson bracket switches off install and the shared build.

    The outer cache asks for both, so the good bracket's values must reach
    the probe flags and the generated subtree: no install script entries
    and an ar line for libsimdjson.a. The planted bracket drops the two
    set() lines, and both values and the generated files flip.
    """
    defines = {"PROBE_INSTALL": "SIMDJSON_INSTALL",
               "PROBE_SHARED": "BUILD_SHARED_LIBS",
               "PROBE_DEVELOPER": "SIMDJSON_DEVELOPER_MODE"}
    cache = ("-DSIMDJSON_INSTALL=ON", "-DBUILD_SHARED_LIBS=ON")
    good_ok, good, good_build, good_log = bracket_probe_configure(
        "simdjson", defines, (), cache)
    bad_ok, bad, bad_build, bad_log = bracket_probe_configure(
        "simdjson", defines,
        ("set(BUILD_SHARED_LIBS OFF)\n", "set(SIMDJSON_INSTALL OFF)\n"), cache)
    if not (good_ok and bad_ok and good_build and bad_build):
        print((good_log + bad_log).strip())
        return False
    good_install = (good_build / "_simdjson" / "cmake_install.cmake").read_text(
        encoding="utf-8", errors="ignore")
    bad_install = (bad_build / "_simdjson" / "cmake_install.cmake").read_text(
        encoding="utf-8", errors="ignore")
    good_link = (good_build / "_simdjson" / "CMakeFiles" / "simdjson.dir"
                 / "link.txt").read_text(encoding="utf-8", errors="ignore")
    bad_link = (bad_build / "_simdjson" / "CMakeFiles" / "simdjson.dir"
                / "link.txt").read_text(encoding="utf-8", errors="ignore")
    return (good.get("PROBE_INSTALL") == "0"
            and good.get("PROBE_SHARED") == "0"
            and good.get("PROBE_DEVELOPER") == "0"
            and "file(INSTALL" not in good_install
            and not (good_build / "_simdjson" / "simdjson-config.cmake").exists()
            and "qc libsimdjson.a" in good_link
            and bad.get("PROBE_INSTALL") == "1"
            and bad.get("PROBE_SHARED") == "1"
            and "file(INSTALL" in bad_install
            and (bad_build / "_simdjson" / "simdjson-config.cmake").is_file()
            and " -shared " in bad_link)


def yaml_cpp_bracket_control() -> bool:
    """The yaml-cpp bracket switches off shared, tests, contrib, and install.

    The outer cache asks for shared, contrib, tools, and install, so the
    good bracket's values must reach the probe flags, the yaml-cpp target
    flags (static define, no contrib), and the generated install script.
    The planted bracket drops the set() lines, and every reading flips.
    """
    defines = {"PROBE_BUILD_SHARED": "BUILD_SHARED_LIBS",
               "PROBE_YAML_SHARED": "YAML_BUILD_SHARED_LIBS",
               "PROBE_CONTRIB": "YAML_CPP_BUILD_CONTRIB",
               "PROBE_TOOLS": "YAML_CPP_BUILD_TOOLS",
               "PROBE_TESTS": "YAML_CPP_BUILD_TESTS",
               "PROBE_INSTALL": "YAML_CPP_INSTALL"}
    cache = ("-DBUILD_SHARED_LIBS=ON", "-DYAML_CPP_BUILD_CONTRIB=ON",
             "-DYAML_CPP_BUILD_TOOLS=ON", "-DYAML_CPP_INSTALL=ON")
    planted = ("set(BUILD_SHARED_LIBS OFF)\n", "set(YAML_BUILD_SHARED_LIBS OFF)\n",
               "set(YAML_CPP_BUILD_CONTRIB OFF)\n", "set(YAML_CPP_BUILD_TOOLS OFF)\n",
               "set(YAML_CPP_BUILD_TESTS OFF)\n", "set(YAML_CPP_INSTALL OFF)\n")
    good_ok, good, good_build, good_log = bracket_probe_configure(
        "yaml_cpp", defines, (), cache)
    bad_ok, bad, bad_build, bad_log = bracket_probe_configure(
        "yaml_cpp", defines, planted, cache)
    if not (good_ok and bad_ok and good_build and bad_build):
        print((good_log + bad_log).strip())
        return False
    good_defines = (good_build / "_yaml-cpp" / "CMakeFiles" / "yaml-cpp.dir"
                    / "flags.make").read_text(encoding="utf-8", errors="ignore")
    bad_defines = (bad_build / "_yaml-cpp" / "CMakeFiles" / "yaml-cpp.dir"
                   / "flags.make").read_text(encoding="utf-8", errors="ignore")
    good_install = (good_build / "_yaml-cpp" / "cmake_install.cmake").read_text(
        encoding="utf-8", errors="ignore")
    bad_install = (bad_build / "_yaml-cpp" / "cmake_install.cmake").read_text(
        encoding="utf-8", errors="ignore")
    good_link = (good_build / "_yaml-cpp" / "CMakeFiles" / "yaml-cpp.dir"
                 / "link.txt").read_text(encoding="utf-8", errors="ignore")
    bad_link = (bad_build / "_yaml-cpp" / "CMakeFiles" / "yaml-cpp.dir"
                / "link.txt").read_text(encoding="utf-8", errors="ignore")
    return (all(good.get(name) == "0" for name in ("PROBE_BUILD_SHARED",
                                                   "PROBE_CONTRIB", "PROBE_TOOLS",
                                                   "PROBE_TESTS", "PROBE_INSTALL"))
            and "YAML_CPP_NO_CONTRIB" in good_defines
            and "YAML_CPP_STATIC_DEFINE" in good_defines
            and "qc libyaml-cpp.a" in good_link
            and "file(INSTALL" not in good_install
            and not (good_build / "_yaml-cpp" / "util").exists()
            and bad.get("PROBE_BUILD_SHARED") == "1"
            and bad.get("PROBE_CONTRIB") == "1"
            and bad.get("PROBE_TOOLS") == "1"
            and bad.get("PROBE_INSTALL") == "1"
            and "YAML_CPP_NO_CONTRIB" not in bad_defines
            and "YAML_CPP_STATIC_DEFINE" not in bad_defines
            and " -shared " in bad_link
            and "file(INSTALL" in bad_install
            and (bad_build / "_yaml-cpp" / "util").is_dir())


def report_bracket(component: str, archive: str) -> None:
    """Print the build directory contents and the static archive path."""
    build_dir = BUILD / COMPONENTS[component]["build_dir"]
    contents = sorted(path.name for path in build_dir.iterdir()) if build_dir.is_dir() else []
    found = (next(iter(sorted(build_dir.rglob(archive))), None)
             if build_dir.is_dir() else None)
    print(f"{component} bracket build directory: {build_dir}")
    print(f"{component} bracket contents: {', '.join(contents)}")
    print(f"{component} bracket static archive: {found}")


def no_network_ok() -> bool:
    bracket = native_bracket_text("hdrhistogram")
    status = git("-C", COMPONENTS["hdrhistogram"]["path"], "status", "--porcelain")
    return (pin_ok("external/hdrhistogram_c") and status.returncode == 0
            and not status.stdout.strip() and "URL " not in bracket
            and "DOWNLOAD" not in bracket and "git clone" not in bracket
            and (BUILD / "_hdrhistogram").is_dir())


def ci_data():
    import yaml
    return yaml.safe_load(read(".github/workflows/ci.yml")) or {}


def checkout_steps():
    steps = []
    for name, job in (ci_data().get("jobs") or {}).items():
        if name == "docs":
            continue
        for step in job.get("steps") or []:
            if str(step.get("uses", "")).startswith("actions/checkout"):
                steps.append(step)
    return steps


def ci_submodules_ok() -> bool:
    steps = checkout_steps()
    jobs = ci_data().get("jobs") or {}
    return bool(steps) and bool(jobs) and all(
        (step.get("with") or {}).get("submodules") in (True, "true", "recursive")
        for step in steps)


HEADER_FILTER = "--exclude-header-filter=^${sourceDir}/external/"
COVERAGE_FLAG = "--no-external"
CI_COMPANIONS = ("CMakePresets.json", "cmake/coverage.cmake", "CMakeLists.txt",
                 ".codespellrc")


def ci_exclusions_ok() -> bool:
    return (ci_submodules_ok()
            and HEADER_FILTER in read("CMakePresets.json")
            and COVERAGE_FLAG in read("cmake/coverage.cmake"))


CI_GATE = ROOT / "tools" / "rdct" / "ci_gate.py"


def ci_gate(rule: str, root: Path = ROOT):
    """Run the CI gate on a tree and return its exit code and output."""
    proc = run([sys.executable, str(CI_GATE), rule, str(root)], cwd=root)
    return proc.returncode, proc.stdout + proc.stderr


EXCLUSION_DEFECTS = ("submodules", "presets", "coverage", "cppcheck",
                     "codespell")


def planted_ci(rule: str, defect: str = "submodules"):
    """Run the CI gate on a scratch tree carrying one planted defect.

    The submodules defect breaks every checkout step; each exclusion defect
    removes one marker the rule reads, so a passing run would show that
    marker's check is vacuous.
    """
    with tempfile.TemporaryDirectory(prefix="rdct-ci-") as tmp:
        root = Path(tmp)
        workflow = root / ".github" / "workflows" / "ci.yml"
        workflow.parent.mkdir(parents=True)
        text = read(".github/workflows/ci.yml")
        if defect == "submodules":
            text = re.sub(r"submodules:\s*(?:true|recursive)",
                          "submodules: false", text)
        workflow.write_text(text, encoding="utf-8")
        for rel in CI_COMPANIONS:
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(read(rel), encoding="utf-8")
        if defect == "presets":
            target = root / "CMakePresets.json"
            target.write_text(target.read_text(encoding="utf-8").replace(
                HEADER_FILTER, ""), encoding="utf-8")
        elif defect == "coverage":
            target = root / "cmake/coverage.cmake"
            target.write_text(target.read_text(encoding="utf-8").replace(
                COVERAGE_FLAG, ""), encoding="utf-8")
        elif defect == "cppcheck":
            target = root / "CMakeLists.txt"
            target.write_text(target.read_text(encoding="utf-8").replace(
                'set(CMAKE_CXX_CPPCHECK "")', "").replace(
                    'set(CMAKE_C_CPPCHECK "")', ""), encoding="utf-8")
        elif defect == "codespell":
            target = root / ".codespellrc"
            target.write_text(re.sub(r"\*/external,?", "",
                                     target.read_text(encoding="utf-8")),
                              encoding="utf-8")
        return ci_gate(rule, root)


def ci_rule_ok(rule: str) -> bool:
    """The rule passes here and fails on each scratch defect it reads."""
    good, log = ci_gate(rule)
    print(log.strip())
    defects = EXCLUSION_DEFECTS if rule == "ci-exclusions" else ("submodules",)
    return good == 0 and all(planted_ci(rule, defect)[0] == 1
                             for defect in defects)


def ci_rule_case(name: str, rule: str) -> bool:
    """The gate passes on the repository and fails on each broken fixture."""
    return emit(name, ci_rule_ok(rule))


def planted_symbol_ci(component: str):
    """Run ci-symbols on a workflow whose audit step for one component is gone."""
    with tempfile.TemporaryDirectory(prefix="rdct-ci-symbols-") as tmp:
        root = Path(tmp)
        import yaml
        data = ci_data()
        pattern = re.compile(SYMBOL_TOKENS[component], re.I)
        for job in (data.get("jobs") or {}).values():
            job["steps"] = [
                step for step in job.get("steps") or []
                if not ("nm -D --defined-only" in str(step.get("run", ""))
                        and pattern.search(str(step.get("run", ""))))]
        workflow = root / ".github" / "workflows" / "ci.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return ci_gate("ci-symbols", root)


def symbol_audit_ok(component: str) -> bool:
    """ci-symbols passes here and fails when that component's audit is gone."""
    good, log = ci_gate("ci-symbols")
    token = SYMBOL_TOKENS[component]
    print("\n".join(line for line in log.splitlines()
                    if token in line.lower() or "ci-symbols:" in line))
    if good != 0:
        return False
    bad, _ = planted_symbol_ci(component)
    return bad == 1


SANITIZER_PRESETS = {"sanitize": "ci-sanitize", "tsan": "ci-tsan",
                     "coverage": "ci-coverage"}
PRESET = re.compile(r"--preset(?:=|\s+)([A-Za-z0-9._-]+)")
LINUX_JOB = re.compile(r"ubuntu|linux|rocky", re.I)


def declared_presets() -> tuple[dict[str, dict], set[str]]:
    """The configure presets by name, and every declared preset name."""
    data = json.loads(read("CMakePresets.json") or "{}")
    configure = {preset["name"]: preset
                 for preset in data.get("configurePresets") or []
                 if preset.get("name")}
    names = set(configure)
    for section in ("buildPresets", "testPresets"):
        names.update(preset["name"] for preset in data.get(section) or []
                     if preset.get("name"))
    return configure, names


def job_presets(job: dict) -> list[str]:
    """Every preset a job names on a cmake command line."""
    return [match.group(1)
            for step in job.get("steps") or []
            for match in PRESET.finditer(str(step.get("run", "")))]


def linux_jobs() -> dict[str, dict]:
    jobs = ci_data().get("jobs") or {}
    return {name: job for name, job in jobs.items()
            if LINUX_JOB.search(str(job.get("runs-on", "")))
            or LINUX_JOB.search(str((job.get("container") or {}).get("image", "")))}


def sanitizer_jobs_ok() -> bool:
    """Each Linux job names declared presets and the sanitizer presets once."""
    jobs = linux_jobs()
    configure, declared = declared_presets()
    if not all(name in jobs for name in SANITIZER_PRESETS) or not configure:
        return False
    workflow = read(".github/workflows/ci.yml")
    if "submodules: true" not in workflow:
        return False
    for job in jobs.values():
        if any(name not in declared for name in job_presets(job)):
            return False
        if "-fsanitize" in " ".join(str(step.get("run", ""))
                                    for step in job.get("steps") or []):
            return False
    for job_name, preset in SANITIZER_PRESETS.items():
        if preset not in job_presets(jobs[job_name]):
            return False
    users = {name: set(job_presets(job)) for name, job in jobs.items()}
    for preset, owner in (("ci-sanitize", "sanitize"), ("ci-tsan", "tsan")):
        if any(preset in presets for name, presets in users.items()
               if name != owner):
            return False
    return ("-fsanitize=address" in json.dumps(configure["ci-sanitize"])
            and "-fsanitize=thread" in json.dumps(configure["ci-tsan"])
            and str(configure["ci-sanitize"].get("binaryDir", "")).endswith(
                "build/sanitize"))


INSTRUMENT_FLAGS = ("-fsanitize", "--coverage")


def flags_clean(tree: Path, component: str) -> bool:
    build_dir = tree / COMPONENTS[component]["build_dir"]
    if not build_dir.is_dir():
        return False
    flags = list(build_dir.rglob("flags.make"))
    if flags:
        return all(
            not any(token in path.read_text(encoding="utf-8", errors="ignore")
                    for token in INSTRUMENT_FLAGS)
            for path in flags)
    lines = [line for line in _ninja_block_lines(tree, f"build {COMPONENTS[component]['build_dir']}/")
             if line.startswith("FLAGS =")]
    return bool(lines) and all(
        not any(token in line for token in INSTRUMENT_FLAGS)
        for line in lines)


def sanitizer_flags_state(component: str) -> tuple[bool, bool]:
    """Whether the sanitize tree exists, and whether its vendored flags are clean."""
    tree = resolved_tree("sanitize")
    if tree is None:
        return False, True
    return True, flags_clean(tree, component)


def report_sanitize(component: str) -> None:
    tree = resolved_tree("sanitize")
    print(f"{component} sanitize tree: "
          + (str(tree) if tree is not None else "absent"))
    if tree is None:
        return
    build_dir = tree / COMPONENTS[component]["build_dir"]
    for path in sorted(build_dir.rglob("flags.make")):
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith(("C_FLAGS =", "CXX_FLAGS =")):
                print(f"{component} sanitize flags: {line}")


def sanitizer_flags_fixture(component: str, flags_text: str) -> bool:
    """flags_clean over a scratch tree holding one planted flags.make."""
    with tempfile.TemporaryDirectory(prefix="rdct-sanitize-flags-") as tmp:
        root = Path(tmp)
        target = root / COMPONENTS[component]["build_dir"] / "CMakeFiles" / (
            component + ".dir")
        target.mkdir(parents=True)
        (target / "flags.make").write_text("CXX_FLAGS = " + flags_text + "\n",
                                           encoding="utf-8")
        return flags_clean(root, component)


def recorded_configure_commands(root: Path) -> list[Path]:
    return sorted(root.glob("**/hwloc_vendor-prefix-*/tmp/*-cfgcmd.txt"))


def sanitizer_excluded(root: Path) -> bool:
    commands = recorded_configure_commands(root)
    return bool(commands) and not any(
        "-fsanitize" in path.read_text(encoding="utf-8", errors="ignore")
        for path in commands)


def sanitizer_fixture(root: Path, tag: str, flags: str) -> bool:
    directory = root / "sanitize" / ("hwloc_vendor-prefix-" + tag) / "tmp"
    directory.mkdir(parents=True)
    (directory / "hwloc_vendor-ep-cfgcmd.txt").write_text(
        "cmd='export CFLAGS=" + flags + "'\n", encoding="utf-8")
    return sanitizer_excluded(root)


def sanitizer_rationale_ok() -> bool:
    text = read("specs/004-vendor-simdjson/spec.md")
    return ("sanitizer" in text.lower() and "rationale" in text.lower()
            and "consistent" in text.lower() and sanitizer_jobs_ok())


CASES = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


RUNTIME_CASES = frozenset({"vendored.quill.interop"})


def _case_set() -> str:
    return os.environ.get("RDCT_CASE_SET", "full").strip().lower()


def _entry_name() -> str:
    return "vendored_cases_runtime" if _case_set() == "runtime" else "vendored_cases"


def _selected_indices() -> list[int]:
    mode = _case_set()
    if mode == "runtime":
        return [i for i, (name, _fn) in enumerate(CASES) if name in RUNTIME_CASES]
    if mode == "meta":
        return [i for i, (name, _fn) in enumerate(CASES) if name not in RUNTIME_CASES]
    return list(range(len(CASES)))


def emit(name: str, ok: bool) -> bool:
    print(f"RDCT-CASE {_entry_name()}::{name} {'PASS' if ok else 'FAIL'}")
    return ok


@case("vendored.hwloc.pin")
def vendored_hwloc_pin():
    return emit("vendored.hwloc.pin", pin_ok("external/hwloc"))


@case("vendored.hwloc.empty")
def vendored_hwloc_empty():
    return emit("vendored.hwloc.empty", empty_ok("hwloc"))


@case("vendored.hwloc.gate_version")
def vendored_hwloc_gate_version():
    failed, text = gate_diagnostic("hwloc")
    return emit("vendored.hwloc.gate_version",
                gate_ok("hwloc") and failed
                and "vendored hwloc is not the pinned hwloc" in text
                and "2.14.0" in text)


@case("vendored.hwloc.system")
def vendored_hwloc_system():
    text = script_text("tools/hwloc/hwloc_purity_scan.sh")
    return emit("vendored.hwloc.system", "Summary: 0 findings" in text)


@case("vendored.hwloc.license")
def vendored_hwloc_license():
    return emit("vendored.hwloc.license", license_ok("external/hwloc/COPYING"))


@case("vendored.hwloc.repin")
def vendored_hwloc_repin():
    return emit("vendored.hwloc.repin", repin_ok("hwloc", "external/hwloc", "bump"))


@case("vendored.hwloc.archive")
def vendored_hwloc_archive():
    return emit("vendored.hwloc.archive", script_ok("tools/hwloc/hwloc_nm_proof.sh", True))


@case("vendored.hwloc.ci_submodules")
def vendored_hwloc_ci_submodules():
    return emit("vendored.hwloc.ci_submodules",
                ci_submodules_ok() and ci_rule_ok("ci-exclusions"))


@case("vendored.hwloc.sanitizer")
def vendored_hwloc_sanitizer():
    script = "tools/rdct/hwloc_sanitizer_gate.py"
    base = ROOT / "tools/rdct/fixtures/hwloc_sanitizer"
    real = subprocess.run(
        [sys.executable, str(ROOT / script), str(ROOT)],
        cwd=ROOT, capture_output=True, text=True, check=False)
    good = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "good")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    bad = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "bad")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    ok = real.returncode == 0 and good.returncode == 0 and bad.returncode != 0
    return emit("vendored.hwloc.sanitizer", ok)


@case("vendored.hwloc.module_delivery")
def vendored_hwloc_module_delivery():
    text = script_text("tools/hwloc/hwloc_purity_scan.sh")
    planted = read("CMakeLists.txt") + "\nimport_autotools_submodule(NAME duplicate)\n"
    return emit("vendored.hwloc.module_delivery",
                module_reusable_ok() and not module_static_ok(planted)
                and "Summary: 0 findings" in text)


@case("vendored.hwloc.module_inputs_documented")
def vendored_hwloc_module_inputs_documented():
    return emit("vendored.hwloc.module_inputs_documented", module_inputs_documented_ok())


@case("vendored.hwloc.imported_target")
def vendored_hwloc_imported_target():
    return emit("vendored.hwloc.imported_target",
                script_ok("tools/hwloc/hwloc_nm_proof.sh", True)
                and bool(list(BUILD.glob("hwloc_vendor-prefix-*"))))


@case("vendored.hwloc.bootstrap")
def vendored_hwloc_bootstrap():
    return emit("vendored.hwloc.bootstrap", bootstrap_ok())


@case("vendored.hwloc.build_byproducts")
def vendored_hwloc_build_byproducts():
    return emit("vendored.hwloc.build_byproducts", module_build_invariants_ok())


@case("vendored.hwloc.stamp")
def vendored_hwloc_stamp():
    return emit("vendored.hwloc.stamp", stamp_ok())


@case("vendored.hwloc.private_prefix")
def vendored_hwloc_private_prefix():
    return emit("vendored.hwloc.private_prefix", private_prefix_ok())


@case("vendored.hwloc.host_tools")
def vendored_hwloc_host_tools():
    return emit("vendored.hwloc.host_tools", host_tool_ok())


@case("vendored.hwloc.platform_blocks")
def vendored_hwloc_platform_blocks():
    return emit("vendored.hwloc.platform_blocks", platform_blocks_ok())


@case("vendored.hwloc.optional_features")
def vendored_hwloc_optional_features():
    ok, detail = optional_features_detail()
    fixture = ROOT / "tools/rdct/fixtures/vendored/optional_features/artifact_only"
    bad_ok, bad_detail = optional_features_detail(fixture)
    print(f"optional features real stage: {detail}")
    print(f"optional features artifact-only fixture: {bad_detail}")
    return emit("vendored.hwloc.optional_features",
                ok and detail == "compile exit 0; probe exit 0"
                and not bad_ok
                and bad_detail == "missing generated hwloc stage headers or embedded archive")


@case("vendored.hwloc.public_headers")
def vendored_hwloc_public_headers():
    text = script_text("tools/hwloc/hwloc_purity_scan.sh")
    return emit("vendored.hwloc.public_headers", "Summary: 0 findings" in text)


@case("vendored.hwloc.install_clean")
def vendored_hwloc_install_clean():
    return emit("vendored.hwloc.install_clean", install_clean("hwloc"))


@case("vendored.hwloc.export_clean")
def vendored_hwloc_export_clean():
    return emit("vendored.hwloc.export_clean", export_clean("hwloc"))


@case("vendored.hwloc.shared_symbols")
def vendored_hwloc_shared_symbols():
    return emit("vendored.hwloc.shared_symbols",
                shared_absent(r"hwloc") and symbol_audit_ok("hwloc"))


@case("vendored.hwloc.symbol_prefix")
def vendored_hwloc_symbol_prefix():
    return emit("vendored.hwloc.symbol_prefix",
                script_ok("tools/hwloc/hwloc_nm_proof.sh", True))


@case("vendored.hwloc.consumer")
def vendored_hwloc_consumer():
    return emit("vendored.hwloc.consumer", consumer_ok("hwloc"))


@case("vendored.hdrhistogram.pin_hdr")
def vendored_hdrhistogram_pin_hdr():
    return emit("vendored.hdrhistogram.pin_hdr", pin_ok("external/hdrhistogram_c"))


@case("vendored.hdrhistogram.pin_zlib")
def vendored_hdrhistogram_pin_zlib():
    return emit("vendored.hdrhistogram.pin_zlib", pin_ok("external/zlib"))


@case("vendored.hdrhistogram.empty")
def vendored_hdrhistogram_empty():
    return emit("vendored.hdrhistogram.empty",
                empty_ok("hdrhistogram") and empty_ok("zlib"))


@case("vendored.hdrhistogram.gate_versions")
def vendored_hdrhistogram_gate_versions():
    return emit("vendored.hdrhistogram.gate_versions",
                gate_ok("hdrhistogram") and gate_ok("zlib"))


@case("vendored.hdrhistogram.system_hdr")
def vendored_hdrhistogram_system_hdr():
    text = script_text("tools/hdrhistogram/hdrhistogram_purity_scan.sh")
    return emit("vendored.hdrhistogram.system_hdr", "Summary: 0 findings" in text)


@case("vendored.hdrhistogram.license")
def vendored_hdrhistogram_license():
    return emit("vendored.hdrhistogram.license",
                license_ok("external/hdrhistogram_c/LICENSE.txt", "external/zlib/LICENSE"))


@case("vendored.hdrhistogram.repin_all")
def vendored_hdrhistogram_repin_all():
    return emit("vendored.hdrhistogram.repin_all", docs_all_ok())


@case("vendored.hdrhistogram.archive")
def vendored_hdrhistogram_archive():
    return emit("vendored.hdrhistogram.archive",
                script_ok("tools/hdrhistogram/hdrhistogram_nm_proof.sh", True))


@case("vendored.hdrhistogram.ci_jobs")
def vendored_hdrhistogram_ci_jobs():
    return ci_rule_case("vendored.hdrhistogram.ci_jobs", "ci-jobs")


@case("vendored.hdrhistogram.ci_exclusions")
def vendored_hdrhistogram_ci_exclusions():
    return ci_rule_case("vendored.hdrhistogram.ci_exclusions", "ci-exclusions")


@case("vendored.hdrhistogram.sanitizer")
def vendored_hdrhistogram_sanitizer():
    script = "tools/rdct/hdrhistogram_sanitizer_gate.py"
    base = ROOT / "tools/rdct/fixtures/hdrhistogram_sanitizer"
    real = subprocess.run(
        [sys.executable, str(ROOT / script), str(ROOT)],
        cwd=ROOT, capture_output=True, text=True, check=False)
    print(real.stdout, end="")
    good = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "good")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    bad = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "bad")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    ok = real.returncode == 0 and good.returncode == 0 and bad.returncode != 0
    return emit("vendored.hdrhistogram.sanitizer", ok)


@case("vendored.hdrhistogram.bracket_options")
def vendored_hdrhistogram_bracket_options():
    script = "tools/rdct/hdrhistogram_bracket_options_gate.py"
    base = ROOT / "tools/rdct/fixtures/hdrhistogram_bracket_options"
    real = subprocess.run(
        [sys.executable, str(ROOT / script), str(ROOT), str(BUILD)],
        cwd=ROOT, capture_output=True, text=True, check=False)
    print(real.stdout, end="")
    good = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "good")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    bad = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "bad")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    ok = real.returncode == 0 and good.returncode == 0 and bad.returncode != 0
    return emit("vendored.hdrhistogram.bracket_options", ok)


@case("vendored.hdrhistogram.install_rules")
def vendored_hdrhistogram_install_rules():
    return emit("vendored.hdrhistogram.install_rules",
                install_clean("hdr_histogram", "zlib")
                and export_clean("hdr_histogram", "zlib")
                and install_leak_probe("hdr_histogram")
                and install_leak_probe("zlib"))


@case("vendored.hdrhistogram.pristine")
def vendored_hdrhistogram_pristine():
    return emit("vendored.hdrhistogram.pristine",
                pristine_ok("hdrhistogram") and pristine_ok("zlib"))


@case("vendored.hdrhistogram.link")
def vendored_hdrhistogram_link():
    report_link("hdrhistogram", "libhdr_histogram")
    return emit("vendored.hdrhistogram.link",
                link_ok("hdrhistogram") and link_ok("zlib") and link_probe())


@case("vendored.hdrhistogram.public_headers")
def vendored_hdrhistogram_public_headers():
    text = (script_text("tools/hdrhistogram/hdrhistogram_purity_scan.sh")
            + script_text("tools/zlib/zlib_purity_scan.sh"))
    return emit("vendored.hdrhistogram.public_headers", text.count("Summary: 0 findings") == 2)


@case("vendored.hdrhistogram.install_zero")
def vendored_hdrhistogram_install_zero():
    return emit("vendored.hdrhistogram.install_zero", install_clean("hdr_histogram"))


@case("vendored.hdrhistogram.export_clean")
def vendored_hdrhistogram_export_clean():
    return emit("vendored.hdrhistogram.export_clean", export_clean("hdr_histogram"))


@case("vendored.hdrhistogram.shared_symbols")
def vendored_hdrhistogram_shared_symbols():
    return emit("vendored.hdrhistogram.shared_symbols",
                shared_absent(r"^hdr_") and symbol_audit_ok("hdrhistogram"))


@case("vendored.hdrhistogram.consumer")
def vendored_hdrhistogram_consumer():
    return emit("vendored.hdrhistogram.consumer", consumer_ok("hdrhistogram"))


@case("vendored.hdrhistogram.no_system_zlib")
def vendored_hdrhistogram_no_system_zlib():
    text = script_text("tools/zlib/zlib_purity_scan.sh")
    return emit("vendored.hdrhistogram.no_system_zlib",
                "Summary: 0 findings" in text and link_ok("zlib") and export_clean("zlib"))


@case("vendored.hdrhistogram.no_network")
def vendored_hdrhistogram_no_network():
    return emit("vendored.hdrhistogram.no_network", no_network_ok())


@case("vendored.hdrhistogram.zlib_symbols")
def vendored_hdrhistogram_zlib_symbols():
    return emit("vendored.hdrhistogram.zlib_symbols",
                shared_absent(r"zlib|libz|z_?(inflate|deflate|compress|uncompress|crc32)"))


@case("vendored.quill.pin")
def vendored_quill_pin():
    return emit("vendored.quill.pin", pin_ok("external/quill"))


@case("vendored.quill.version_diagnostic")
def vendored_quill_version_diagnostic():
    failed, text = gate_diagnostic("quill")
    return emit("vendored.quill.version_diagnostic",
                failed and "vendored quill major version changed" in text
                and "quill::VersionMajor == kExpectedMajor" in text
                and "12 == 13" in text)


@case("vendored.quill.gate_versions")
def vendored_quill_gate_versions():
    return emit("vendored.quill.gate_versions", quill_gate_versions_ok())


@case("vendored.quill.empty")
def vendored_quill_empty():
    return emit("vendored.quill.empty", empty_ok("quill"))


@case("vendored.quill.system")
def vendored_quill_system():
    text = script_text("tools/quill/quill_purity_scan.sh")
    return emit("vendored.quill.system", "Summary: 0 findings" in text)


@case("vendored.quill.license")
def vendored_quill_license():
    return emit("vendored.quill.license", license_ok("external/quill/LICENSE"))


@case("vendored.quill.repin")
def vendored_quill_repin():
    return emit("vendored.quill.repin", repin_ok("quill", "external/quill", "bump"))


@case("vendored.quill.bracket")
def vendored_quill_bracket():
    print(f"quill build directory: {BUILD / '_quill'}")
    report_link("quill", "quill_dependency_check")
    return emit("vendored.quill.bracket", quill_bracket_ok() and quill_bracket_probe())


@case("vendored.quill.interop")
def vendored_quill_interop():
    return emit("vendored.quill.interop", quill_runtime_ok())


@case("vendored.quill.interface_options")
def vendored_quill_interface_options():
    return emit("vendored.quill.interface_options", quill_interface_options_ok())


@case("vendored.quill.no_macros")
def vendored_quill_no_macros():
    flags = main_flags()
    bracket = native_bracket_text("quill")
    flag_lines = [line for line in flags.splitlines()
                  if line.startswith(("CXX_DEFINES", "CXX_INCLUDES", "CXX_FLAGS"))]
    print("quill gate compile flags: " + " | ".join(flag_lines))
    print("quill bracket switches: " + ", ".join(
        name + " " + ("OFF" if re.search(r"set\(\s*" + name + r"\s+OFF\s*\)", bracket)
                      else "not OFF") for name in QUILL_BRACKET_OFF))
    return emit("vendored.quill.no_macros", quill_macros_ok())


@case("vendored.quill.policy")
def vendored_quill_policy():
    flags = main_flags()
    forbidden, bracket_off = quill_forbidden_macros()
    project_option_findings = quill_project_option_findings()
    quill_include = str(ROOT / "external/quill/include")
    quill_rc, quill_trace = quill_policy_configure()
    macro_trace = quill_policy_trace_ok(quill_rc, quill_trace, bracket_off)
    planted_rc, planted_trace = quill_policy_configure(
        'set(QUILL_NEW_EXCLUSIVE ON CACHE BOOL "" FORCE)')
    bad_new_macro = not quill_policy_trace_ok(
        planted_rc, planted_trace, bracket_off)
    bad_cache_force = bool(quill_cmake_option_findings(
        'set(QUILL_DISABLE_NON_PREFIXED_MACROS ON CACHE BOOL "" FORCE)',
        "fixture/CMakeLists.txt"))
    built, command, log = quill_gate_compile()
    controls, diagnostics = quill_diagnostic_control(command) if built else (False, log)
    tokens = shlex.split(command) if command else []
    system_include = any(
        tokens[index] == "-isystem" and tokens[index + 1] == quill_include
        for index in range(len(tokens) - 1))
    no_macro_define = not any(token.startswith("-DQUILL_") for token in tokens)
    instrumentation = built and controls and system_include and no_macro_define
    good_flags = "-isystem " + quill_include + " -Werror"
    good_sources = ["source/quill/quill_gate.cpp"]
    fixtures = {
        "good_instrumentation": quill_instrumentation_flags_ok(
            good_flags, good_sources, True, True),
        "bad_isystem_rejected": not quill_instrumentation_flags_ok(
            "-Werror", good_sources, True, True),
        "bad_warn_rejected": not quill_instrumentation_flags_ok(
            "-isystem " + quill_include, good_sources, True, True),
        "bad_source_rejected": not quill_instrumentation_flags_ok(
            good_flags, good_sources + ["source/quill/extra.cpp"], True, True),
        "bad_sanitize_rejected": not quill_instrumentation_flags_ok(
            good_flags, good_sources, False, True),
        "bad_coverage_rejected": not quill_instrumentation_flags_ok(
            good_flags, good_sources, True, False),
        "bad_new_macro_rejected": bad_new_macro,
        "good_real_cmake_options": not project_option_findings,
        "bad_cache_force_option_rejected": bad_cache_force,
    }
    print("quill policy configure trace pass: " + str(macro_trace))
    print("quill policy forbidden macros: " + ", ".join(sorted(forbidden)))
    print("quill policy real CMake option findings: " + (
        "none" if not project_option_findings else "; ".join(project_option_findings)))
    print("quill gate compile flags: " + " | ".join(
        line for line in flags.splitlines()
        if line.startswith(("CXX_DEFINES", "CXX_INCLUDES", "CXX_FLAGS"))))
    print("quill policy instrumentation pass: " + str(instrumentation))
    print(diagnostics.strip())
    for label, ok in fixtures.items():
        print(f"quill policy fixture {label}: " + ("PASS" if ok else "FAIL"))
    return emit("vendored.quill.policy",
                macro_trace and not project_option_findings
                and instrumentation and all(fixtures.values()))


@case("vendored.quill.instrumentation")
def vendored_quill_instrumentation():
    quill_include = str(ROOT / "external/quill/include")
    built, command, log = quill_gate_compile()
    controls, diagnostics = quill_diagnostic_control(command) if built else (False, log)
    tokens = shlex.split(command) if command else []
    system_include = any(
        tokens[index] == "-isystem" and tokens[index + 1] == quill_include
        for index in range(len(tokens) - 1))
    instrumentation = quill_instrumentation_ok()
    good_flags = "-isystem " + quill_include + " -Werror"
    good_sources = ["source/quill/quill_gate.cpp"]
    good_fixture = quill_instrumentation_flags_ok(
        good_flags, good_sources, True, True)
    bad_isystem = quill_instrumentation_flags_ok(
        "-Werror", good_sources, True, True)
    bad_warn = quill_instrumentation_flags_ok(
        "-isystem " + quill_include, good_sources, True, True)
    bad_source = quill_instrumentation_flags_ok(
        good_flags, good_sources + ["source/quill/extra.cpp"], True, True)
    bad_sanitize = quill_instrumentation_flags_ok(
        good_flags, good_sources, False, True)
    bad_coverage = quill_instrumentation_flags_ok(
        good_flags, good_sources, True, False)
    print("quill gate compile command: " + (command or "<no compile line>"))
    print(diagnostics.strip())
    print("quill main compile flags: " + " | ".join(
        line for line in main_flags().splitlines()
        if line.startswith(("CXX_DEFINES", "CXX_INCLUDES", "CXX_FLAGS"))))
    print("quill instrumentation result: "
          + ("PASS" if instrumentation else "FAIL"))
    print("quill instrumentation good fixture: "
          + ("PASS" if good_fixture else "FAIL"))
    print("quill instrumentation bad isystem fixture: "
          + ("PASS" if bad_isystem else "FAIL"))
    print("quill instrumentation bad -Werror fixture: "
          + ("PASS" if bad_warn else "FAIL"))
    print("quill instrumentation bad source fixture: "
          + ("PASS" if bad_source else "FAIL"))
    print("quill instrumentation bad sanitize fixture: "
          + ("PASS" if bad_sanitize else "FAIL"))
    print("quill instrumentation bad coverage fixture: "
          + ("PASS" if bad_coverage else "FAIL"))
    return emit("vendored.quill.instrumentation",
                built and system_include and "-Werror" in tokens and controls
                and instrumentation and good_fixture and not bad_isystem
                and not bad_warn and not bad_source and not bad_sanitize
                and not bad_coverage)


@case("vendored.quill.system_include")
def vendored_quill_system_include():
    flags = main_flags()
    quill_include = "-isystem " + str(ROOT / "external/quill/include")
    built, command, log = quill_gate_compile()
    controls, diagnostics = quill_diagnostic_control(command) if built else (False, log)
    print("quill system include compile: " + (command or "<no compile line>"))
    print(diagnostics.strip())
    return emit("vendored.quill.system_include",
                quill_include in flags and built and quill_include in command
                and "-Werror" in command and controls)


@case("vendored.quill.project_diagnostics")
def vendored_quill_project_diagnostics():
    flags = main_flags()
    quill_include = "-isystem " + str(ROOT / "external/quill/include")
    built, command, log = quill_gate_compile()
    controls, diagnostics = quill_diagnostic_control(command) if built else (False, log)
    print("quill project diagnostics compile: " + (command or "<no compile line>"))
    print(diagnostics.strip())
    return emit("vendored.quill.project_diagnostics",
                "-Werror" in flags and quill_include in flags
                and built and "-Werror" in command
                and quill_include in command and controls)


@case("vendored.quill.no_clear")
def vendored_quill_no_clear():
    return emit("vendored.quill.no_clear",
                quill_no_clear_ok() and quill_no_clear_control())


@case("vendored.quill.install_switches")
def vendored_quill_install_switches():
    return emit("vendored.quill.install_switches", quill_install_switches_ok())


@case("vendored.quill.build_state")
def vendored_quill_build_state():
    return emit("vendored.quill.build_state", quill_build_state_ok())


@case("vendored.quill.policy_pin")
def vendored_quill_policy_pin():
    return emit("vendored.quill.policy_pin", quill_policy_ok())


@case("vendored.quill.option_defaults")
def vendored_quill_option_defaults():
    return emit("vendored.quill.option_defaults", quill_option_defaults_ok())


@case("vendored.quill.public_headers")
def vendored_quill_public_headers():
    text = script_text("tools/quill/quill_purity_scan.sh")
    return emit("vendored.quill.public_headers", "Summary: 0 findings" in text)


@case("vendored.quill.pristine")
def vendored_quill_pristine():
    return emit("vendored.quill.pristine", pristine_ok("quill"))


@case("vendored.quill.link")
def vendored_quill_link():
    real = link_ok("quill")
    probe = quill_link_probe()
    print(f"quill link: export check {real}, compile-run-drop probe {probe}")
    return emit("vendored.quill.link", real and probe)


@case("vendored.quill.install_zero")
def vendored_quill_install_zero():
    return emit("vendored.quill.install_zero", quill_install_zero_ok())


@case("vendored.quill.export_clean")
def vendored_quill_export_clean():
    return emit("vendored.quill.export_clean", quill_export_clean_ok())


@case("vendored.quill.shared_symbols")
def vendored_quill_shared_symbols():
    return emit("vendored.quill.shared_symbols", shared_quill_ok())


@case("vendored.quill.consumer")
def vendored_quill_consumer():
    return emit("vendored.quill.consumer", consumer_ok("quill"))


@case("vendored.quill.namespace_audit")
def vendored_quill_namespace_audit():
    return emit("vendored.quill.namespace_audit", shared_quill_namespace_ok())


@case("vendored.simdjson.pin")
def vendored_simdjson_pin():
    return emit("vendored.simdjson.pin", pin_ok("external/simdjson"))


@case("vendored.simdjson.gate_version")
def vendored_simdjson_gate_version():
    return emit("vendored.simdjson.gate_version", gate_ok("simdjson"))


@case("vendored.simdjson.system")
def vendored_simdjson_system():
    text = script_text("tools/simdjson/simdjson_purity_scan.sh")
    return emit("vendored.simdjson.system", "Summary: 0 findings" in text)


@case("vendored.simdjson.license")
def vendored_simdjson_license():
    return emit("vendored.simdjson.license", license_ok("external/simdjson/LICENSE"))


@case("vendored.simdjson.repin")
def vendored_simdjson_repin():
    return emit("vendored.simdjson.repin",
                repin_ok("simdjson", "external/simdjson", "bump"))


@case("vendored.simdjson.archive")
def vendored_simdjson_archive():
    return emit("vendored.simdjson.archive",
                script_ok("tools/simdjson/simdjson_nm_proof.sh", True))


@case("vendored.simdjson.ci_submodules")
def vendored_simdjson_ci_submodules():
    return emit("vendored.simdjson.ci_submodules",
                ci_submodules_ok() and ci_rule_ok("ci-exclusions"))


@case("vendored.simdjson.sanitizer")
def vendored_simdjson_sanitizer():
    script = "tools/rdct/simdjson_sanitizer_gate.py"
    base = ROOT / "tools/rdct/fixtures/simdjson_sanitizer"
    real = subprocess.run(
        [sys.executable, str(ROOT / script), str(ROOT)],
        cwd=ROOT, capture_output=True, text=True, check=False)
    print(real.stdout, end="")
    good = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "good")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    bad = subprocess.run(
        [sys.executable, str(ROOT / script), str(base / "bad")],
        cwd=ROOT, capture_output=True, text=True, check=False)
    ok = real.returncode == 0 and good.returncode == 0 and bad.returncode != 0
    return emit("vendored.simdjson.sanitizer", ok)


@case("vendored.simdjson.bracket_options")
def vendored_simdjson_bracket_options():
    report_bracket("simdjson", "libsimdjson.a")
    return emit("vendored.simdjson.bracket_options",
                native_bracket_options_ok("simdjson") and simdjson_bracket_control())


@case("vendored.simdjson.pristine")
def vendored_simdjson_pristine():
    return emit("vendored.simdjson.pristine", pristine_ok("simdjson"))


@case("vendored.simdjson.public_headers")
def vendored_simdjson_public_headers():
    text = script_text("tools/simdjson/simdjson_purity_scan.sh")
    return emit("vendored.simdjson.public_headers", "Summary: 0 findings" in text)


@case("vendored.simdjson.install_zero")
def vendored_simdjson_install_zero():
    return emit("vendored.simdjson.install_zero", install_clean("simdjson"))


@case("vendored.simdjson.export_clean")
def vendored_simdjson_export_clean():
    return emit("vendored.simdjson.export_clean", export_clean("simdjson"))


@case("vendored.simdjson.shared_symbols")
def vendored_simdjson_shared_symbols():
    return emit("vendored.simdjson.shared_symbols",
                shared_absent(r"simdjson") and symbol_audit_ok("simdjson"))


@case("vendored.simdjson.consumer")
def vendored_simdjson_consumer():
    return emit("vendored.simdjson.consumer", consumer_ok("simdjson"))


@case("vendored.yaml_cpp.pin")
def vendored_yaml_cpp_pin():
    return emit("vendored.yaml_cpp.pin", pin_ok("external/yaml-cpp"))


@case("vendored.yaml_cpp.empty")
def vendored_yaml_cpp_empty():
    return emit("vendored.yaml_cpp.empty", empty_ok("yaml_cpp"))


@case("vendored.yaml_cpp.version_diagnostic")
def vendored_yaml_cpp_version_diagnostic():
    return emit("vendored.yaml_cpp.version_diagnostic", yaml_version_ok())


@case("vendored.yaml_cpp.system")
def vendored_yaml_cpp_system():
    text = script_text("tools/yaml/yaml_purity_scan.sh")
    return emit("vendored.yaml_cpp.system", "Summary: 0 findings" in text)


@case("vendored.yaml_cpp.license")
def vendored_yaml_cpp_license():
    return emit("vendored.yaml_cpp.license", license_ok("external/yaml-cpp/LICENSE"))


@case("vendored.yaml_cpp.repin")
def vendored_yaml_cpp_repin():
    return emit("vendored.yaml_cpp.repin",
                repin_ok("yaml-cpp", "external/yaml-cpp", "bump"))


@case("vendored.yaml_cpp.archive")
def vendored_yaml_cpp_archive():
    return emit("vendored.yaml_cpp.archive",
                script_ok("tools/yaml/yaml_nm_proof.sh", True))


@case("vendored.yaml_cpp.ci_submodules")
def vendored_yaml_cpp_ci_submodules():
    return emit("vendored.yaml_cpp.ci_submodules",
                ci_submodules_ok() and ci_exclusions_ok()
                and ci_rule_ok("ci-exclusions"))


@case("vendored.yaml_cpp.bracket_options")
def vendored_yaml_cpp_bracket_options():
    report_bracket("yaml_cpp", "libyaml-cpp.a")
    return emit("vendored.yaml_cpp.bracket_options",
                native_bracket_options_ok("yaml_cpp") and yaml_cpp_bracket_control())


@case("vendored.yaml_cpp.install_rules")
def vendored_yaml_cpp_install_rules():
    return emit("vendored.yaml_cpp.install_rules",
                install_clean("yaml") and export_clean("yaml"))


@case("vendored.yaml_cpp.pristine")
def vendored_yaml_cpp_pristine():
    return emit("vendored.yaml_cpp.pristine", pristine_ok("yaml_cpp"))


@case("vendored.yaml_cpp.link")
def vendored_yaml_cpp_link():
    report_link("yaml_cpp")
    return emit("vendored.yaml_cpp.link", link_ok("yaml_cpp") and yaml_cpp_link_probe())


@case("vendored.yaml_cpp.public_headers")
def vendored_yaml_cpp_public_headers():
    text = script_text("tools/yaml/yaml_purity_scan.sh")
    return emit("vendored.yaml_cpp.public_headers", "Summary: 0 findings" in text)


@case("vendored.yaml_cpp.install_zero")
def vendored_yaml_cpp_install_zero():
    return emit("vendored.yaml_cpp.install_zero", install_clean("yaml"))


@case("vendored.yaml_cpp.export_clean")
def vendored_yaml_cpp_export_clean():
    return emit("vendored.yaml_cpp.export_clean", export_clean("yaml"))


@case("vendored.yaml_cpp.shared_symbols")
def vendored_yaml_cpp_shared_symbols():
    return emit("vendored.yaml_cpp.shared_symbols",
                shared_absent(r"yaml") and symbol_audit_ok("yaml_cpp"))


@case("vendored.yaml_cpp.namespace_audit")
def vendored_yaml_cpp_namespace_audit():
    return emit("vendored.yaml_cpp.namespace_audit", shared_absent(r"4YAML"))


@case("vendored.yaml_cpp.consumer")
def vendored_yaml_cpp_consumer():
    return emit("vendored.yaml_cpp.consumer", consumer_ok("yaml_cpp"))


@case("vendored.yaml_cpp.no_resolution")
def vendored_yaml_cpp_no_resolution():
    return emit("vendored.yaml_cpp.no_resolution", consumer_no_resolution_ok())


_THREAD_OUTPUT = threading.local()


class _ThreadStdout:
    def write(self, text: str) -> int:
        buffer = getattr(_THREAD_OUTPUT, "buffer", None)
        if buffer is not None:
            return buffer.write(text)
        return sys.__stdout__.write(text)

    def flush(self) -> None:
        buffer = getattr(_THREAD_OUTPUT, "buffer", None)
        if buffer is not None:
            buffer.flush()
        else:
            sys.__stdout__.flush()

    def __getattr__(self, name: str):
        return getattr(sys.__stdout__, name)


def _vendored_worker(index: int) -> tuple[int, str, str, bool]:
    name, fn = CASES[index]
    buffer = io.StringIO()
    _THREAD_OUTPUT.buffer = buffer
    try:
        try:
            ok = bool(fn())
        except Exception as exc:  # noqa: BLE001
            print(f"  exception: {exc}")
            ok = False
    finally:
        _THREAD_OUTPUT.buffer = None
    return index, name, buffer.getvalue(), ok


def main() -> int:
    original_stdout = sys.stdout
    sys.stdout = _ThreadStdout()
    failures = 0
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = {pool.submit(_vendored_worker, index): index
                       for index in _selected_indices()}
            for future in as_completed(futures):
                _index, name, text, ok = future.result()
                if text:
                    sys.stdout.write(text)
                if not ok:
                    failures += 1
    finally:
        sys.stdout = original_stdout
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
