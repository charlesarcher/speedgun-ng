#!/usr/bin/env python3
"""Script gate for the program and architecture records.

Each case asserts one structural fact the program-tier records state and
prints RDCT-CASE lines. The inventory finds a case through the declaration
list below; the case name is the function name.

# RDCT-CASE rdct_program_gate::product_consumer_api
# RDCT-CASE rdct_program_gate::architecture_foundation_standalone
# RDCT-CASE rdct_program_gate::architecture_vendored_sources
# RDCT-CASE rdct_program_gate::architecture_counters_seam
# RDCT-CASE rdct_program_gate::architecture_harness_seam
# RDCT-CASE rdct_program_gate::architecture_hunter_seam
# RDCT-CASE rdct_program_gate::architecture_docs_sources
# RDCT-CASE rdct_program_gate::architecture_rdct_gate
# RDCT-CASE rdct_program_gate::block_foundation
# RDCT-CASE rdct_program_gate::block_vendored
# RDCT-CASE rdct_program_gate::block_counters
# RDCT-CASE rdct_program_gate::block_harness
# RDCT-CASE rdct_program_gate::block_hunter
# RDCT-CASE rdct_program_gate::block_docs
# RDCT-CASE rdct_program_gate::block_rdct

Exit 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _ccache(compiler: str) -> list[str]:
    if shutil.which("ccache") and os.environ.get("CCACHE_DISABLE") != "1":
        return ["ccache", compiler]
    return [compiler]

ENTRY = "rdct_program_gate"
CASES: list = []


def case(fn):
    CASES.append(fn)
    return fn


class Gate:
    def __init__(self, root: Path, binary: Path) -> None:
        self.root = root
        self.binary = binary
        self.failures = 0

    def read(self, rel: str) -> str:
        cache = self.__dict__.setdefault("_read_cache", {})
        if rel not in cache:
            cache[rel] = (self.root / rel).read_text(encoding="utf-8")
        return cache[rel]

    def check(self, ok: bool, what: str) -> None:
        if not ok:
            self.failures += 1
            print(f"  assertion failed: {what}")


def compile_probe(g: Gate, source: str, label: str, extra_includes: tuple[str, ...] = ()) -> None:
    """Compile one translation unit against the public and export headers."""
    compiler = os.environ.get("CXX") or "c++"
    includes = [f"-I{g.root / 'include'}", f"-I{g.binary / 'export'}"]
    includes += [f"-I{Path(rel) if Path(rel).is_absolute() else g.root / rel}" for rel in extra_includes]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "probe.cpp"
        path.write_text(source, encoding="utf-8")
        result = subprocess.run(
            [*_ccache(compiler), "-std=c++23", "-fsyntax-only", *includes, str(path)],
            capture_output=True,
            text=True,
        )
    g.check(result.returncode == 0, f"{label} compiles: {result.stderr[:400]}")


def run_probe(g: Gate, source: str, label: str) -> None:
    """Build and run one translation unit against the shipped library."""
    compiler = os.environ.get("CXX") or "c++"
    includes = [f"-I{g.root / 'include'}", f"-I{g.binary / 'export'}"]
    flags: list[str] = []
    link_flags: list[str] = []
    cache = g.binary / "CMakeCache.txt"
    if cache.is_file():
        for line in cache.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith(("CMAKE_CXX_FLAGS:", "CMAKE_CXX_FLAGS_RELEASE:",
                                "CMAKE_CXX_FLAGS_SANITIZE:", "CMAKE_CXX_FLAGS_COVERAGE:")):
                flags += shlex.split(line.split("=", 1)[1])
            elif line.startswith(("CMAKE_EXE_LINKER_FLAGS:", "CMAKE_EXE_LINKER_FLAGS_RELEASE:",
                                  "CMAKE_EXE_LINKER_FLAGS_SANITIZE:",
                                  "CMAKE_EXE_LINKER_FLAGS_COVERAGE:")):
                link_flags += shlex.split(line.split("=", 1)[1])
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "probe.cpp"
        binary = Path(tmp) / "probe"
        path.write_text(source, encoding="utf-8")
        build = subprocess.run(
            [*_ccache(compiler), "-std=c++23", *flags, *link_flags, *includes, str(path),
             f"-L{g.binary}", "-lspeedgun-ng", "-ldl", "-lpthread", "-lm", "-lrt",
             "-o", str(binary)],
            capture_output=True, text=True,
        )
        if build.returncode != 0:
            g.check(False, f"{label} builds: {build.stderr[:400]}")
            return
        ran = subprocess.run([str(binary)], capture_output=True, text=True)
    g.check(ran.returncode == 0, f"{label} runs: exit {ran.returncode}")


def store_records(root: Path) -> list[dict]:
    sys.path.insert(0, str(root / "tools" / "rdct"))
    import rdct_common as c

    return c.all_requirements()


@case
def product_consumer_api(g: Gate) -> None:
    source = """
