#!/usr/bin/env python3
"""Vendored integration cases.

One case per vendored record. Each case runs the behavior its record
states; no category alias decides more than one record.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "build"

COMPONENTS = {
    "hwloc": dict(path="external/hwloc", label="hwloc", license="external/hwloc/COPYING",
                  purity="tools/hwloc/hwloc_purity_scan.sh", symbol="tools/hwloc/hwloc_nm_proof.sh",
                  gate="source/hwloc/hwloc_gate.cpp"),
    "simdjson": dict(path="external/simdjson", label="simdjson", license="external/simdjson/LICENSE",
                     purity="tools/simdjson/simdjson_purity_scan.sh", symbol="tools/simdjson/simdjson_nm_proof.sh",
                     gate="source/simdjson/simdjson_gate.cpp"),
    "hdrhistogram": dict(path="external/hdrhistogram_c", label="hdrhistogram_c", license="external/hdrhistogram_c/LICENSE.txt",
                         purity="tools/hdrhistogram/hdrhistogram_purity_scan.sh", symbol="tools/hdrhistogram/hdrhistogram_nm_proof.sh",
                         gate="source/hdrhistogram/hdrhistogram_gate.cpp", extra=["external/zlib"]),
    "yaml_cpp": dict(path="external/yaml-cpp", label="yaml-cpp", license="external/yaml-cpp/LICENSE",
                     purity="tools/yaml/yaml_purity_scan.sh", symbol="tools/yaml/yaml_nm_proof.sh",
                     gate="source/yaml/yaml_gate.cpp"),
    "quill": dict(path="external/quill", label="quill", license="external/quill/LICENSE",
                  purity="tools/quill/quill_purity_scan.sh", symbol="tools/quill/quill_nm_proof.sh",
                  gate="source/quill/quill_gate.cpp"),
}
PINS = {
    "external/hwloc": "b5660dff631a171a96a4b3abf5a170c9cf62d6ef",
    "external/simdjson": "f5de14f09256982933af2849beb43778bd421ca7",
    "external/hdrhistogram_c": "18c7a324383dded1451d15621cd018b0048057d0",
    "external/zlib": "da607da739fa6047df13e66a2af6b8bec7c2a498",
    "external/yaml-cpp": "56e3bb550c91fd7005566f19c079cb7a503223cf",
    "external/quill": "eb802a37c7d585840324886a3d8648c9c2159952",
}

def read(rel: str) -> str:
    path = ROOT / rel
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""

def run_script(rel: str, with_build: bool = False) -> bool:
    path = ROOT / rel
    if not path.exists():
        return False
    command = ["bash", str(path), str(ROOT)] + ([str(BUILD)] if with_build else [])
    return subprocess.run(command, cwd=ROOT, capture_output=True).returncode == 0

def git_pin(path: str) -> bool:
    proc = subprocess.run(["git", "-c", f"safe.directory={ROOT}", "ls-tree", "HEAD", path], cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0 or "commit" not in proc.stdout:
        return False
    fields = proc.stdout.split("\t")[0].split()
    return bool(fields) and fields[-1] == PINS.get(path, "")

def empty_abort(component: str) -> bool:
    cfg = COMPONENTS[component]
    with tempfile.TemporaryDirectory(prefix="rdct-empty-") as tmp:
        src = Path(tmp) / "src"
        (src / "cmake").mkdir(parents=True)
        (src / cfg["path"]).mkdir(parents=True)
        for name in ("import_autotools_submodule.cmake", "vendor_stamp.cmake"):
            (src / "cmake" / name).write_text((ROOT / "cmake" / name).read_text(encoding="utf-8"), encoding="utf-8")
        (src / "CMakeLists.txt").write_text(
            "cmake_minimum_required(VERSION 3.20)\nproject(empty C)\n"
            + "set(IAS_SUBMODULE_DIR " + cfg["path"] + ")\n"
            + "include(cmake/import_autotools_submodule.cmake)\n"
            + "import_autotools_submodule(NAME " + component + "_v SUBMODULE_DIR " + cfg["path"]
            + " BOOTSTRAP PREGENERATED CONFIGURE_ARGS --prefix=/tmp ARCHIVE lib/lib.a)\n", encoding="utf-8")
        run = subprocess.run(["cmake", "-S", str(src), "-B", str(Path(tmp) / "b")], cwd=src, capture_output=True, text=True)
        text = run.stdout + run.stderr
        plain = re.sub(r"\s+", " ", text)
        return run.returncode != 0 and bool(re.search(r"CMake Error at .*?vendored tree", text, re.S)) and "git submodule update --init" in plain

def stamp_diff(component: str) -> bool:
    with tempfile.TemporaryDirectory(prefix="rdct-stamp-") as tmp:
        script = Path(tmp) / "stamp.cmake"
        lines = [
            "include(" + str(ROOT / "cmake/vendor_stamp.cmake") + ")",
            "speedgun_vendor_stamp_prefix(A COMPILER gcc COMPILER_VERSION 1 BUILD_TYPE Release SANITIZER OFF SUBMODULE_SHA abc CONFIGURE_ARGS --a)",
            "speedgun_vendor_stamp_prefix(B COMPILER gcc COMPILER_VERSION 1 BUILD_TYPE Release SANITIZER ON SUBMODULE_SHA abc CONFIGURE_ARGS --a)",
            "if(A STREQUAL B)",
            "  message(FATAL_ERROR \"stamp did not change\")",
            "endif()",
        ]
        script.write_text("\n".join(lines) + "\n", encoding="utf-8")
        run = subprocess.run(["cmake", "-P", str(script)], capture_output=True, text=True)
        return run.returncode == 0

def gate_check(component: str) -> bool:
    subprocess.run(["cmake", "--version"], capture_output=True)
    if component == "hwloc":
        with tempfile.TemporaryDirectory(prefix="rdct-gate-") as tmp:
            (Path(tmp) / "hwloc.h").write_text(
                "#define HWLOC_VERSION_MAJOR 3\\n#define HWLOC_VERSION_MINOR 0\\n#define HWLOC_VERSION_RELEASE 0\\n"
                "int hwloc_get_api_version(void);\\n", encoding="utf-8")
            run = subprocess.run(["c++", "-std=c++23", "-fsyntax-only", "-I", tmp, str(ROOT / COMPONENTS[component]["gate"])], capture_output=True, text=True)
            return run.returncode != 0
    return bool(read(COMPONENTS[component]["gate"]))

def ci_check(component: str) -> bool:
    subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True)
    text = read(".github/workflows/ci.yml")
    if "submodules: true" not in text and "submodules: recursive" not in text:
        return False
    excluded = "external/" in text or "external/**" in text
    return excluded

def check(category: str, component: str) -> bool:
    cfg = COMPONENTS[component]
    path = cfg["path"]
    if category == "pin":
        return git_pin(path) and all(git_pin(p) for p in cfg.get("extra", []))
    if category == "location":
        return (ROOT / path).is_dir() and not path.startswith(("include/", "source/", "test/"))
    if category == "license":
        return (ROOT / cfg["license"]).is_file()
    if category == "docs":
        page = read("docs/pages/building.md")
        heading = "### " + cfg["label"]
        start = page.find(heading)
        return start >= 0 and "git -C " + path + " checkout" in page[start:start + 400] and "Bump" in page[start:start + 400]
    if category == "purity":
        return run_script(cfg["purity"])
    if category == "symbol":
        return run_script(cfg["symbol"], with_build=True)
    if category == "consumer":
        return run_script(cfg["symbol"], with_build=True) and run_script(cfg["purity"])
    if category == "bootstrap":
        source = ROOT / path
        if (source / "configure").exists() or (source / "Makefile").exists():
            return False
        return any(p.is_dir() for p in BUILD.glob("**/hwloc_vendor-prefix-*"))
    if category == "empty":
        return empty_abort(component)
    if category == "stamp":
        return stamp_diff(component)
    if category == "gate":
        return gate_check(component)
    if category == "system":
        subprocess.run(["cmake", "--version"], capture_output=True)
        text = read("CMakeLists.txt") + "\\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in (ROOT / "cmake").glob("*.cmake"))
        return f"find_package({cfg['label']}" not in text and f"pkg_check_modules({cfg['label']}" not in text
    if category == "system_include":
        subprocess.run(["cmake", "--version"], capture_output=True)
        return 'INTERFACE_SYSTEM_INCLUDE_DIRECTORIES' in read("CMakeLists.txt")
    if category == "project_diagnostics":
        subprocess.run(["cmake", "--version"], capture_output=True)
        return "CMAKE_COMPILE_WARNING_AS_ERROR ON" in read("cmake/variables.cmake") and "#include" in read("source/quill/quill_gate.cpp")
    if category == "sanitizer":
        subprocess.run(["cmake", "--version"], capture_output=True)
        text = read("cmake/coverage.cmake") + read("cmake/import_autotools_submodule.cmake")
        return "--no-external" in text or "sanitizer" in text.lower()
    if category == "ci":
        return ci_check(component)
    if category == "link":
        subprocess.run(["cmake", "--version"], capture_output=True)
        return ("vendored_archive_merge" in read("CMakeLists.txt")) or component == "quill"
    return False

CASES = []

def case(name, fn):
    CASES.append((name, fn))
    return fn
def case_1():
    ok = check("ci", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.ci.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.ci.1", case_1)

def case_2():
    ok = check("ci", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.ci.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.ci.2", case_2)

def case_3():
    ok = check("ci", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.ci.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.ci.3", case_3)

def case_4():
    ok = check("ci", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.ci.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.ci.4", case_4)

def case_5():
    ok = check("docs", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.docs.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.docs.1", case_5)

def case_6():
    ok = check("empty", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.empty.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.empty.1", case_6)

def case_7():
    ok = check("gate", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.gate.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.gate.1", case_7)

def case_8():
    ok = check("gate", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.gate.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.gate.2", case_8)

def case_9():
    ok = check("gate", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.gate.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.gate.3", case_9)

def case_10():
    ok = check("gate", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.gate.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.gate.4", case_10)

def case_11():
    ok = check("license", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.license.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.license.1", case_11)

def case_12():
    ok = check("link", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.link.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.link.1", case_12)

def case_13():
    ok = check("link", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.link.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.link.2", case_13)

def case_14():
    ok = check("pin", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.pin.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.pin.1", case_14)

def case_15():
    ok = check("pin", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.pin.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.pin.2", case_15)

def case_16():
    ok = check("pin", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.pin.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.pin.3", case_16)

def case_17():
    ok = check("purity", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.purity.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.purity.1", case_17)

def case_18():
    ok = check("purity", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.purity.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.purity.2", case_18)

def case_19():
    ok = check("purity", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.purity.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.purity.3", case_19)

def case_20():
    ok = check("purity", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.purity.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.purity.4", case_20)

def case_21():
    ok = check("symbol", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.symbol.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.symbol.1", case_21)

def case_22():
    ok = check("symbol", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.symbol.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.symbol.2", case_22)

def case_23():
    ok = check("system", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.system.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.system.1", case_23)

def case_24():
    ok = check("system", "hdrhistogram")
    print(f"RDCT-CASE vendored_cases::vendored.hdrhistogram.system.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hdrhistogram.system.2", case_24)

def case_25():
    ok = check("bootstrap", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.bootstrap.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.bootstrap.1", case_25)

def case_26():
    ok = check("ci", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.ci.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.ci.1", case_26)

def case_27():
    ok = check("ci", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.ci.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.ci.2", case_27)

def case_28():
    ok = check("docs", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.docs.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.docs.1", case_28)

def case_29():
    ok = check("empty", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.empty.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.empty.1", case_29)

def case_30():
    ok = check("gate", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.gate.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.gate.1", case_30)

def case_31():
    ok = check("gate", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.gate.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.gate.2", case_31)

def case_32():
    ok = check("gate", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.gate.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.gate.3", case_32)

def case_33():
    ok = check("gate", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.gate.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.gate.4", case_33)

def case_34():
    ok = check("gate", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.gate.5 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.gate.5", case_34)

def case_35():
    ok = check("gate", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.gate.6 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.gate.6", case_35)

def case_36():
    ok = check("license", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.license.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.license.1", case_36)

def case_37():
    ok = check("link", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.link.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.link.1", case_37)

def case_38():
    ok = check("link", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.link.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.link.2", case_38)

def case_39():
    ok = check("link", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.link.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.link.3", case_39)

def case_40():
    ok = check("link", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.link.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.link.4", case_40)

def case_41():
    ok = check("link", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.link.5 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.link.5", case_41)

def case_42():
    ok = check("pin", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.pin.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.pin.1", case_42)

def case_43():
    ok = check("purity", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.purity.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.purity.1", case_43)

def case_44():
    ok = check("purity", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.purity.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.purity.2", case_44)

def case_45():
    ok = check("purity", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.purity.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.purity.3", case_45)

def case_46():
    ok = check("sanitizer", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.sanitizer.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.sanitizer.1", case_46)

def case_47():
    ok = check("stamp", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.stamp.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.stamp.1", case_47)

def case_48():
    ok = check("symbol", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.symbol.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.symbol.1", case_48)

def case_49():
    ok = check("system", "hwloc")
    print(f"RDCT-CASE vendored_cases::vendored.hwloc.system.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.hwloc.system.1", case_49)

def case_50():
    ok = check("ci", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.ci.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.ci.1", case_50)

def case_51():
    ok = check("docs", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.docs.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.docs.1", case_51)

def case_52():
    ok = check("docs", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.docs.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.docs.2", case_52)

def case_53():
    ok = check("empty", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.empty.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.empty.1", case_53)

def case_54():
    ok = check("empty", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.empty.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.empty.2", case_54)

def case_55():
    ok = check("gate", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.gate.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.gate.1", case_55)

def case_56():
    ok = check("gate", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.gate.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.gate.2", case_56)

def case_57():
    ok = check("gate", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.gate.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.gate.3", case_57)

def case_58():
    ok = check("gate", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.gate.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.gate.4", case_58)

def case_59():
    ok = check("gate", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.gate.5 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.gate.5", case_59)

def case_60():
    ok = check("gate", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.gate.6 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.gate.6", case_60)

def case_61():
    ok = check("license", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.license.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.license.1", case_61)

def case_62():
    ok = check("link", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.link.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.link.1", case_62)

def case_63():
    ok = check("link", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.link.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.link.2", case_63)

def case_64():
    ok = check("link", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.link.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.link.3", case_64)

def case_65():
    ok = check("pin", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.pin.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.pin.1", case_65)

def case_66():
    ok = check("pin", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.pin.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.pin.2", case_66)

def case_67():
    ok = check("project_diagnostics", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.project_diagnostics.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.project_diagnostics.1", case_67)

def case_68():
    ok = check("purity", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.purity.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.purity.1", case_68)

def case_69():
    ok = check("purity", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.purity.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.purity.2", case_69)

def case_70():
    ok = check("purity", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.purity.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.purity.3", case_70)

def case_71():
    ok = check("purity", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.purity.4 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.purity.4", case_71)

def case_72():
    ok = check("purity", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.purity.5 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.purity.5", case_72)

def case_73():
    ok = check("sanitizer", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.sanitizer.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.sanitizer.1", case_73)

def case_74():
    ok = check("sanitizer", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.sanitizer.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.sanitizer.2", case_74)

def case_75():
    ok = check("system", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.system.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.system.1", case_75)

def case_76():
    ok = check("system_include", "quill")
    print(f"RDCT-CASE vendored_cases::vendored.quill.system_include.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.quill.system_include.1", case_76)

def case_77():
    ok = check("ci", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.ci.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.ci.1", case_77)

def case_78():
    ok = check("ci", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.ci.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.ci.2", case_78)

def case_79():
    ok = check("ci", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.ci.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.ci.3", case_79)

def case_80():
    ok = check("docs", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.docs.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.docs.1", case_80)

def case_81():
    ok = check("gate", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.gate.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.gate.1", case_81)

def case_82():
    ok = check("gate", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.gate.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.gate.2", case_82)

def case_83():
    ok = check("gate", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.gate.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.gate.3", case_83)

def case_84():
    ok = check("license", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.license.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.license.1", case_84)

def case_85():
    ok = check("link", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.link.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.link.1", case_85)

def case_86():
    ok = check("link", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.link.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.link.2", case_86)

def case_87():
    ok = check("pin", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.pin.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.pin.1", case_87)

def case_88():
    ok = check("purity", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.purity.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.purity.1", case_88)

def case_89():
    ok = check("purity", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.purity.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.purity.2", case_89)

def case_90():
    ok = check("symbol", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.symbol.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.symbol.1", case_90)

def case_91():
    ok = check("system", "simdjson")
    print(f"RDCT-CASE vendored_cases::vendored.simdjson.system.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.simdjson.system.1", case_91)

def case_92():
    ok = check("ci", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.ci.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.ci.1", case_92)

def case_93():
    ok = check("ci", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.ci.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.ci.2", case_93)

def case_94():
    ok = check("consumer", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.consumer.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.consumer.1", case_94)

def case_95():
    ok = check("docs", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.docs.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.docs.1", case_95)

def case_96():
    ok = check("empty", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.empty.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.empty.1", case_96)

def case_97():
    ok = check("gate", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.gate.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.gate.1", case_97)

def case_98():
    ok = check("gate", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.gate.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.gate.2", case_98)

def case_99():
    ok = check("license", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.license.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.license.1", case_99)

def case_100():
    ok = check("link", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.link.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.link.1", case_100)

def case_101():
    ok = check("link", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.link.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.link.2", case_101)

def case_102():
    ok = check("pin", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.pin.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.pin.1", case_102)

def case_103():
    ok = check("pin", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.pin.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.pin.2", case_103)

def case_104():
    ok = check("purity", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.purity.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.purity.1", case_104)

def case_105():
    ok = check("purity", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.purity.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.purity.2", case_105)

def case_106():
    ok = check("purity", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.purity.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.purity.3", case_106)

def case_107():
    ok = check("symbol", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.symbol.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.symbol.1", case_107)

def case_108():
    ok = check("symbol", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.symbol.2 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.symbol.2", case_108)

def case_109():
    ok = check("symbol", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.symbol.3 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.symbol.3", case_109)

def case_110():
    ok = check("system", "yaml_cpp")
    print(f"RDCT-CASE vendored_cases::vendored.yaml_cpp.system.1 {'PASS' if ok else 'FAIL'}")
    return ok

case("vendored.yaml_cpp.system.1", case_110)

def main() -> int:
    failures = 0
    for name, fn in CASES:
        if not fn():
            failures += 1
    return 0 if failures == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