#include <speedgun-ng/benchmark.hpp>
int main() { return 0; }
"""
    compile_probe(g, source, "the benchmark header")


@case
def architecture_foundation_standalone(g: Gate) -> None:
    source = """
#include <speedgun-ng/dbc.hpp>
int main() { return 0; }
"""
    compile_probe(g, source, "the contract header")


@case
def architecture_vendored_sources(g: Gate) -> None:
    names = ("hwloc", "simdjson", "quill", "hdrhistogram_c", "yaml-cpp", "zlib")
    cmake = g.read("CMakeLists.txt")
    for rel in ("cmake/docs.cmake",):
        cmake += g.read(rel)
    fetch_blocks = re.findall(r"FetchContent_Declare\((.*?)\)", cmake, re.S)
    for name in names:
        directory = g.root / "external" / name
        g.check(directory.is_dir(), f"external/{name} exists")
        entry = (directory / "CMakeLists.txt").is_file() or (directory / "configure.ac").is_file()
        g.check(entry, f"external/{name} holds a build entry point")
        g.check(
            not any(name in block for block in fetch_blocks),
            f"no fetch declaration names {name}",
        )
    hwloc_stage = next(g.binary.glob("hwloc_vendor-prefix-*/stage/include"), None)
    hwloc_include = ("external/hwloc/include", str(hwloc_stage)) if hwloc_stage else ("external/hwloc/include",)
    probes = (
        ("hwloc", "hwloc.h", hwloc_include),
        ("simdjson", "simdjson.h", "external/simdjson/include"),
        ("quill", "quill/Backend.h", "external/quill/include"),
        ("yaml-cpp", "yaml-cpp/yaml.h", "external/yaml-cpp/include"),
        ("hdrhistogram_c", "hdr/hdr_histogram.h", "external/hdrhistogram_c/include"),
        ("zlib", "zlib.h", "external/zlib"),
    )
    for name, header, include in probes:
        extra = include if isinstance(include, tuple) else (include,)
        compile_probe(g, f"#include <{header}>\nint main() {{ return 0; }}\n",
                      f"the {name} header", extra)


@case
def architecture_counters_seam(g: Gate) -> None:
    g.check((g.root / "include/speedgun-ng/counters_fake.hpp").is_file(), "fake provider header")
    g.check((g.root / "test/source/counters_limit_source_test.cpp").is_file(), "limit source test file")
    g.check(
        "add_test(NAME counters_limit_source_test" in g.read("test/CMakeLists.txt"),
        "counters_limit_source_test is registered",
    )
    probe = """
#include <memory>
#include <speedgun-ng/counters.hpp>
#include <speedgun-ng/counters_fake.hpp>
auto main() -> int
{
  auto& system = sg::counters::System::local();
  auto fake = std::make_unique<sg::counters::FakeProvider>();
  fake->addCounter("machine", "scripted", "ops", "a scripted leaf");
  fake->setProgrammableCounters("machine", 3);
  if (!system.registerProvider(std::move(fake)).has_value()) { return 1; }
  const auto machine = system.object("machine");
  if (!machine.has_value()) { return 2; }
  return machine->programmableCounters().value_or(0) == 3 ? 0 : 3;
}
"""
    run_probe(g, probe, "the fake-provider limit seam")


@case
def architecture_harness_seam(g: Gate) -> None:
    source = """
#include <speedgun-ng/execution_context.hpp>
int main() { return 0; }
"""
    compile_probe(g, source, "the execution context header")


@case
def architecture_hunter_seam(g: Gate) -> None:
    source = """
#include <speedgun-ng/hunt.hpp>
int main() { return 0; }
"""
    compile_probe(g, source, "the hunt header")


@case
def architecture_docs_sources(g: Gate) -> None:
    script = "tools/docs/architecture_docs_sources_gate.py"
    base = g.root / "tools/docs/fixtures/architecture_docs_sources"
    for target, expect_zero, what in (
        (g.root, True, "the repository docs build reads its checked-in sources"),
        (base / "good", True, "the good docs sources fixture passes"),
        (base / "bad", False, "the bad docs sources fixture is refused"),
    ):
        result = subprocess.run(
            [sys.executable, str(g.root / script), str(target)],
            cwd=g.root, capture_output=True, text=True, check=False)
        g.check((result.returncode == 0) == expect_zero, what)


@case
def architecture_rdct_gate(g: Gate) -> None:
    sys.path.insert(0, str(g.root / "tools" / "rdct"))
    import rdct_common as c
    import rdct_validate

    scratch = Path(tempfile.mkdtemp(dir=g.binary, prefix="rdct-program-gate-"))
    try:
        (scratch / "datamodel/requirements").mkdir(parents=True, exist_ok=True)
        (scratch / "datamodel/schemas").symlink_to(g.root / "datamodel/schemas")
        (scratch / "datamodel/requirements/test_inventory.yaml").write_text("tests: []\n", encoding="utf-8")
        bad = scratch / "datamodel/requirements/bad.yaml"
        bad.write_text(
            "metadata:\n  product: SG\n  category: scratch\n  version: 1.0.0\n"
            "  last_updated: '2026-12-08'\nrequirements:\n"
            "- id: SG-SCRATCH-001\n  tier: block\n  area: scratch\n"
            "  component: scratch\n  type: functional\n  ears_pattern: ubiquitous\n"
            "  statement: The repository shall hold one scratch record.\n"
            "  verification:\n    method: test\n    criteria: The scratch record exists.\n"
            "    deciding: case:scratch::one\n  relationships:\n"
            "    verified_by:\n    - case:scratch::one\n  mystery: 1\n",
            encoding="utf-8",
        )
        saved_root, saved_requirements = c.ROOT, c.REQUIREMENTS
        c.ROOT, c.REQUIREMENTS = scratch, scratch / "datamodel/requirements"
        try:
            found = rdct_validate.errors("REQ-SCHEMA")
        finally:
            c.ROOT, c.REQUIREMENTS = saved_root, saved_requirements
    finally:
        pass
    g.check(
        any("SG-SCRATCH-001" in line or "bad.yaml" in line for line in found),
        f"the validator reads the record under the store root: {found[:2]}",
    )
    import shutil
    shutil.rmtree(scratch, ignore_errors=True)


def block_children(g: Gate, block: str) -> None:
    records = store_records(g.root)
    children = [
        rec
        for rec in records
        if block in ((rec.get("relationships") or {}).get("satisfies") or [])
    ]
    g.check(bool(children), f"{block} holds at least one child record")


@case
def block_foundation(g: Gate) -> None:
    block_children(g, "SG-BLK-FND-001")


@case
def block_vendored(g: Gate) -> None:
    block_children(g, "SG-BLK-VND-001")


@case
def block_counters(g: Gate) -> None:
    block_children(g, "SG-BLK-CNT-001")


@case
def block_harness(g: Gate) -> None:
    block_children(g, "SG-BLK-HARN-001")


@case
def block_hunter(g: Gate) -> None:
    block_children(g, "SG-BLK-HUNT-001")


@case
def block_docs(g: Gate) -> None:
    block_children(g, "SG-BLK-DOC-001")


@case
def block_rdct(g: Gate) -> None:
    block_children(g, "SG-BLK-RDCT-001")


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    binary = Path(argv[2]).resolve() if len(argv) > 2 else root / "build"
    sys.path.insert(0, str(root / "tools" / "rdct"))
    import rdct_case_py as rc

    gate = Gate(root, binary)
    failed = False
    for fn in CASES:
        token = f"{ENTRY}::{fn.__name__}"
        rc.begin(token)
        before = gate.failures
        try:
            fn(gate)
        except Exception as exc:  # noqa: BLE001
            gate.failures += 1
            print(f"  exception: {exc}")
        if gate.failures == before:
            rc.passed(token)
        else:
            failed = True
            rc.failed(token)
    print(f"{ENTRY}: {len(CASES)} cases, {gate.failures} assertion failures")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
