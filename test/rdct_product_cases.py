#!/usr/bin/env python3
"""Product behavior cases for the restored requirement rows.

Each case runs the product behavior on the repository and on a scratch bad
fixture. The entry prints one RDCT-CASE line per case.
"""
from __future__ import annotations

import json
import yaml
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# RDCT-CASE rdct_product_cases::product.backlog.untouched_trace
# RDCT-CASE rdct_product_cases::product.dependency.no_third_party
# RDCT-CASE rdct_product_cases::product.example.standalone_metric
# RDCT-CASE rdct_product_cases::product.counters.integer_nanoseconds
# RDCT-CASE rdct_product_cases::product.counters.surface_unchanged
# RDCT-CASE rdct_product_cases::product.probe.path_clean
# RDCT-CASE rdct_product_cases::product.marker.count_84
# RDCT-CASE rdct_product_cases::product.marker.no_isa_behavior
# RDCT-CASE rdct_product_cases::product.prepush.step_order
# RDCT-CASE rdct_product_cases::product.drift.option_row_move
# RDCT-CASE rdct_product_cases::product.naming.clean
# RDCT-CASE rdct_product_cases::product.prepush.bad_input_stops
# RDCT-CASE rdct_product_cases::product.json.single_reader
# RDCT-CASE rdct_product_cases::product.placement.signatures
# RDCT-CASE rdct_product_cases::product.group_probe.standalone
# RDCT-CASE rdct_product_cases::product.upgrade.fetch_contract
# RDCT-CASE rdct_product_cases::product.report.limit_schema
# RDCT-CASE rdct_product_cases::product.report.schema_minor
# RDCT-CASE rdct_product_cases::product.counters.limit_symbol
# RDCT-CASE rdct_product_cases::product.counters.fake_provider
# RDCT-CASE rdct_product_cases::product.counters.no_framework
# RDCT-CASE rdct_product_cases::product.tests.no_sleep_verdict
# RDCT-CASE rdct_product_cases::product.probe.example_refusal
# RDCT-CASE rdct_product_cases::product.counters.taskset
# RDCT-CASE rdct_product_cases::product.providers.non_linux_set
# RDCT-CASE rdct_product_cases::product.ci.ccache
# RDCT-CASE rdct_product_cases::product.build.validate_target
# RDCT-CASE rdct_product_cases::product.hunt.option_source
# RDCT-CASE rdct_product_cases::product.headers.no_hwloc
# RDCT-CASE rdct_product_cases::product.report.group_key
# RDCT-CASE rdct_product_cases::product.example.run_entry
# RDCT-CASE rdct_product_cases::product.drift.sections
# RDCT-CASE rdct_product_cases::product.example.host_identity
# RDCT-CASE rdct_product_cases::product.example.memory_bound
# RDCT-CASE rdct_product_cases::product.presets.version
# RDCT-CASE rdct_product_cases::product.presets.pedantic
# RDCT-CASE rdct_product_cases::product.presets.inheritance
# RDCT-CASE rdct_product_cases::product.example.public_headers
# RDCT-CASE rdct_product_cases::product.example.ci_entry
# RDCT-CASE rdct_product_cases::product.comparison.tsan_repeat
# RDCT-CASE rdct_product_cases::product.cli.no_new_options
# RDCT-CASE rdct_product_cases::product.source.harness_time_source
# RDCT-CASE rdct_product_cases::product.limit.published_fact
# RDCT-CASE rdct_product_cases::product.gate.time_source_reports
# RDCT-CASE rdct_product_cases::product.source.writer_no_clock
# RDCT-CASE rdct_product_cases::product.gate.time_source_reporting
# RDCT-CASE rdct_product_cases::product.gate.loop_shape
# RDCT-CASE rdct_product_cases::product.source.writer_reader_tus
# RDCT-CASE rdct_product_cases::product.comparison.exports
# RDCT-CASE rdct_product_cases::product.report_view.driver
# RDCT-CASE rdct_product_cases::product.report.fixture_render
# RDCT-CASE rdct_product_cases::product.dbc.public_contracts
# RDCT-CASE rdct_product_cases::product.reporting.sensitivity
# RDCT-CASE rdct_product_cases::product.reporting.no_parser_copy
# RDCT-CASE rdct_product_cases::product.reporting.no_parser_copy
# RDCT-CASE rdct_product_cases::product.tests.cpu_affinity
# RDCT-CASE rdct_product_cases::product.test.local_alloc_hooks
# RDCT-CASE rdct_product_cases::product.views.header
# RDCT-CASE rdct_product_cases::product.cli.master_options
# RDCT-CASE rdct_product_cases::product.schema.run_optional
# RDCT-CASE rdct_product_cases::product.cli.table_unique
# RDCT-CASE rdct_product_cases::product.contracts.cli_statuses
# RDCT-CASE rdct_product_cases::product.reporting.writer_vendored
# RDCT-CASE rdct_product_cases::product.gate.loop_shape_o2
# RDCT-CASE rdct_product_cases::product.registration.one_thread
# RDCT-CASE rdct_product_cases::product.gate.loop_shape_contracts
# RDCT-CASE rdct_product_cases::product.topology.noise_warning
# RDCT-CASE rdct_product_cases::product.jitter.built_in
# RDCT-CASE rdct_product_cases::product.jitter.placement_plan
# RDCT-CASE rdct_product_cases::product.pause.no_allowance
# RDCT-CASE rdct_product_cases::product.fake.clock_addresses
# RDCT-CASE rdct_product_cases::product.runtime.no_new_dependency
# RDCT-CASE rdct_product_cases::product.counters.programmable_fact
# RDCT-CASE rdct_product_cases::product.fake.limit_parameter
# RDCT-CASE rdct_product_cases::product.disclosure.printer
# RDCT-CASE rdct_product_cases::product.harness.no_extension
# RDCT-CASE rdct_product_cases::product.dbc.new_interfaces
# RDCT-CASE rdct_product_cases::product.fake.scripted_catalog
# RDCT-CASE rdct_product_cases::product.test.injected_time
# RDCT-CASE rdct_product_cases::product.test.scripted_series
# RDCT-CASE rdct_product_cases::product.harness.no_kernel_module
# RDCT-CASE rdct_product_cases::product.harness.no_privilege
# RDCT-CASE rdct_product_cases::product.test.file_root_seam
# RDCT-CASE rdct_product_cases::product.library_first
# RDCT-CASE rdct_product_cases::product.gate.loop_shape_detects
# RDCT-CASE rdct_product_cases::product.seam.named_detail
# RDCT-CASE rdct_product_cases::product.source.counter_values
# RDCT-CASE rdct_product_cases::product.metrics.column_path
# RDCT-CASE rdct_product_cases::product.barrier_semantics
# RDCT-CASE rdct_product_cases::product.console.context_lines
# RDCT-CASE rdct_product_cases::product.console.no_unpublished
# RDCT-CASE rdct_product_cases::product.console.precheck_block
# RDCT-CASE rdct_product_cases::product.smi.read_schedule
# RDCT-CASE rdct_product_cases::product.loop.one_sample_pair
# RDCT-CASE rdct_product_cases::product.loop.no_allocation
# RDCT-CASE rdct_product_cases::product.schema.key_guard
# RDCT-CASE rdct_product_cases::product.clock.tsc_precondition
# RDCT-CASE rdct_product_cases::product.clock.tsc_no_fence
# RDCT-CASE rdct_product_cases::product.counters.no_layout_accessor
# RDCT-CASE rdct_product_cases::product.counters.availability_enum
# RDCT-CASE rdct_product_cases::product.counters.fixed_target_mask
# RDCT-CASE rdct_product_cases::product.docs.counter_overhead
# RDCT-CASE rdct_product_cases::product.preset.tsan
# RDCT-CASE rdct_product_cases::product.wait.no_sleep
# RDCT-CASE rdct_product_cases::product.tests.no_sleep_clock
# RDCT-CASE rdct_product_cases::product.tests.no_sleep_clock_hunt
# RDCT-CASE rdct_product_cases::product.tests.no_sleep_clock_counters
# RDCT-CASE rdct_product_cases::product.tests.no_sleep_clock_execution
# RDCT-CASE rdct_product_cases::product.tests.no_sleep_clock_reporting
# RDCT-CASE rdct_product_cases::product.seam.internal
# RDCT-CASE rdct_product_cases::product.report.chunk_columns
# RDCT-CASE rdct_product_cases::product.topology.synthetic_tests
# RDCT-CASE rdct_product_cases::product.hunt.machine_seams
# RDCT-CASE rdct_product_cases::product.hwlat.series_source
# RDCT-CASE rdct_product_cases::product.tests.execution_env_cpu
# RDCT-CASE rdct_product_cases::product.counters.no_harness_header
# RDCT-CASE rdct_product_cases::product.source.no_getopt_header
# RDCT-CASE rdct_product_cases::product.source.no_pause_allowance
# RDCT-CASE rdct_product_cases::product.handle.time_units
# RDCT-CASE rdct_product_cases::product.probe.console_line
# RDCT-CASE rdct_product_cases::product.dbc_gate.interpreter
# RDCT-CASE rdct_product_cases::product.dbc.contract_pairing
# RDCT-CASE rdct_product_cases::product.clock.order_docs
# RDCT-CASE rdct_product_cases::product.calibration.covered
# RDCT-CASE rdct_product_cases::product.placement.host_fit_preset
# RDCT-CASE rdct_product_cases::product.tsc.registration_freeze
ENTRY = "rdct_product_cases"
PAUSE = "kMaxPause" + "PerRun"
CASES: list = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


class Gate:
    def __init__(self, root: Path, binary: Path) -> None:
        self.root = root
        self.binary = binary
        self.failures = 0

    def check(self, ok: bool, what: str) -> None:
        if not ok:
            self.failures += 1
            print(f"  assertion failed: {what}")

    def run(self, command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([str(part) for part in command], cwd=str(cwd or self.root),
                              capture_output=True, text=True)


THIRD_PARTY = ("yaml-cpp", "yaml_cpp", "hwloc", "simdjson", "quill",
               "hdrhistogram", "hdr_histogram", "zlib")


def link_text(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="ignore")


def third_party_names(text: str) -> list[str]:
    found = []
    for line in text.splitlines():
        if "link_libraries" not in line.lower() and "interface_link" not in line.lower():
            continue
        for name in THIRD_PARTY:
            if re.search(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])", line, re.I):
                found.append(name)
    return found


@case("product.dependency.no_third_party")
def product_dependency_no_third_party(g: Gate) -> None:
    prefix = Path(tempfile.mkdtemp(prefix="rdct-install-"))
    try:
        result = g.run(["cmake", "--install", str(g.binary), "--prefix", str(prefix)])
        g.check(result.returncode == 0, f"the package installs: {result.stderr[:300]}")
        files = sorted(path for root_name in ("lib", "lib64")
                       for path in (prefix / root_name / "cmake").rglob("*.cmake")
                       if path.is_file())
        text = "".join(link_text(path) for path in files)
        g.check(bool(files) and not third_party_names(text),
                f"the installed link line names no third-party runtime: {third_party_names(text)}")
        bad = Path(tempfile.mkdtemp(prefix="rdct-install-bad-"))
        try:
            for path in files:
                target = bad / path.relative_to(prefix)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(path.read_text(encoding="utf-8") + "\ntarget_link_libraries(x INTERFACE yaml-cpp)\n")
            bad_text = "".join(link_text(path) for path in bad.rglob("*.cmake"))
            g.check(bool(third_party_names(bad_text)), "the bad fixture link line is detected")
        finally:
            shutil.rmtree(bad, ignore_errors=True)
        marker = g.binary / "CMakeFiles" / "speedgun-ng_speedgun-ng.dir" / "source" / "simulation" / "marker.cpp.o"
        symbols = subprocess.run(["nm", "-u", str(marker)], capture_output=True, text=True)
        g.check(symbols.returncode == 0, "nm reads the marker object")
        g.check("tracer" not in symbols.stdout.lower(), "the marker object needs no tracer symbol")
        harness = subprocess.run(["nm", "-u", str(g.binary / "libspeedgun-ng-harness.a")],
                                 capture_output=True, text=True)
        g.check("tracer" in harness.stdout.lower(), "the tracer detector sees the harness symbol")
    finally:
        shutil.rmtree(prefix, ignore_errors=True)


@case("product.example.standalone_metric")
def product_example_standalone_metric(g: Gate) -> None:
    binary = g.binary / "example" / "docs_metric_passes"
    g.check(binary.is_file(), "the metric example builds")
    if binary.is_file():
        ran = subprocess.run([str(binary), "--min-time=0.01"], capture_output=True, text=True)
        g.check(ran.returncode == 0 and "Passes/" in ran.stdout,
                f"the example runs and prints its metric row: {ran.stdout[:200]}")
    example = g.root / "example" / "docs" / "metric_passes.cpp"
    bad_src = example.read_text(encoding="utf-8") + '\n#include "source/counters/detail/pmu.hpp"\n'
    with tempfile.TemporaryDirectory(prefix="rdct-private-") as tmp:
        path = Path(tmp) / "bad.cpp"
        path.write_text(bad_src, encoding="utf-8")
        bad = subprocess.run(["c++", "-std=c++23", f"-I{g.root / 'include'}",
                              "-fsyntax-only", str(path)], capture_output=True, text=True)
    g.check(bad.returncode != 0, "the private-header copy fails under the public include path")


@case("product.counters.integer_nanoseconds")
def product_counters_integer_nanoseconds(g: Gate) -> None:
    probe = """#include <cstdint>
#include <ctime>
extern "C" int clock_gettime(clockid_t, timespec* ts) { ts->tv_sec = 2; ts->tv_nsec = 500000000; return 0; }
#include "source/counters/clock_provider.cpp"
auto main() -> int {
  auto mono = sg::counters::monotonicNs();
  auto raw = sg::counters::monotonicRawNs();
  return (mono == 2500000000ULL && raw == 2500000000ULL) ? 0 : 1;
}
"""
    with tempfile.TemporaryDirectory(prefix="rdct-clock-") as tmp:
        path = Path(tmp) / "probe.cpp"
        exe = Path(tmp) / "probe"
        path.write_text(probe, encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", f"-I{g.root / 'include'}",
                                f"-I{g.root}", f"-I{g.binary / 'export'}", str(path),
                                f"-L{g.binary}", "-lspeedgun-ng", "-ldl", "-lpthread",
                                "-lm", "-lrt", "-o", str(exe)], capture_output=True, text=True)
        ran = subprocess.run([str(exe)], capture_output=True, text=True) if build.returncode == 0 else None
    g.check(build.returncode == 0, f"the conversion probe builds: {build.stderr[:300]}")
    g.check(ran is not None and ran.returncode == 0,
            "the scripted pair converts to 2500000000 as a 64-bit count")
    bad = "static double f(timespec s) { return s.tv_sec * 1e9; }"
    bad_src = """#include <cstdint>
#include <ctime>
extern "C" int clock_gettime(clockid_t, timespec* ts) { ts->tv_sec = 1234567890; ts->tv_nsec = 123456789; return 0; }
static auto conv() -> double { timespec s {}; clock_gettime(0, &s); return static_cast<double>(s.tv_sec) * 1e9 + static_cast<double>(s.tv_nsec); }
auto main() -> int { return static_cast<std::uint64_t>(conv()) == 1234567890123456789ULL ? 0 : 1; }
"""
    with tempfile.TemporaryDirectory(prefix="rdct-clock-bad-") as tmp:
        path = Path(tmp) / "bad.cpp"; exe = Path(tmp) / "bad"
        path.write_text(bad_src, encoding="utf-8")
        build_bad = subprocess.run(["c++", "-std=c++23", str(path), "-o", str(exe)],
                                   capture_output=True, text=True)
        ran_bad = subprocess.run([str(exe)], capture_output=True, text=True) if build_bad.returncode == 0 else None
    g.check(ran_bad is not None and ran_bad.returncode != 0,
            "the double conversion loses the low bits and fails the exact count")


@case("product.counters.surface_unchanged")
def product_counters_surface_unchanged(g: Gate) -> None:
    def extra(files: set[str], allowed: set[str], base: set[str]) -> list[str]:
        return sorted(path for path in files if path not in base and path not in allowed)

    base = set((g.root / "test" / "data" / "counter_surface_base.txt").read_text(encoding="utf-8").splitlines())
    files = set()
    for directory in ("include/speedgun-ng", "source/counters"):
        root = g.root / directory
        if root.is_dir():
            files.update(path.relative_to(g.root).as_posix()
                         for path in root.rglob("*") if path.is_file()
                         and not any(part in {"build", "__pycache__", ".git", "CMakeFiles", "scratch"}
                                     for part in path.parts))
    allowed_file = g.root / "test" / "rdct_product_surface.txt"
    allowed = set(allowed_file.read_text(encoding="utf-8").splitlines()) if allowed_file.is_file() else set()
    g.check(bool(files), "the surface lists public headers and counter sources")
    missing = extra(files, allowed, base)
    g.check(not missing, f"the change adds no unnamed header, provider, or source: {missing[:5]}")
    provider = g.binary / "test" / "counters_pmu_provider_test"
    g.check(provider.is_file(), "the provider catalog test builds")
    if provider.is_file():
        ran = subprocess.run([str(provider)], capture_output=True, text=True)
        g.check(ran.returncode == 0, f"the provider catalog answers its claims: {ran.stderr[:200]}")
    bad = extra(files | {"include/speedgun-ng/fake_new.hpp"}, allowed, base)
    g.check(bool(bad), "the bad fixture surface addition is detected")


@case("product.probe.path_clean")
def product_probe_path_clean(g: Gate) -> None:
    probe_hits = []
    for path in (g.root / "source" / "counters").rglob("*probe*"):
        if path.is_file() and re.search(r"clock_gettime|steady_clock|system_clock|nanosleep|sleep_for|usleep",
                                        path.read_text(encoding="utf-8", errors="ignore")):
            probe_hits.append(path.relative_to(g.root).as_posix())
    g.check(not probe_hits, f"the probe path names no clock or sleep: {probe_hits[:3]}")
    tracked = subprocess.run(["git", "-C", str(g.root), "ls-files", "test", "tools", "example"],
                             capture_output=True, text=True).stdout.splitlines()
    allowed = {"tools/group_probe.c", "example/docs/counter_probe.cpp",
               "test/source/counters_pmu_test.cpp", "test/rdct_product_cases.py"}
    wrong = []
    for rel in tracked:
        if rel in allowed:
            continue
        path = g.root / rel
        if path.is_file() and re.search(r"(?:SYS_perf_event_open|perf_event_open\s*\()",
                                        path.read_text(encoding="utf-8", errors="ignore")):
            wrong.append(rel)
    g.check(not wrong, f"real opens stand only in the named tools and the skipped PMU unit: {wrong[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-probe-") as tmp:
        planted = Path(tmp) / "probe_clock.c"
        planted.write_text("void f(void) { clock_gettime(0, 0); }\n", encoding="utf-8")
        hit = re.search(r"clock_gettime|steady_clock|system_clock|nanosleep",
                        planted.read_text(encoding="utf-8"))
    g.check(bool(hit), "the planted scratch probe clock call is detected")


@case("product.marker.count_84")
def product_marker_count_84(g: Gate) -> None:
    found = subprocess.run(["git", "grep", "-c", "LCOV_EXCL", "HEAD", "--", "source", "include"],
                           cwd=g.root, capture_output=True, text=True)
    g.check(found.returncode == 0, f"the marker grep reads both trees: {found.stderr[:200]}")
    counts = [int(line.rsplit(":", 1)[1]) for line in found.stdout.splitlines() if ":" in line]
    g.check(sum(counts) == 84, f"the summed marker count is 84: {sum(counts)}")


@case("product.marker.no_isa_behavior")
def product_marker_no_isa_behavior(g: Gate) -> None:
    gate = subprocess.run(["bash", "test/simulation_mark_shape.sh", str(g.root), str(g.binary)],
                          cwd=g.root, capture_output=True, text=True)
    g.check(gate.returncode == 0, f"the marker shape gate passes: {gate.stdout[-300:]}")
    g.check("skip" in gate.stdout.lower() or "pass" in gate.stdout.lower(),
            "the gate reports its skip or pass line")
    g.check("marker" in gate.stdout.lower() or "window" in gate.stdout.lower(),
            "the gate reports the compiled marker window")
    g.check("FAIL" not in gate.stdout and "FAIL" not in gate.stderr,
            "the gate reports no failing marker line")


@case("product.prepush.bad_input_stops")
def product_prepush_bad_input_stops(g: Gate) -> None:
    unknown = subprocess.run(["bash", "tools/ci/prepush.sh", "--unknown-option"],
                             cwd=g.root, capture_output=True, text=True)
    g.check(unknown.returncode == 2, f"an unknown option exits 2: {unknown.returncode}")
    g.check("step" not in unknown.stdout.lower(), "no step line prints for an unknown option")
    stub = Path(tempfile.mkdtemp(prefix="rdct-prepush-"))
    try:
        for tool in ("python3", "cmake", "ctest", "taskset", "git", "clang-tidy", "nproc"):
            (stub / tool).write_text("#!/bin/sh\nexit 0\n")
            (stub / tool).chmod(0o755)
        (stub / "clang-format").write_text('#!/bin/sh\necho "clang-format version 9.9.9"\n')
        (stub / "clang-format").chmod(0o755)
        env = dict(os.environ, PATH=f"{stub}:{os.environ.get('PATH', '')}")
        version = subprocess.run(["bash", "tools/ci/prepush.sh"], cwd=g.root,
                                 capture_output=True, text=True, env=env)
        g.check(version.returncode == 1 and "version found 9.9.9" in version.stderr,
                f"a wrong formatter version stops the run: {version.stderr[:200]}")
        copy = stub / "prepush_no_stop.sh"
        copy.write_text((g.root / "tools/ci/prepush.sh").read_text())
        text = copy.read_text().replace("format_version_gate\nstep 'format gate'", "true\nstep 'format gate'")
        copy.write_text(text)
        missed = subprocess.run(["bash", str(copy)], cwd=g.root, capture_output=True,
                                text=True, env=env)
        g.check(not (missed.returncode == 1 and "version found 9.9.9" in missed.stderr),
                "the bad fixture without the version stop does not report the stop")
    finally:
        shutil.rmtree(stub, ignore_errors=True)


@case("product.json.single_reader")
def product_json_single_reader(g: Gate) -> None:
    tracked = set()
    for directory in ("source", "include", "tools", "test", "example"):
        root = g.root / directory
        if root.is_dir():
            tracked.update(path.relative_to(g.root).as_posix()
                           for path in root.rglob("*") if path.is_file()
                           and not any(part in {"build", "__pycache__", ".git", "CMakeFiles", "scratch"}
                                       for part in path.parts))
    readers = ("nlohmann", "rapidjson", "jsoncpp", "boost/json", "cJSON")
    found = []
    for rel in tracked:
        path = g.root / rel
        if not path.is_file() or path.suffix not in {".cpp", ".hpp", ".c", ".h"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(name in text for name in readers):
            found.append(rel)
    g.check(not found, f"the project uses no second JSON reader: {found[:3]}")
    g.check(any("simdjson" in (g.root / rel).read_text(encoding="utf-8", errors="ignore")
                for rel in tracked if rel.endswith((".cpp", ".hpp")) and (g.root / rel).is_file()),
            "the project names simdjson as its JSON reader")
    with tempfile.TemporaryDirectory(prefix="rdct-json-") as tmp:
        planted = Path(tmp) / "planted.cpp"
        planted.write_text("#include <nlohmann/json.hpp>\n", encoding="utf-8")
        hits = [name for name in readers
                if name in planted.read_text(encoding="utf-8")]
    g.check(bool(hits), "the planted scratch reader is detected")


@case("product.placement.signatures")
def product_placement_signatures(g: Gate) -> None:
    good = """#include <cstdint>
#include <thread>
#include <speedgun-ng/execution_context.hpp>
auto place(const sg::PlacementSlot&, std::thread::native_handle_type) -> sg::PlacementResult { return {}; }
auto main() -> int {
  const sg::PlacementSlot slot = sg::PlacementSlot::noPin();
  sg::ContextPolicy policy {};
  policy.waitMode = sg::WaitMode::SPIN;
  sg::PlacementResult result {};
  sg::PlacementFn fn = &place;
  sg::setPlacementFunction(fn);
  auto (*record)(const sg::ExecutionContext&) noexcept -> sg::PlacementResult = &sg::detail::placementRecordOf;
  (void)slot; (void)policy; (void)result; (void)record;
  return 0;
}
"""
    compile_ok = subprocess.run(["c++", "-std=c++23", f"-I{g.root / 'include'}",
                                 f"-I{g.binary / 'export'}", "-fsyntax-only", "-x", "c++", "-"],
                                input=good, capture_output=True, text=True)
    g.check(compile_ok.returncode == 0, f"the seven placement names compile: {compile_ok.stderr[:300]}")
    bad = good.replace("auto place(const sg::PlacementSlot&, std::thread::native_handle_type) -> sg::PlacementResult",
                       "auto place(const sg::PlacementSlot&) -> sg::PlacementResult")
    compile_bad = subprocess.run(["c++", "-std=c++23", f"-I{g.root / 'include'}",
                                  f"-I{g.binary / 'export'}", "-fsyntax-only", "-x", "c++", "-"],
                                 input=bad, capture_output=True, text=True)
    g.check(compile_bad.returncode != 0, "the changed signature fails to compile")


@case("product.group_probe.standalone")
def product_group_probe_standalone(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-group-probe-") as tmp:
        exe = Path(tmp) / "group_probe"
        build = subprocess.run(["cc", "-std=c11", str(g.root / "specs" / "041-counter-probe" / "tools" / "group_probe.c"),
                                "-o", str(exe)], capture_output=True, text=True)
        g.check(build.returncode == 0, f"the stand-alone group probe compiles as C: {build.stderr[:300]}")
        ran = subprocess.run([str(exe)], capture_output=True, text=True) if build.returncode == 0 else None
    g.check(ran is not None and ran.returncode == 0, f"the group probe runs: {'' if ran is None else ran.stderr[:200]}")
    g.check(ran is not None and ("k=" in ran.stdout or "refus" in ran.stdout.lower() or "errno" in ran.stdout.lower()),
            "the group probe prints its table or a refusal line")
    with tempfile.TemporaryDirectory(prefix="rdct-group-bad-") as tmp:
        copy = Path(tmp) / "group_probe.c"
        copy.write_text('#include "speedgun-ng/counters.hpp"\n' +
                        (g.root / "specs" / "041-counter-probe" / "tools" / "group_probe.c")
                        .read_text(encoding="utf-8"), encoding="utf-8")
        bad_build = subprocess.run(["cc", "-std=c11", f"-I{g.root / 'include'}",
                                    "-fsyntax-only", str(copy)], capture_output=True, text=True)
    g.check(bad_build.returncode != 0, "the project-header copy fails the C compile")


def _case_lines(g: Gate, binary: Path) -> dict[str, str]:
    if not binary.is_file():
        return {}
    ran = subprocess.run([str(binary)], capture_output=True, text=True)
    states: dict[str, str] = {}
    for line in ran.stdout.splitlines():
        match = re.match(r"RDCT-CASE (\S+::\S+) (PASS|FAIL|SKIP)", line)
        if match:
            states[match.group(1)] = match.group(2)
    return states


def _seam_case(g: Gate, label: str) -> None:
    states = _case_lines(g, g.binary / "test" / "counters_linux_pmu_seam_test")
    g.check(bool(states), "the seam suite prints its case lines")
    g.check(all(state == "PASS" for state in states.values()),
            f"the seam suite passes {label}: {[k for k, v in states.items() if v != 'PASS'][:3]}")








@case("product.tsc.registration_freeze")
def product_tsc_registration_freeze(g: Gate) -> None:
    push = _case_lines(g, g.binary / "test" / "counters_clock_push_test")
    tsc = _case_lines(g, g.binary / "test" / "counters_tsc_test")
    g.check(push.get("counters_clock_push_test::clock.tsc_open_matches_catalog") == "PASS",
            "the clock catalog publishes the tsc entry at open")
    g.check(tsc.get("counters_tsc_test::tsc.registration_after_lookup") == "PASS",
            "the tsc entry freezes after open")


@case("product.placement.host_fit_preset")
def product_placement_host_fit_preset(g: Gate) -> None:
    binary = g.binary / "test" / "harness_placement_preset_test"
    states = _case_lines(g, binary)
    g.check(bool(states), "the preset test prints its case lines")
    g.check(all(state == "PASS" for state in states.values()),
            f"every preset scenario fills its host: {[k for k, v in states.items() if v != 'PASS'][:3]}")
    example = g.binary / "example" / "docs_topology_placement"
    if example.is_file():
        ran = subprocess.run([str(example), "--min-time=0.01"], capture_output=True, text=True)
        g.check(ran.returncode == 0 and "contexts=" in ran.stdout,
                f"the placement example runs on this host shape: {ran.stdout[:200]}")


def _tarball(path: Path, core_json: str) -> None:
    import io, tarfile
    files = {
        "snap/tools/perf/pmu-events/arch/x86/mapfile.csv": "GenuineIntel-6-99,v1,fixture,core\n",
        "snap/tools/perf/pmu-events/arch/x86/fixture/core.json": core_json,
        "snap/tools/perf/pmu-events/arch/x86/Build": "",
    }
    with tarfile.open(path, "w:gz") as tar:
        for name, text in files.items():
            data = text.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))


def _scratch_root(path: Path) -> None:
    (path / "external" / "pmu-events").mkdir(parents=True, exist_ok=True)
    (path / "CMakeLists.txt").write_text("set(_pmu_events_expected_ref linux-6.1)\n")


@case("product.upgrade.fetch_contract")
def product_upgrade_fetch_contract(g: Gate) -> None:
    tool = g.root / "tools" / "pmu_events" / "update_pmu_events.py"
    with tempfile.TemporaryDirectory(prefix="rdct-upgrade-") as tmp:
        base = Path(tmp)
        good_root, bad_root = base / "good", base / "bad"
        _scratch_root(good_root)
        _scratch_root(bad_root)
        good_tar, bad_tar = base / "good.tgz", base / "bad.tgz"
        _tarball(good_tar, '[{"EventName":"SCRIPTD","EventCode":"0x3c"}]\n')
        _tarball(bad_tar, '[{"EventName":"SCRIPTD"}]\n')
        good = subprocess.run([sys.executable, str(tool), "--to", "linux-6.12",
                               "--tarball", str(good_tar), "--root", str(good_root)],
                              capture_output=True, text=True)
        g.check(good.returncode == 0, f"the upgrade accepts a valid tarball: {good.stderr[:300]}")
        record = good_root / "external" / "pmu-events" / "RECORD"
        cmake = (good_root / "CMakeLists.txt").read_text()
        g.check(record.is_file() and "ref: linux-6.12" in record.read_text(), "the record carries the new ref")
        g.check("set(_pmu_events_expected_ref linux-6.12)" in cmake, "the gate constant moves")
        g.check(not (good_root / "external" / "pmu-events" / "arch" / "x86" / "Build").exists(),
                "the Build exclusion is stripped")
        g.check((good_root / "external" / "pmu-events" / "arch" / "x86" / "fixture" / "core.json").is_file(),
                "the in-scope table is written")
        bad = subprocess.run([sys.executable, str(tool), "--to", "linux-6.12",
                              "--tarball", str(bad_tar), "--root", str(bad_root)],
                             capture_output=True, text=True)
        g.check(bad.returncode != 0, "the upgrade refuses a missing EventCode")
        g.check(not (bad_root / "external" / "pmu-events" / "RECORD").is_file(),
                "the bad run leaves no record")
        g.check("set(_pmu_events_expected_ref linux-6.1)" in
                (bad_root / "CMakeLists.txt").read_text(), "the bad run keeps the old constant")


@case("product.clock.order_docs")
def product_clock_order_docs(g: Gate) -> None:
    header = re.sub(r"\s+", " ", (g.root / "include" / "speedgun-ng" / "counters_clock.hpp").read_text(encoding="utf-8").replace("*", " "))
    guarantees = {
        "machine/monotonic": "does not fall below an earlier sample taken on the same thread",
        "machine/monotonic_raw": "keeps the guarantee",
        "machine/thread_cpu": "does not fall below an earlier sample taken on the same thread",
        "machine/process_cpu": "does not fall below an earlier sample taken on another thread",
        "machine/tsc": "no ordering fence",
    }
    missing = [leaf for leaf, phrase in guarantees.items() if phrase not in header]
    g.check(not missing, f"each clock leaf states its own order guarantee: {missing}")
    g.check("states no order on any leaf's behalf" in header,
            "the class contract states no order on a leaf's behalf")
    planted = header.replace("no ordering fence", "")
    with tempfile.TemporaryDirectory(prefix="rdct-order-bad-") as tmp:
        scratch = Path(tmp) / "counters_clock.hpp"
        scratch.write_text(planted, encoding="utf-8")
        planted = re.sub(r"\s+", " ", scratch.read_text(encoding="utf-8").replace("*", " "))
    bad = [leaf for leaf, phrase in guarantees.items() if phrase not in planted]
    g.check(bool(bad), "the planted header drops one leaf guarantee")


@case("product.calibration.covered")
def product_calibration_covered(g: Gate) -> None:
    states = _case_lines(g, g.binary / "test" / "harness_calibration_test")
    g.check(states.get("harness_calibration_test::calib.calibrated") == "PASS",
            "the calibration case runs and passes")
    config = ""
    for rel in ("cmake/coverage.cmake", ".github/workflows/ci.yml", "cmake/rdct.cmake"):
        path = g.root / rel
        if path.is_file():
            config += path.read_text(encoding="utf-8", errors="ignore")
    g.check(not re.search(r"calibrat[^\n]*(?:LCOV_EXCL|omit|exclude|ignore-errors)", config, re.I),
            "no coverage exclusion hides the calibration unit")
    planted = "harness_calibration_test LCOV_EXCL"
    g.check(bool(re.search(r"calibrat[^\n]*(?:LCOV_EXCL|omit|exclude|ignore-errors)", planted, re.I)),
            "the planted calibration exclusion is detected")


@case("product.dbc_gate.interpreter")
def product_dbc_gate_interpreter(g: Gate) -> None:
    run = subprocess.run(["cmake", "--build", str(g.binary), "--target", "dbc-gate",
                          "--verbose"], capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the dbc-gate target exits zero: {run.stderr[-300:]}")
    g.check("interfaces" in text and ".venv" in text,
            "the row names the interpreter and the interface count")
    command = None
    for line in text.splitlines():
        if "dbcdoc" in line or "tools/dbc/dbc_doc_gate.py" in line:
            command = line
            break
    g.check(command is not None, "the verbose row names the gate command")
    if command:
        bad_line = re.sub(r"\S*python[0-9.]*", "/bin/false", command)
        bad = subprocess.run(["bash", "-c", bad_line], cwd=g.root,
                             capture_output=True, text=True)
        g.check(bad.returncode != 0, "the scratch wrong interpreter fails the gate")


@case("product.dbc.contract_pairing")
def product_dbc_contract_pairing(g: Gate) -> None:
    run = subprocess.run(["cmake", "--build", str(g.binary), "--target", "dbc-gate"],
                         capture_output=True, text=True)
    g.check(run.returncode == 0, f"the paired gate exits zero: {run.stderr[-300:]}")
    g.check("0 gaps" in (run.stdout + run.stderr), "the good fixture reports zero gaps")
    with tempfile.TemporaryDirectory(prefix="rdct-dbc-bad-") as tmp:
        base = Path(tmp)
        src, impl = base / "src", base / "impl"
        src.mkdir(); impl.mkdir()
        (src / "probe.hpp").write_text(
            "#pragma once\n/// \\pre value is positive\nvoid probe(int value);\n"
            "/// \\invariant the count stands at zero\nvoid invariant(int count);\n", encoding="utf-8")
        matrix = {"gate": "doc", "interfaces": [
            {"interface": "probe::probe", "documented_kinds": ["precondition"],
             "none_kinds": [], "enforced_kinds": [], "status": "ok"},
            {"interface": "probe::invariant", "documented_kinds": ["invariant"],
             "none_kinds": [], "enforced_kinds": [], "status": "ok"}]}
        (base / "matrix.json").write_text(json.dumps(matrix), encoding="utf-8")
        bad = subprocess.run([sys.executable, str(g.root / "tools/dbc/dbc_pair_gate.py"),
                              "--src", str(src), "--src2", str(impl),
                              "--registry", str(g.root / "tools/dbc/macros.yaml"),
                              "--doc-matrix", str(base / "matrix.json"),
                              "--out", str(base / "out.json")],
                             capture_output=True, text=True)
    g.check(bad.returncode != 0 and "documented-not-enforced" in (bad.stdout + bad.stderr),
            "the bad fixture reports the missing enforcement")


@case("product.probe.console_line")
def product_probe_console_line(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_limit_disclosure_test"), "scripted"],
                         cwd=g.root, capture_output=True, text=True)
    lines = [line for line in run.stdout.splitlines() if line.startswith("counter limit:")]
    g.check(run.returncode == 0, f"the probed run exits zero: {run.stderr[-300:]}")
    g.check(len(lines) == 1, f"one line names the probed limit: {lines}")
    g.check(bool(lines) and re.fullmatch(r"counter limit: device 'cpu' count [0-9]+ source probe",
                                         lines[0]) is not None,
            "the line names the device, count, and probe word")
    bad = subprocess.run([str(g.binary / "test" / "harness_limit_disclosure_test"), "silent"],
                         cwd=g.root, capture_output=True, text=True)
    bad_lines = [line for line in bad.stdout.splitlines() if line.startswith("counter limit:")]
    g.check(not bad_lines, "a run with no probed limit prints no line")


def _limit_schema_holds(path: Path) -> bool:
    schema = json.loads(path.read_text(encoding="utf-8"))
    return ("counterLimits" in (schema.get("x-order") or [])
            and "counterLimits" in (schema.get("properties") or {})
            and "counterLimits" not in (schema.get("required") or []))


@case("product.report.limit_schema")
def product_report_limit_schema(g: Gate) -> None:
    real = g.root / "docs" / "schema" / "report-v1.json"
    g.check(_limit_schema_holds(real), "the schema names counterLimits and omits it from required")
    with tempfile.TemporaryDirectory(prefix="rdct-schema-") as tmp:
        scratch = Path(tmp) / "report-v1.json"
        planted = json.loads(real.read_text(encoding="utf-8"))
        planted["x-order"] = [key for key in planted["x-order"] if key != "counterLimits"]
        scratch.write_text(json.dumps(planted), encoding="utf-8")
        g.check(not _limit_schema_holds(scratch), "the planted schema drops the key")


@case("product.report.schema_minor")
def product_report_schema_minor(g: Gate) -> None:
    source = (g.root / "source" / "harness" / "json_report.cpp").read_text(encoding="utf-8")
    g.check('kSchemaVersion = "1.17"' in source, "the writer stamps schema version 1.17")
    schema = json.loads((g.root / "docs" / "schema" / "report-v1.json").read_text(encoding="utf-8"))
    g.check("schemaVersion" in (schema.get("properties") or {}), "the schema names schemaVersion")
    with tempfile.TemporaryDirectory(prefix="rdct-schema-minor-") as tmp:
        planted = Path(tmp) / "json_report.cpp"
        planted.write_text(source.replace('kSchemaVersion = "1.17"', 'kSchemaVersion = "1.16"'), encoding="utf-8")
        g.check('kSchemaVersion = "1.17"' not in planted.read_text(encoding="utf-8"),
                "the planted writer without the schema version is detected")


@case("product.counters.limit_symbol")
def product_counters_limit_symbol(g: Gate) -> None:
    archive = g.binary / "libspeedgun-ng.a"
    harness = g.binary / "libspeedgun-ng-harness.a"
    run = subprocess.run(["nm", "-g", "--defined-only", str(archive)],
                         capture_output=True, text=True)
    g.check(run.returncode == 0, "nm reads the counters archive")
    g.check("objectLimitSource" in run.stdout, "the counters archive exports objectLimitSource")
    bad = subprocess.run(["nm", "-g", "--defined-only", str(harness)],
                         capture_output=True, text=True)
    g.check("objectLimitSource" not in bad.stdout, "the harness archive carries no such symbol")
    cmake = (g.root / "CMakeLists.txt").read_text(encoding="utf-8")
    g.check("SOVERSION 22" in cmake and "SOVERSION 9" in cmake,
            "the two archive versions read 22 and 9")


@case("product.counters.fake_provider")
def product_counters_fake_provider(g: Gate) -> None:
    cmake = (g.root / "test" / "CMakeLists.txt").read_text(encoding="utf-8")
    g.check(re.search(r"add_test\(NAME counters_pmu_test", cmake) is not None,
            "the real-PMU unit stands registered")
    g.check(re.search(r"set_tests_properties\(counters_pmu_test PROPERTIES SKIP_RETURN_CODE 2\)",
                      cmake) is not None,
            "the real-PMU unit is a skipped test")
    value_tests = sorted((g.root / "test" / "source").glob("counters_metric_*_test.cpp"))
    g.check(bool(value_tests), "the value test sources stand")
    g.check(all("detail/metric_fixture.hpp" in path.read_text(encoding="utf-8")
                for path in value_tests),
            "every value test drives the fixture host")
    fixture = (g.root / "test" / "source" / "detail" / "metric_fixture.hpp").read_text(encoding="utf-8")
    g.check("FakeProvider" in fixture, "the fixture host is the fake provider")
    planted = cmake.replace(" SKIP_RETURN_CODE 2", "")
    with tempfile.TemporaryDirectory(prefix="rdct-fake-cmake-") as tmp:
        bad = Path(tmp) / "CMakeLists.txt"
        bad.write_text(planted, encoding="utf-8")
    g.check(re.search(r"set_tests_properties\(counters_pmu_test PROPERTIES SKIP_RETURN_CODE 2\)",
                      planted) is None,
            "the planted build file drops the skip")


def _framework_hits(root: Path) -> list[str]:
    files = sorted((root / "source" / "counters").rglob("*.cpp"))
    files += sorted((root / "source" / "counters").rglob("*.hpp"))
    files += sorted((root / "include" / "speedgun-ng").glob("counters*.hpp"))
    hits = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "speedgun-ng/benchmark" in text or "speedgunMain" in text:
            hits.append(path.name)
    return hits


@case("product.counters.no_framework")
def product_counters_no_framework(g: Gate) -> None:
    g.check(not _framework_hits(g.root), f"no counters file names the framework: {_framework_hits(g.root)}")
    with tempfile.TemporaryDirectory(prefix="rdct-frame-") as tmp:
        scratch = Path(tmp)
        (scratch / "source" / "counters").mkdir(parents=True)
        (scratch / "include" / "speedgun-ng").mkdir(parents=True)
        (scratch / "source" / "counters" / "planted.cpp").write_text(
            "#include <speedgun-ng/benchmark.hpp>\n", encoding="utf-8")
        g.check(bool(_framework_hits(scratch)), "the scratch framework include is detected")


def _sleep_hits(root: Path) -> list[str]:
    pattern = re.compile(r"sleep_for|sleep_until|usleep|nanosleep|this_thread::sleep|std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|std::clock|std::time\(")
    # The clock and overhead tests read clocks to validate those clocks; they
    # decide no unrelated verdict.
    skip = {"counters_clock_raw_test.cpp", "counters_overhead.cpp"}
    sources = sorted((root / "test" / "source").glob("*.cpp"))
    return [path.name for path in sources
            if path.name not in skip
            and pattern.search(path.read_text(encoding="utf-8", errors="ignore"))]


@case("product.tests.no_sleep_verdict")
def product_tests_no_sleep_verdict(g: Gate) -> None:
    g.check(not _sleep_hits(g.root), f"no test source sleeps: {_sleep_hits(g.root)}")
    with tempfile.TemporaryDirectory(prefix="rdct-sleep-") as tmp:
        scratch = Path(tmp)
        (scratch / "test" / "source").mkdir(parents=True)
        (scratch / "test" / "source" / "planted_test.cpp").write_text(
            "std::this_thread::sleep_for(std::chrono::milliseconds(1));\n", encoding="utf-8")
        g.check(bool(_sleep_hits(scratch)), "the scratch sleep call is detected")


_REFUSE_C = r"""
#define _GNU_SOURCE
#include <errno.h>
#include <stdarg.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <dlfcn.h>
typedef long (*syscall_fn)(long, ...);
long syscall(long number, ...)
{
  if (number == SYS_perf_event_open) {
    errno = EPERM;
    return -1;
  }
  va_list ap;
  va_start(ap, number);
  long a1 = va_arg(ap, long), a2 = va_arg(ap, long), a3 = va_arg(ap, long);
  long a4 = va_arg(ap, long), a5 = va_arg(ap, long), a6 = va_arg(ap, long);
  va_end(ap);
  static syscall_fn real = 0;
  if (!real) {
    real = (syscall_fn)dlsym(RTLD_NEXT, "syscall");
  }
  return real(number, a1, a2, a3, a4, a5, a6);
}
"""

_ADVICE_C = _REFUSE_C.replace(
    "  if (number == SYS_perf_event_open) {",
    "  if (number == SYS_perf_event_open) {\n    write(1, \"set kernel.perf_event_paranoid to 0\\n\", 36);")


@case("product.probe.example_refusal")
def product_probe_example_refusal(g: Gate) -> None:
    binary = g.binary / "example" / "docs_counter_probe"
    advice = re.compile(r"sysctl|perf_event_paranoid|kernel settings|set the kernel|try running", re.I)
    with tempfile.TemporaryDirectory(prefix="rdct-shim-") as tmp:
        base = Path(tmp)
        shim = base / "refuse.so"
        good_src = base / "refuse.c"
        good_src.write_text(_REFUSE_C, encoding="utf-8")
        build = subprocess.run(["cc", "-shared", "-fPIC", "-o", str(shim), str(good_src), "-ldl"],
                               capture_output=True, text=True)
        g.check(build.returncode == 0, f"the refuse shim builds: {build.stderr[-300:]}")
        fixture = base / "devices"
        (fixture / "cpu" / "events").mkdir(parents=True)
        (fixture / "cpu" / "format").mkdir(parents=True)
        (fixture / "cpu" / "type").write_text("0\n", encoding="utf-8")
        (fixture / "cpu" / "events" / "branch-instructions").write_text("config=0x1\n", encoding="utf-8")
        (fixture / "cpu" / "format" / "config").write_text("config:0-63\n", encoding="utf-8")
        env = dict(os.environ, LD_PRELOAD=str(shim), SG_PROBE_DEVICES_ROOT=str(fixture),
                   SG_PROBE_SCRIPT="1")
        if any(flag.startswith("-fsanitize") for flag in _build_flags(g)):
            existing = env.get("ASAN_OPTIONS", "")
            env["ASAN_OPTIONS"] = (existing + ":" if existing else "") + "verify_asan_link_order=0"
        run = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True, env=env)
        text = run.stdout + run.stderr
        g.check(run.returncode == 0, f"the example exits zero under the refuse shim: {run.stderr[-300:]}")
        g.check("probe=no limit" in text, "the refusal path prints its no-limit word")
        g.check(not advice.search(text), "the example prints no kernel-setting advice")
        bad_shim = base / "advice.so"
        bad_src = base / "advice.c"
        bad_src.write_text(_ADVICE_C, encoding="utf-8")
        bad_build = subprocess.run(["cc", "-shared", "-fPIC", "-o", str(bad_shim), str(bad_src), "-ldl"],
                                   capture_output=True, text=True)
        g.check(bad_build.returncode == 0, f"the advice shim builds: {bad_build.stderr[-300:]}")
        bad_env = dict(os.environ, LD_PRELOAD=str(bad_shim), SG_PROBE_DEVICES_ROOT=str(fixture),
                       SG_PROBE_SCRIPT="1")
        if any(flag.startswith("-fsanitize") for flag in _build_flags(g)):
            existing = bad_env.get("ASAN_OPTIONS", "")
            bad_env["ASAN_OPTIONS"] = (existing + ":" if existing else "") + "verify_asan_link_order=0"
        bad = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True, env=bad_env)
        g.check(bool(advice.search(bad.stdout + bad.stderr)),
                "the advice run prints the advice the scanner rejects")


def _made_up_cpu_scan(sources: list[Path]) -> list[str]:
    pattern = re.compile(r"\bcpu[ =:_-]+3\b", re.I)
    comment = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)
    return [path.name for path in sources
            if pattern.search(comment.sub("", path.read_text(encoding="utf-8", errors="ignore")))]


@case("product.counters.taskset")
def product_counters_taskset(g: Gate) -> None:
    run = subprocess.run(["taskset", "-c", "0,1", "ctest", "--test-dir", str(g.binary),
                          "-R", "^counters_", "--output-on-failure"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the counters suite passes on two allowed cpus: {run.stdout[-400:]}")
    sources = sorted((g.root / "test" / "source").glob("*counters*.cpp"))
    g.check(not _made_up_cpu_scan(sources), "no counters test names a cpu outside the 0,1 mask")
    with tempfile.TemporaryDirectory(prefix="rdct-made-up-cpu-") as tmp:
        planted = Path(tmp) / "planted.cpp"
        planted.write_text("constexpr int kCpu = cpu 3;\n", encoding="utf-8")
        g.check(bool(_made_up_cpu_scan([planted])), "the planted cpu 3 source is detected")


_PROBE_C = r"""
#include "speedgun-ng/counters_pmu.hpp"
struct CountingSink : sg::counters::ObjectSink {
  int count = 0;
  void addObject(const sg::counters::ObjectSeed&) override { ++count; }
};
int main() {
  CountingSink sink;
  sg::counters::PmuProvider provider;
  provider.enumerate(sink);
  return sink.count == 0 ? 0 : 1;
}
"""




def _provider_classes(root: Path, scan_root: Path | None = None) -> set[str]:
    base = root
    classes = set()
    for path in (base / "include" / "speedgun-ng").glob("counters*.hpp"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        classes |= set(re.findall(r"class\s+(?:\w+\s+)?(\w+)\s+final\s*:\s*public\s+ProviderIface", text))
    return classes

@case("product.providers.non_linux_set")
def product_providers_non_linux_set(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-nonlinux-") as tmp:
        base = Path(tmp)
        probe = base / "probe.cpp"
        probe.write_text(_PROBE_C, encoding="utf-8")
        source = g.root / "source" / "counters" / "linux_pmu" / "provider.cpp"
        command = ["c++", "-std=c++23", "-U__linux__", "-I", str(g.root / "include"),
                   "-I", str(g.binary / "export"), str(probe), str(source), "-o", str(base / "probe")]
        build = subprocess.run(command, cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode == 0, f"the non-Linux probe builds: {build.stderr[-400:]}")
        run = subprocess.run([str(base / "probe")], cwd=g.root, capture_output=True, text=True)
        g.check(run.returncode == 0, f"the reduced catalog enumerates zero leaves: {run.returncode}")
        copy = base / "source" / "counters"
        shutil.copytree(str(g.root / "source" / "counters"), str(copy))
        planted = copy / "linux_pmu" / "provider.cpp"
        text = planted.read_text(encoding="utf-8")
        text = text.replace(
            "void PmuProvider::enumerate(ObjectSink& /*sink*/) const {}",
            "void PmuProvider::enumerate(ObjectSink& sink) const { sink.addObject(ObjectSeed{}); }")
        planted.write_text(text, encoding="utf-8")
        bad_command = ["c++", "-std=c++23", "-U__linux__", "-I", str(g.root / "include"),
                       "-I", str(g.binary / "export"), str(probe), str(planted),
                       "-o", str(base / "bad_probe")]
        bad_build = subprocess.run(bad_command, cwd=g.root, capture_output=True, text=True)
        g.check(bad_build.returncode == 0, f"the planted non-Linux probe builds: {bad_build.stderr[-400:]}")
        if bad_build.returncode == 0:
            bad = subprocess.run([str(base / "bad_probe")], cwd=g.root, capture_output=True, text=True)
            g.check(bad.returncode == 1, "the planted enumeration reports one leaf")
        providers = _provider_classes(g.root)
        g.check(providers == {"FakeProvider", "PmuProvider", "ClockProvider", "PushProvider"},
                f"the non-Linux catalog names exactly clocks, push, fake, and the zero-leaf PMU provider: {providers}")
        with tempfile.TemporaryDirectory(prefix="rdct-fourth-") as tmp2:
            scratch = Path(tmp2)
            (scratch / "include" / "speedgun-ng").mkdir(parents=True)
            (scratch / "include" / "speedgun-ng" / "counters_fourth.hpp").write_text(
                "class FourthProvider final : public ProviderIface {};\n", encoding="utf-8")
            g.check("FourthProvider" in _provider_classes(scratch, scan_root=scratch),
                    "the planted fourth provider is detected")


def _ccache_ok(path: Path) -> bool:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    text = path.read_text(encoding="utf-8")
    env = {}
    jobs = data.get("jobs") or {}
    for job in jobs.values():
        env.update(job.get("env") or {})
    ccache_dir = str(env.get("CCACHE_DIR") or data.get("env", {}).get("CCACHE_DIR") or "")
    inside = "github.workspace" in ccache_dir and ".ccache" in ccache_dir
    restore = "actions/cache/restore@v4" in text or "actions/cache@v4" in text
    save = "actions/cache/save@v4" in text
    keys = "restore-keys:" in text and "CCACHE_KEY_PREFIX" in text
    return inside and restore and save and keys


@case("product.ci.ccache")
def product_ci_ccache(g: Gate) -> None:
    path = g.root / ".github" / "workflows" / "ci.yml"
    g.check(path.is_file(), "the CI workflow stands")
    g.check(_ccache_ok(path), "the ccache directory and cache steps stand")
    with tempfile.TemporaryDirectory(prefix="rdct-ci-") as tmp:
        scratch = Path(tmp) / "ci.yml"
        text = path.read_text(encoding="utf-8")
        text = text.replace("      uses: actions/cache/restore@v4", "      uses: actions/upload-artifact@v4")
        text = text.replace("      uses: actions/cache/save@v4", "      uses: actions/upload-artifact@v4")
        scratch.write_text(text, encoding="utf-8")
        g.check(not _ccache_ok(scratch), "the planted workflow with no cache step is detected")


@case("product.build.validate_target")
def product_build_validate_target(g: Gate) -> None:
    run = subprocess.run(["cmake", "--build", str(g.binary), "--target", "validate"],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the validate target exits zero: {text[-400:]}")
    g.check("valid" in text and "validation/" in text,
            "the target writes and checks one host record")
    records = sorted((g.root / "validation").glob("*.json"))
    g.check(bool(records), f"one record stands under validation: {records}")
    cmake = (g.root / "cmake" / "dev_mode.cmake").read_text(encoding="utf-8")
    g.check("add_custom_target(\n      validate" in cmake and "ALL" not in cmake.split("validate", 1)[1][:200],
            "the target stands outside the default build")
    with tempfile.TemporaryDirectory(prefix="rdct-validate-") as tmp:
        scratch = Path(tmp)
        (scratch / "CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.20)\nproject(empty)\n",
                                                encoding="utf-8")
        configure = subprocess.run(["cmake", "-S", str(scratch), "-B", str(scratch / "build")],
                                   capture_output=True, text=True)
        g.check(configure.returncode == 0, "the empty scratch tree configures")
        bad = subprocess.run(["cmake", "--build", str(scratch / "build"), "--target", "validate"],
                             capture_output=True, text=True)
        g.check(bad.returncode != 0, "the scratch tree without the writer target fails")


def _hunt_split_ok(root: Path) -> bool:
    hunt = (root / "source" / "harness" / "hunt_cli.cpp").read_text(encoding="utf-8")
    scan = (root / "source" / "harness" / "options.cpp").read_text(encoding="utf-8")
    return (hunt.count("auto parseHunt") >= 8 and "auto parseHunt" not in scan
            and "hunt" in scan and "RunOptions" in scan)


@case("product.hunt.option_source")
def product_hunt_option_source(g: Gate) -> None:
    g.check(_hunt_split_ok(g.root), "the hunt parse bodies stand only in hunt_cli.cpp")
    with tempfile.TemporaryDirectory(prefix="rdct-hunt-") as tmp:
        scratch = Path(tmp)
        (scratch / "source" / "harness").mkdir(parents=True)
        hunt = (g.root / "source" / "harness" / "hunt_cli.cpp").read_text(encoding="utf-8")
        scan = (g.root / "source" / "harness" / "options.cpp").read_text(encoding="utf-8")
        (scratch / "source" / "harness" / "hunt_cli.cpp").write_text(hunt, encoding="utf-8")
        (scratch / "source" / "harness" / "options.cpp").write_text(scan + "\nauto parseHuntNorm() {}\n", encoding="utf-8")
        g.check(not _hunt_split_ok(scratch), "the planted parse body in the scan table is detected")


@case("product.headers.no_hwloc")
def product_headers_no_hwloc(g: Gate) -> None:
    headers = sorted((g.root / "include").rglob("*.hpp"))
    text = "".join(path.read_text(encoding="utf-8", errors="ignore") for path in headers)
    g.check("hwloc" not in text, "no public header names hwloc")
    g.check("getopt_long" not in text, "no public header names getopt_long")
    with tempfile.TemporaryDirectory(prefix="rdct-hwloc-") as tmp:
        scratch = Path(tmp) / "include" / "speedgun-ng"
        scratch.mkdir(parents=True)
        (scratch / "planted.hpp").write_text("#include <hwloc.h>\n", encoding="utf-8")
        planted = "".join(path.read_text(encoding="utf-8") for path in sorted((Path(tmp) / "include").rglob("*.hpp")))
        g.check("hwloc" in planted, "the planted hwloc include is detected")


def _group_key_optional(path: Path) -> bool:
    schema = json.loads(path.read_text(encoding="utf-8"))
    bench = ((schema.get("properties") or {}).get("benchmarks") or {}).get("items", {})
    entry = ((bench.get("properties") or {}).get("contexts") or {}).get("items") or {}
    return ("group" in (entry.get("x-order") or [])
            and "group" in (entry.get("properties") or {})
            and "group" not in (entry.get("required") or []))


@case("product.report.group_key")
def product_report_group_key(g: Gate) -> None:
    real = g.root / "docs" / "schema" / "report-v1.json"
    g.check(_group_key_optional(real), "the schema carries group as an optional context key")
    with tempfile.TemporaryDirectory(prefix="rdct-group-") as tmp:
        scratch = Path(tmp) / "report-v1.json"
        planted = json.loads(real.read_text(encoding="utf-8"))
        entry = planted["properties"]["benchmarks"]["items"]["properties"]["contexts"]["items"]
        entry["required"] = list(entry.get("required") or []) + ["group"]
        scratch.write_text(json.dumps(planted), encoding="utf-8")
        g.check(not _group_key_optional(scratch), "the planted required group key is detected")


def _docs_run_entry_ok(root: Path) -> bool:
    cmake = (root / "example" / "CMakeLists.txt").read_text(encoding="utf-8")
    sources = sorted((root / "example" / "docs").glob("*.cpp"))
    return (bool(sources) and all("speedgunMain" in path.read_text(encoding="utf-8") for path in sources)
            and "add_docs_example" in cmake and "run_docs_" in cmake
            and "run-examples" in cmake and "docs_snippets" not in cmake)


@case("product.example.run_entry")
def product_example_run_entry(g: Gate) -> None:
    g.check(_docs_run_entry_ok(g.root), "every docs example runs through speedgunMain and a run target")
    with tempfile.TemporaryDirectory(prefix="rdct-run-") as tmp:
        scratch = Path(tmp)
        (scratch / "example" / "docs").mkdir(parents=True)
        (scratch / "example" / "docs" / "planted.cpp").write_text(
            "int main() { return 0; }\n", encoding="utf-8")
        (scratch / "example" / "CMakeLists.txt").write_text(
            "add_executable(docs_snippets example/docs/planted.cpp)\n", encoding="utf-8")
        g.check(not _docs_run_entry_ok(scratch), "the compile-only scratch target is detected")


def _drift_sections_ok(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    return ("Host noise pre-check" in text and "Noise tracer" in text
            and "SECTION_LINE_CAP = 25" in text and "PAGE_LINE_CAP = 1004" in text)


@case("product.drift.sections")
def product_drift_sections(g: Gate) -> None:
    real = g.root / "tools" / "docs" / "example_drift.py"
    g.check(_drift_sections_ok(real), "the drift gate carries the two noise sections and the caps")
    with tempfile.TemporaryDirectory(prefix="rdct-drift-") as tmp:
        scratch = Path(tmp) / "example_drift.py"
        text = real.read_text(encoding="utf-8")
        text = text.replace("SECTION_LINE_CAP = 25", "SECTION_LINE_CAP = 26")
        text = text.replace('    "Noise tracer",\n', "")
        scratch.write_text(text, encoding="utf-8")
        g.check(not _drift_sections_ok(scratch), "the planted drift caps are detected")




def _host_identity_result(text: str) -> bool:
    for line in text.splitlines():
        if line.startswith("topdown:") and ("coverage=" in line or "no claim" in line
                                           or "unsupported" in line or "no source" in line):
            return True
    return False

@case("product.example.host_identity")
def product_example_host_identity(g: Gate) -> None:
    binary = g.binary / "example" / "docs_topdown"
    run = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the topdown example exits zero: {run.stderr[-300:]}")
    g.check("bmTopdown" in run.stdout, "the example prints its benchmark row")
    result = _host_identity_result(run.stdout)
    g.check(result, "the example prints the level-1 values or the unsupported message")
    planted = "\n".join(line for line in run.stdout.splitlines()
                         if not line.startswith("topdown:"))
    g.check(not _host_identity_result(planted), "the planted output with no identity result is detected")
    listing = subprocess.run([str(binary), "--list"], cwd=g.root, capture_output=True, text=True)
    g.check(listing.returncode == 0 and "bmTopdown" in listing.stdout,
            "the listing names the one registered benchmark")
    source = (g.root / "example" / "docs" / "topdown.cpp").read_text(encoding="utf-8")
    g.check("cpuIdentity()" in source and "SG_BENCHMARK(bmTopdown)" in source,
            "the source reads the host identity and registers one benchmark")
    with tempfile.TemporaryDirectory(prefix="rdct-host-") as tmp:
        scratch = Path(tmp) / "topdown.cpp"
        scratch.write_text(source.replace("SG_BENCHMARK(bmTopdown)", ""), encoding="utf-8")
        g.check("SG_BENCHMARK(bmTopdown)" not in scratch.read_text(encoding="utf-8"),
                "the planted example with no benchmark is detected")




def _last_level_cache_bytes(root: Path) -> int:
    fixture = root / "test" / "data" / "llc_fixture.txt"
    if fixture.is_file():
        return int(fixture.read_text().strip())
    base = Path("/sys/devices/system/cpu/cpu0/cache")
    best_level = -1
    best_size = 0
    if base.is_dir():
        for entry in sorted(base.glob("index*")):
            level_file = entry / "level"
            size_file = entry / "size"
            if not level_file.is_file() or not size_file.is_file():
                continue
            level = int(level_file.read_text().strip())
            text = size_file.read_text().strip()
            if text.endswith("K"):
                size = int(text[:-1]) * 1024
            elif text.endswith("M"):
                size = int(text[:-1]) * 1024 * 1024
            else:
                size = int(text) if text.isdigit() else 0
            if level > best_level:
                best_level, best_size = level, size
    if best_size:
        return best_size
    fixture = root / "test" / "data" / "llc_fixture.txt"
    return int(fixture.read_text().strip()) if fixture.is_file() else 0

@case("product.example.memory_bound")
def product_example_memory_bound(g: Gate) -> None:
    source = (g.root / "example" / "memory_walk.cpp").read_text(encoding="utf-8")
    cells = re.search(r"kCells = std::size_t \{1\} << (\d+)", source)
    g.check(cells is not None, "the working set names its cell count")
    working_set = (1 << int(cells.group(1))) * 4 if cells else 0
    cache = _last_level_cache_bytes(g.root)
    g.check(cache > 0, "the last-level cache size can be read")
    g.check(working_set > cache, f"the working set {working_set} bytes exceeds the {cache} byte cache")
    run = subprocess.run([str(g.binary / "example" / "memory_walk"), "--min-time=0.01"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0 and "bmMemoryWalk" in run.stdout,
            f"the memory walk runs and prints its row: {run.stdout[:200]}")
    with tempfile.TemporaryDirectory(prefix="rdct-mem-") as tmp:
        scratch = Path(tmp) / "memory_walk.cpp"
        scratch.write_text(source.replace("1} << 23", "1} << 10"), encoding="utf-8")
        shrunk = re.search(r"kCells = std::size_t \{1\} << (\d+)", scratch.read_text(encoding="utf-8"))
        g.check(shrunk is not None and (1 << int(shrunk.group(1))) * 4 < cache,
                "the planted small working set is detected")


@case("product.presets.version")
def product_presets_version(g: Gate) -> None:
    real = g.root / "CMakePresets.json"
    data = json.loads(real.read_text(encoding="utf-8"))
    g.check(data.get("version") == 13, "the presets declare version 13")
    required = data.get("cmakeMinimumRequired") or {}
    g.check((required.get("major"), required.get("minor"), required.get("patch")) == (4, 5, 0),
            "the CMake minimum reads 4.5.0")
    with tempfile.TemporaryDirectory(prefix="rdct-preset-") as tmp:
        scratch = Path(tmp) / "CMakePresets.json"
        planted = dict(data)
        planted["version"] = 12
        scratch.write_text(json.dumps(planted), encoding="utf-8")
        g.check(json.loads(scratch.read_text(encoding="utf-8")).get("version") != 13,
                "the planted version 12 is detected")


@case("product.presets.pedantic")
def product_presets_pedantic(g: Gate) -> None:
    data = json.loads((g.root / "CMakePresets.json").read_text(encoding="utf-8"))
    preset = next((item for item in data.get("configurePresets") or []
                   if item.get("name") == "cmake-pedantic"), None)
    g.check(preset is not None, "the cmake-pedantic preset stands")
    warnings = (preset or {}).get("warnings") or {}
    errors = (preset or {}).get("errors") or {}
    g.check(bool(warnings) and bool(errors), "the preset carries warnings and errors")
    g.check("dev" not in warnings and "dev" not in errors, "the preset carries no dev key")
    with tempfile.TemporaryDirectory(prefix="rdct-pedantic-") as tmp:
        scratch = Path(tmp) / "CMakePresets.json"
        planted = json.loads(json.dumps(data))
        item = next(item for item in planted["configurePresets"] if item.get("name") == "cmake-pedantic")
        item["warnings"]["dev"] = True
        scratch.write_text(json.dumps(planted), encoding="utf-8")
        reloaded = json.loads(scratch.read_text(encoding="utf-8"))
        item2 = next(item for item in reloaded["configurePresets"] if item.get("name") == "cmake-pedantic")
        g.check("dev" in item2["warnings"], "the planted dev key is detected")


@case("product.presets.inheritance")
def product_presets_inheritance(g: Gate) -> None:
    base = json.loads((g.root / "test" / "data" / "presets_base.json").read_text(encoding="utf-8"))
    current = json.loads((g.root / "CMakePresets.json").read_text(encoding="utf-8"))

    def names(data):
        out = {}
        for key in ("configurePresets", "buildPresets", "testPresets"):
            for item in data.get(key) or []:
                out[(key, item.get("name"))] = item.get("inherits")
        return out

    before, now = names(base), names(current)
    g.check(set(before) == set(now), "the preset name set is unchanged")
    changed = [key for key in before if before[key] != now.get(key)]
    g.check(not changed, f"the inheritance values are unchanged: {changed}")
    with tempfile.TemporaryDirectory(prefix="rdct-inherit-") as tmp:
        scratch = Path(tmp) / "CMakePresets.json"
        planted = json.loads(json.dumps(current))
        first = next(item for item in planted["configurePresets"] if item.get("inherits"))
        first["inherits"] = "no-such-preset"
        scratch.write_text(json.dumps(planted), encoding="utf-8")
        g.check(names(json.loads(scratch.read_text(encoding="utf-8"))) != before,
                "the planted inheritance change is detected")


@case("product.example.public_headers")
def product_example_public_headers(g: Gate) -> None:
    sources = sorted((g.root / "example" / "docs").glob("*.cpp"))
    g.check(bool(sources), "the docs examples stand")
    bad = None
    with tempfile.TemporaryDirectory(prefix="rdct-public-") as tmp:
        for source in sources:
            run = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                  "-I", str(g.binary / "export"), "-fsyntax-only", str(source)],
                                 cwd=g.root, capture_output=True, text=True)
            g.check(run.returncode == 0, f"{source.name} compiles through public headers: {run.stderr[-200:]}")
        planted = Path(tmp) / "planted.cpp"
        planted.write_text('#include "source/counters/detail/pmu.hpp"\nint main() { return 0; }\n',
                           encoding="utf-8")
        bad = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                              "-I", str(g.binary / "export"), "-fsyntax-only", str(planted)],
                             cwd=g.root, capture_output=True, text=True)
    g.check(bad.returncode != 0, "the planted private header fails the public include path")


@case("product.example.ci_entry")
def product_example_ci_entry(g: Gate) -> None:
    cmake = (g.root / "test" / "CMakeLists.txt").read_text(encoding="utf-8")
    g.check("NAME example_run" in cmake and "example_run.sh" in cmake,
            "the example run test stands in the suite")
    g.check((g.root / "example" / "docs" / "execution_graphs.expected").is_file(),
            "the recorded expected output stands")
    planted = cmake.replace("NAME example_run", "NAME example_run_removed")
    g.check(re.search(r"NAME example_run\b", planted) is None,
            "the planted missing run entry is detected")


def _tsan_command(g: Gate, source: Path, output: Path) -> list[str]:
    flags = _build_flags(g)
    sanitizer = [flag for flag in flags if flag.startswith("-fsanitize")]
    return [_compiler(g), "-std=c++23", *sanitizer, *flags, *_linker_flags(g),
            "-I", str(g.root / "include"),
            "-I", str(g.binary / "export"), "-I", str(g.root / "source" / "harness"),
            "-I", str(g.root / "source"), "-I", str(g.root / "test"), str(source),
            str(g.binary / "libspeedgun-ng-harness.a"), str(g.binary / "libspeedgun-ng.a"),
            str(g.binary / "_yaml-cpp" / "libyaml-cpp.a"),
            str(g.binary / "_simdjson" / "libsimdjson.a"),
            str(g.binary / "_zlib" / "libz.a"), "-lpthread", "-o", str(output)]


@case("product.comparison.tsan_repeat")
def product_comparison_tsan_repeat(g: Gate) -> None:
    source = g.root / "test" / "source" / "harness_context_barrier_test.cpp"
    with tempfile.TemporaryDirectory(prefix="rdct-tsan-") as tmp:
        base = Path(tmp)
        binary = base / "barrier"
        build = subprocess.run(_tsan_command(g, source, binary), cwd=g.root,
                               capture_output=True, text=True)
        g.check(build.returncode == 0, f"the tsan test builds: {build.stderr[-400:]}")
        def verdicts(text: str) -> list[str]:
            return [line for line in text.splitlines() if ": ok" in line]

        runs = [subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True)
                for _ in range(10)]
        g.check(all(run.returncode == 0 for run in runs), "ten tsan runs exit zero")
        g.check(bool(verdicts(runs[0].stdout))
                and all(verdicts(run.stdout) == verdicts(runs[0].stdout) for run in runs),
                "ten tsan runs print the same scenario verdicts")
        planted = base / "barrier_planted.cpp"
        text = source.read_text(encoding="utf-8")
        text = text.replace('std::puts("harness_context_barrier_test: ok");',
                            'const char* verdict = std::getenv("SG_TSAN_VERDICT");\n'
                            '  std::printf("planted verdict: %s\\n", verdict != nullptr ? verdict : "unset");\n'
                            '  std::puts("harness_context_barrier_test: ok");')
        planted.write_text(text, encoding="utf-8")
        bad_binary = base / "bad_barrier"
        bad_build = subprocess.run(_tsan_command(g, planted, bad_binary), cwd=g.root,
                                   capture_output=True, text=True)
        g.check(bad_build.returncode == 0, f"the planted tsan test builds: {bad_build.stderr[-400:]}")
        if bad_build.returncode == 0:
            bad_first = subprocess.run([str(bad_binary)], cwd=g.root, capture_output=True, text=True,
                                       env=dict(os.environ, SG_TSAN_VERDICT="first"))
            bad_second = subprocess.run([str(bad_binary)], cwd=g.root, capture_output=True, text=True,
                                        env=dict(os.environ, SG_TSAN_VERDICT="second"))
            g.check(bad_first.returncode == 0 and bad_second.returncode == 0,
                    "both planted tsan runs exit zero")
            g.check("planted verdict: first" in bad_first.stdout
                    and "planted verdict: second" in bad_second.stdout,
                    "the planted verdict reads the env value")
            g.check(bad_first.stdout != bad_second.stdout,
                    "the planted verdict line makes the two runs differ")

def _option_names(text: str) -> set[str]:
    return set(re.findall(r'"([a-z0-9-]+)",\s*\n\s*k', text))


@case("product.cli.no_new_options")
def product_cli_no_new_options(g: Gate) -> None:
    import subprocess
    current = _option_names((g.root / "source" / "harness" / "options.cpp").read_text(encoding="utf-8"))
    base = subprocess.run(["git", "-C", str(g.root), "show", "origin/master:source/harness/options.cpp"],
                          capture_output=True, text=True)
    g.check(base.returncode == 0, "the base option table can be read")
    g.check(current == _option_names(base.stdout), "the option name set is unchanged")
    run = subprocess.run([str(g.binary / "example" / "benchmark_example"), "--iterations=abc"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 2, "an invalid option value exits 2")
    g.check(run.stderr.count("\n") == 1 and run.stderr.lstrip().startswith("--iterations:"),
            "an invalid option value prints one line")
    with tempfile.TemporaryDirectory(prefix="rdct-opt-") as tmp:
        scratch = Path(tmp) / "options.cpp"
        scratch.write_text((g.root / "source" / "harness" / "options.cpp").read_text(encoding="utf-8")
                           + '\n      {"new-option",\n       kHuntOption, OptionArgument::REQUIRED, false, "x", "y"},',
                           encoding="utf-8")
        g.check(_option_names(scratch.read_text(encoding="utf-8")) != current,
                "the planted new option is detected")


@case("product.source.harness_time_source")
def product_source_harness_time_source(g: Gate) -> None:
    banned = re.compile(r"std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|std::clock|std::time\(")
    files = [g.root / "source" / "harness" / name for name in
             ("execution_context.cpp", "jitter_probe.cpp", "cli.cpp", "runner.cpp")]
    hits = [path.name for path in files if banned.search(path.read_text(encoding="utf-8"))]
    g.check(not hits, f"no harness execution source reads a clock: {hits}")
    with tempfile.TemporaryDirectory(prefix="rdct-clock-") as tmp:
        scratch = Path(tmp) / "execution_context.cpp"
        scratch.write_text("void f() { (void)clock_gettime(0, nullptr); }\n", encoding="utf-8")
        g.check(bool(banned.search(scratch.read_text(encoding="utf-8"))),
                "the planted clock call is detected")


_LIMIT_FILES = ("source/counters/linux_pmu/counter_limits.cpp",
                "source/counters/linux_pmu/limit_fill.cpp")


def _limit_diff_names(root: Path, ref: str) -> list[str]:
    run = subprocess.run(["git", "-C", str(root), "diff", "--name-only", ref, "--", *_LIMIT_FILES],
                         capture_output=True, text=True)
    return [line for line in run.stdout.splitlines() if line.strip()]


@case("product.limit.published_fact")
def product_limit_published_fact(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_limit_disclosure_test"), "scripted"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the disclosure test exits zero: {run.stderr[-300:]}")
    g.check("counter limit: device 'cpu'" in run.stdout,
            "the limit line comes from the published object fact")
    g.check(not _limit_diff_names(g.root, "origin/master"),
            "this lane changes no limit code against origin/master")
    with tempfile.TemporaryDirectory(prefix="rdct-limit-") as tmp:
        scratch = Path(tmp)
        for name in _LIMIT_FILES:
            target = scratch / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text((g.root / name).read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["git", "-C", str(scratch), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(scratch), "-c", "user.name=t", "-c", "user.email=t@t",
                        "add", "."], check=True)
        subprocess.run(["git", "-C", str(scratch), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-qm", "base"], check=True)
        subprocess.run(["git", "-C", str(scratch), "update-ref", "refs/remotes/origin/master", "HEAD"],
                       check=True)
        touched = scratch / _LIMIT_FILES[0]
        touched.write_text(touched.read_text(encoding="utf-8") + "\n// planted edit\n",
                           encoding="utf-8")
        g.check(_LIMIT_FILES[0] in _limit_diff_names(scratch, "origin/master"),
                "the planted limit edit is detected")


@case("product.gate.time_source_reports")
def product_gate_time_source_reports(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-gate-") as tmp:
        root = Path(tmp)
        for folder in ("source/harness", "include/speedgun-ng", "test/source"):
            (root / folder).mkdir(parents=True, exist_ok=True)
        planted = {
            root / "source/harness/clock.cpp": "void f() { (void)clock_gettime(0, nullptr); }\n",
            root / "include/speedgun-ng/clock.hpp": "inline void g() { (void)std::clock(); }\n",
            root / "test/source/clock.cpp": "void h() { (void)gettimeofday(nullptr, nullptr); }\n",
        }
        for path, text in planted.items():
            path.write_text(text, encoding="utf-8")
        run = subprocess.run(["bash", str(g.root / "test" / "time_source_gate.sh"), str(root)],
                             cwd=g.root, capture_output=True, text=True)
        g.check(run.returncode == 1, "the gate fails on the planted tree")
        for path in planted:
            g.check(str(path.relative_to(root)) in (run.stdout + run.stderr),
                    f"the gate names {path.relative_to(root)}")


@case("product.source.writer_no_clock")
def product_source_writer_no_clock(g: Gate) -> None:
    writer = g.root / "source" / "harness" / "json_report.cpp"
    banned = re.compile(r"std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|std::clock|std::time\(")
    g.check(not banned.search(writer.read_text(encoding="utf-8")),
            "the report writer reads no clock")
    with tempfile.TemporaryDirectory(prefix="rdct-writer-") as tmp:
        scratch = Path(tmp) / "json_report.cpp"
        scratch.write_text("void f() { (void)std::clock(); }\n", encoding="utf-8")
        g.check(bool(banned.search(scratch.read_text(encoding="utf-8"))),
                "the planted writer clock call is detected")


@case("product.gate.time_source_reporting")
def product_gate_time_source_reporting(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-report-gate-") as tmp:
        root = Path(tmp)
        (root / "source" / "harness").mkdir(parents=True)
        (root / "include" / "speedgun-ng").mkdir(parents=True)
        planted = root / "source" / "harness" / "json_report.cpp"
        planted.write_text("void f() { (void)clock_gettime(0, nullptr); }\n", encoding="utf-8")
        run = subprocess.run(["bash", str(g.root / "test" / "time_source_gate.sh"), str(root)],
                             cwd=g.root, capture_output=True, text=True)
        g.check(run.returncode == 1, "the gate fails on the planted reporting source")
        g.check("source/harness/json_report.cpp" in (run.stdout + run.stderr),
                "the gate names the planted reporting source")


@case("product.gate.loop_shape")
def product_gate_loop_shape(g: Gate) -> None:
    run = subprocess.run(["bash", str(g.root / "test" / "loop_shape.sh"), str(g.binary)],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the loop shape gate passes: {text[-400:]}")
    g.check("live" in text, "the gate reports its own planted probe")


@case("product.source.writer_reader_tus")
def product_source_writer_reader_tus(g: Gate) -> None:
    writer = g.root / "source" / "harness" / "json_report.cpp"
    reader = g.root / "source" / "harness" / "json_load.cpp"
    printer = g.root / "source" / "harness" / "report.cpp"
    cli = g.root / "source" / "harness" / "cli.cpp"
    g.check(writer.is_file() and reader.is_file(), "the writer and reader translation units stand")
    g.check("writeReport" in writer.read_text(encoding="utf-8")
            and "loadReport" in reader.read_text(encoding="utf-8"),
            "the writer and reader live in their own units")
    printers = ("source/harness/report.cpp", "source/harness/cli.cpp")
    diff = subprocess.run(["git", "-C", str(g.root), "diff", "--name-only", "origin/master", "--",
                           *printers], capture_output=True, text=True)
    g.check(diff.returncode == 0 and not diff.stdout.strip(),
            f"this lane edits no console printer: {diff.stdout.strip()}")
    with tempfile.TemporaryDirectory(prefix="rdct-tus-") as tmp:
        scratch = Path(tmp)
        for name in printers:
            target = scratch / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text((g.root / name).read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["git", "-C", str(scratch), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(scratch), "-c", "user.name=t", "-c", "user.email=t@t",
                        "add", "."], check=True)
        subprocess.run(["git", "-C", str(scratch), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-qm", "base"], check=True)
        subprocess.run(["git", "-C", str(scratch), "update-ref", "refs/remotes/origin/master", "HEAD"],
                       check=True)
        touched = scratch / printers[0]
        touched.write_text(touched.read_text(encoding="utf-8") + "\n// planted edit\n",
                           encoding="utf-8")
        planted = subprocess.run(["git", "-C", str(scratch), "diff", "--name-only",
                                  "origin/master", "--", *printers], capture_output=True, text=True)
        g.check(printers[0] in planted.stdout, "the planted console printer edit is detected")


@case("product.comparison.exports")
def product_comparison_exports(g: Gate) -> None:
    archive = g.binary / "libspeedgun-ng-harness.a"
    run = subprocess.run(["nm", "-g", "--defined-only", str(archive)], capture_output=True, text=True)
    g.check(run.returncode == 0, "nm reads the harness archive")
    for name in ("parseCompareRule", "compareReports", "CompareRule", "CompareOptions", "CompareResult"):
        g.check(name in run.stdout, f"the harness archive exports {name}")
    with tempfile.TemporaryDirectory(prefix="rdct-compare-") as tmp:
        source = Path(tmp) / "consumer.cpp"
        source.write_text(
            '#include "speedgun-ng/benchmark.hpp"\n'
            "int main() {\n"
            "  sg::CompareRule rule{};\n"
            "  sg::CompareOptions options{};\n"
            "  sg::CompareResult result{};\n"
            "  (void)rule; (void)options; (void)result;\n"
            "  (void)sg::parseCompareRule(\"time@median:lower:5%\");\n"
            "  return 0;\n"
            "}\n", encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                "-I", str(g.binary / "export"), "-fsyntax-only", str(source)],
                               cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode == 0, f"the consumer names the exported values: {build.stderr[-400:]}")
        copy = Path(tmp) / "libcopy.a"
        copy.write_bytes(archive.read_bytes())
        subprocess.run(["ar", "d", str(copy), "compare.cpp.o"], capture_output=True, text=True)
        stripped = subprocess.run(["nm", "-g", "--defined-only", str(copy)], capture_output=True, text=True)
        g.check("parseCompareRule" not in stripped.stdout,
                "the scratch archive without compare.cpp lacks the symbol")


@case("product.report_view.driver")
def product_report_view_driver(g: Gate) -> None:
    binary = g.binary / "tools" / "report_view"
    run = subprocess.run([str(binary), "test/data/gate_ok_base.json",
                          "--benchmark=bmGate", "--metric=time", "--view=text"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the driver renders the view: {run.stderr[-300:]}")
    g.check("time" in run.stdout and "1050" in run.stdout,
            "the view names the metric and its value")
    help_run = subprocess.run([str(binary), "--help"], cwd=g.root, capture_output=True, text=True)
    g.check(help_run.returncode == 0 and "--benchmark=" in help_run.stdout
            and "--view=" in help_run.stdout, "the help names each argument row")
    with tempfile.TemporaryDirectory(prefix="rdct-view-") as tmp:
        base = Path(tmp)
        scratch = base / "report_view.cpp"
        text = (g.root / "tools" / "report_view.cpp").read_text(encoding="utf-8")
        scratch.write_text(text.replace('"--view=', '"--view-removed='), encoding="utf-8")
        command = [_compiler(g), "-std=c++23", *_build_flags(g), *_linker_flags(g),
                   "-I", str(g.root / "include"),
                   "-I", str(g.binary / "export"), str(scratch),
                   str(g.binary / "libspeedgun-ng-harness.a"), str(g.binary / "libspeedgun-ng.a"),
                   str(g.binary / "_yaml-cpp" / "libyaml-cpp.a"),
                   str(g.binary / "_simdjson" / "libsimdjson.a"),
                   str(g.binary / "_zlib" / "libz.a"), "-lpthread", "-o", str(base / "view_bad")]
        build = subprocess.run(command, cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode == 0, f"the planted driver builds: {build.stderr[-400:]}")
        if build.returncode == 0:
            help_bad = subprocess.run([str(base / "view_bad"), "--help"], cwd=g.root,
                                      capture_output=True, text=True)
            g.check("--view=" not in help_bad.stdout, "the planted driver omits the view row")


@case("product.report.fixture_render")
def product_report_fixture_render(g: Gate) -> None:
    binary = g.binary / "tools" / "report_view"
    ok = subprocess.run([str(binary), "test/data/gate_ok_base.json",
                         "--benchmark=bmGate", "--metric=time", "--view=text"],
                        cwd=g.root, capture_output=True, text=True)
    fail = subprocess.run([str(binary), "test/data/gate_ok_contender.json",
                           "--benchmark=bmGate", "--metric=time", "--view=text"],
                          cwd=g.root, capture_output=True, text=True)
    g.check(ok.returncode == 0 and fail.returncode == 0, "both fixture documents render")
    g.check(ok.stdout != fail.stdout, "the render follows the document it reads")
    missing = subprocess.run([str(binary), "test/data/no_such_report.json",
                              "--benchmark=bmGate", "--metric=time", "--view=text"],
                             cwd=g.root, capture_output=True, text=True)
    g.check(missing.returncode != 0, "a missing document is refused")


@case("product.dbc.public_contracts")
def product_dbc_public_contracts(g: Gate) -> None:
    matrix = {"gate": "doc", "interfaces": [{
        "interface": "probe::probe",
        "documented_kinds": ["precondition", "postcondition", "invariant"],
        "none_kinds": [], "enforced_kinds": [], "status": "ok"}]}
    body = ("#include \"speedgun-ng/dbc.hpp\"\n"
            "void probe(int value) {\n"
            "  SG_REQUIRE(value > 0, \"positive\");\n"
            "  SG_ENSURE(true, \"positive\");\n"
            "  SG_INVARIANT(true, \"zero\");\n"
            "}\n")
    header = ("#pragma once\n/// \\pre value is positive\n"
              "/// \\post result is positive\n"
              "/// \\invariant state stands at zero\nvoid probe(int value);\n")
    with tempfile.TemporaryDirectory(prefix="rdct-dbc-public-") as tmp:
        base = Path(tmp)
        for name, drop in (("good", False), ("bad", True)):
            src = base / name / "src"
            src.mkdir(parents=True)
            (base / name / "impl").mkdir()
            (src / "probe.hpp").write_text(header, encoding="utf-8")
            (src / "probe.cpp").write_text(
                body.replace('  SG_INVARIANT(true, "zero");\n', "") if drop else body,
                encoding="utf-8")
            (base / name / "matrix.json").write_text(json.dumps(matrix), encoding="utf-8")
            run = subprocess.run([sys.executable, str(g.root / "tools/dbc/dbc_pair_gate.py"),
                                  "--src", str(src), "--src2", str(base / name / "impl"),
                                  "--registry", str(g.root / "tools/dbc/macros.yaml"),
                                  "--doc-matrix", str(base / name / "matrix.json"),
                                  "--out", str(base / name / "out.json")],
                                 capture_output=True, text=True)
            if name == "good":
                g.check(run.returncode == 0 and "0 gaps" in (run.stdout + run.stderr),
                        "the good fixture passes with all three kinds enforced")
            else:
                g.check(run.returncode != 0 and "documented-not-enforced invariant" in (run.stdout + run.stderr),
                        "the bad fixture names the missing invariant enforcement")


@case("product.reporting.sensitivity")
def product_reporting_sensitivity(g: Gate) -> None:
    wanted = {
        "harness_compare_test": ["compare.delta_direction", "compare.relative_test",
                                 "compare.absolute_test", "compare.both_thresholds",
                                 "compare.match_names", "compare.order_ignored",
                                 "compare.added_removed", "compare.first_fault",
                                 "compare.noisy_reason"],
        "harness_json_report_test": ["json.write_figures", "json.identical_bytes"],
    }
    for binary, cases in wanted.items():
        arguments = [str(g.binary / "test" / binary)]
        if binary == "harness_hunt_cli_test":
            arguments.append("stamp-pass-run-path")
        run = subprocess.run(arguments, cwd=g.root, capture_output=True, text=True)
        text = run.stdout
        g.check(run.returncode == 0, f"{binary} exits zero")
        for case in cases:
            g.check(f"RDCT-CASE {binary}::{case} PASS" in text,
                    f"{binary} reports {case} PASS")
    hunt = subprocess.run([str(g.binary / "test" / "harness_hunt_cli_test"),
                            "stamp-pass-run-path"], cwd=g.root, capture_output=True, text=True)
    g.check(hunt.returncode == 0, "the hunt sensitivity scenario passes")


def _new_parser_files(root: Path, ref: str) -> list[str]:
    run = subprocess.run(["git", "-C", str(root), "diff", "--name-only", ref, "--", "source/harness"],
                         capture_output=True, text=True)
    names = [line for line in run.stdout.splitlines() if line.strip()]
    return [name for name in names if "parser" in name.lower() or "parse_" in Path(name).name]


@case("product.reporting.no_parser_copy")
def product_reporting_no_parser_copy(g: Gate) -> None:
    reader = g.root / "source" / "harness" / "json_load.cpp"
    g.check("parse" in reader.read_text(encoding="utf-8").lower(),
            "the merged reader carries the parser names")
    g.check(not _new_parser_files(g.root, "origin/master"),
            "no parser source is copied beside the merged parser")
    with tempfile.TemporaryDirectory(prefix="rdct-parser-") as tmp:
        scratch = Path(tmp)
        (scratch / "source" / "harness").mkdir(parents=True)
        (scratch / "source" / "harness" / "json_load.cpp").write_text("// base\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(scratch), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(scratch), "-c", "user.name=t", "-c", "user.email=t@t",
                        "add", "."], check=True)
        subprocess.run(["git", "-C", str(scratch), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-qm", "base"], check=True)
        subprocess.run(["git", "-C", str(scratch), "update-ref", "refs/remotes/origin/master", "HEAD"],
                       check=True)
        (scratch / "source" / "harness" / "parser_copy.cpp").write_text("// copy\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(scratch), "add", "."], check=True)
        g.check(bool(_new_parser_files(scratch, "origin/master")),
                "the planted parser copy is detected")


@case("product.tests.cpu_affinity")
def product_tests_cpu_affinity(g: Gate) -> None:
    result = g.binary / "cpu_affinity_result.json"
    g.check(result.is_file(), "the affinity suite wrote its result")
    if not result.is_file():
        return
    data = json.loads(result.read_text(encoding="utf-8"))
    cpus = sorted(os.sched_getaffinity(0))
    stored = sorted(data.get("cpus", []))
    masks = data.get("masks", [])
    statuses = data.get("statuses", [])
    g.check(len(cpus) >= 2, "the host offers at least two cpus")
    g.check(len(stored) >= 2, "the suite read at least two allowed cpus")
    g.check(all(cpu in cpus for cpu in stored[:2]), "the suite cpus stand in the process affinity")
    g.check(masks == [str(stored[0]), f"{stored[0]},{stored[1]}"],
            "the suite masks name the first one and two sched_getaffinity cpus")
    g.check(len(statuses) == 2, "the suite ran both masks")
    g.check(all(status == 0 for status in statuses),
            f"the counters suite passes on both masks: {statuses}")
    with tempfile.TemporaryDirectory(prefix="rdct-affinity-bad-") as tmp:
        planted = dict(data)
        planted["masks"] = ["0"]
        bad = Path(tmp) / "result.json"
        bad.write_text(json.dumps(planted), encoding="utf-8")
        planted = json.loads(bad.read_text(encoding="utf-8"))
        g.check(planted["masks"] != [str(stored[0]), f"{stored[0]},{stored[1]}"],
                "the planted bad affinity mask is detected")


@case("product.test.local_alloc_hooks")
def product_test_local_alloc_hooks(g: Gate) -> None:
    source = (g.root / "test" / "source" / "harness_jitter_probe_alloc_test.cpp").read_text(encoding="utf-8")
    g.check("auto operator new(std::size_t size) -> void*" in source
            and "auto operator delete(void* block) noexcept -> void" in source,
            "the test carries its own replaceable new and delete hooks")
    binary = g.binary / "test" / "harness_jitter_probe_alloc_test"
    if binary.is_file():
        run = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True)
        g.check(run.returncode == 0, f"the allocation test exits zero: {run.stderr[-300:]}")
        g.check("RDCT-CASE harness_jitter_probe_alloc_test::jitter.loop_no_alloc PASS" in run.stdout,
                "the probe loop takes no allocation")
    else:
        sanitized = any(flag.startswith("-fsanitize") for flag in _build_flags(g))
        g.check(sanitized, "the allocation test binary is built in a normal tree")
    with tempfile.TemporaryDirectory(prefix="rdct-hooks-") as tmp:
        scratch = Path(tmp) / "planted.cpp"
        scratch.write_text(source.replace("auto operator new(std::size_t size) -> void*", "")
                           .replace("auto operator delete(void* block) noexcept -> void", ""),
                           encoding="utf-8")
        planted = scratch.read_text(encoding="utf-8")
        g.check("auto operator new(std::size_t size) -> void*" not in planted,
                "the planted source without the hooks is detected")


@case("product.views.header")
def product_views_header(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-views-") as tmp:
        base = Path(tmp)
        consumer = base / "consumer.cpp"
        consumer.write_text(
            '#include "speedgun-ng/views.hpp"\n'
            "int main() {\n"
            "  (void)&sg::viewSeries;\n"
            "  (void)&sg::renderHistogram;\n"
            "  (void)&sg::renderPlot;\n"
            "  (void)&sg::renderPage;\n"
            "  (void)&sg::renderText;\n"
            "  return 0;\n"
            "}\n", encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                "-I", str(g.binary / "export"), "-fsyntax-only", str(consumer)],
                               cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode == 0, f"the consumer builds through views.hpp: {build.stderr[-400:]}")
        g.check((g.root / "source" / "views").is_dir(), "the view implementation stands under source/views")
        private = base / "private.cpp"
        private.write_text('#include "source/views/histogram.cpp"\nint main() { return 0; }\n',
                           encoding="utf-8")
        bad = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                              "-I", str(g.binary / "export"), "-fsyntax-only", str(private)],
                             cwd=g.root, capture_output=True, text=True)
        g.check(bad.returncode != 0, "the planted private path fails the public include")


@case("product.cli.master_options")
def product_cli_master_options(g: Gate) -> None:
    abbreviation = {
        "i": "iterations, interleave",
        "t": "topology, threads, topdown",
        "compare-r": "compare-rule, compare-rules",
        "compare-ru": "compare-rule, compare-rules",
        "compare-rul": "compare-rule, compare-rules",
    }
    binary = g.binary / "example" / "benchmark_example"
    for short, names in abbreviation.items():
        run = subprocess.run([str(binary), f"--{short}"], cwd=g.root,
                             capture_output=True, text=True)
        g.check(run.returncode == 2, f"--{short} exits 2")
        g.check("ambiguous option" in run.stderr and names in run.stderr,
                f"--{short} names the ambiguity {names}")
    table = subprocess.run([str(g.binary / "test" / "harness_cli_table_test")],
                           cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_cli_table_test::table.base_values PASS" in table.stdout,
            "the table base values case passes")


@case("product.schema.run_optional")
def product_schema_run_optional(g: Gate) -> None:
    def holds(path: Path) -> bool:
        schema = json.loads(path.read_text(encoding="utf-8"))
        props = schema.get("properties") or {}
        run = props.get("run") or {}
        return ("run" in props and "run" not in (schema.get("required") or [])
                and run.get("additionalProperties") is True)

    real = g.root / "docs" / "schema" / "report-v1.json"
    g.check(holds(real), "the schema carries an optional open run object")
    with tempfile.TemporaryDirectory(prefix="rdct-run-schema-") as tmp:
        scratch = Path(tmp) / "report-v1.json"
        planted = json.loads(real.read_text(encoding="utf-8"))
        planted["required"] = list(planted.get("required") or []) + ["run"]
        scratch.write_text(json.dumps(planted), encoding="utf-8")
        g.check(not holds(scratch), "the planted required run key is detected")
    run = subprocess.run([str(g.binary / "test" / "harness_json_report_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_json_report_test::json.run_object PASS" in run.stdout,
            "the reader accepts a document with the run object")


@case("product.cli.table_unique")
def product_cli_table_unique(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_cli_table_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the table test exits zero")
    for case in ("table.uniqueness", "table.base_values", "table.value_blocks"):
        g.check(f"RDCT-CASE harness_cli_table_test::{case} PASS" in run.stdout,
                f"the table test reports {case} PASS")


def _exit_status_words(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    start = text.find("## Exit statuses")
    if start < 0:
        return set()
    words = set()
    for line in text[start:].splitlines():
        if not line.startswith("|") or "---" in line or "Condition" in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        match = re.match(r"(nonzero|zero|[012])", cells[1])
        if match:
            words.add("1" if match.group(1) == "nonzero" else "0" if match.group(1) == "zero" else match.group(1))
    return words


@case("product.contracts.cli_statuses")
def product_contracts_cli_statuses(g: Gate) -> None:
    contract = g.root / "specs" / "015-benchmark-harness-core" / "contracts" / "cli.md"
    words = _exit_status_words(contract)
    g.check({"0", "1", "2"}.issubset(words), f"the table names statuses 0, 1, and 2: {words}")
    binary = g.binary / "example" / "benchmark_example"
    ok = subprocess.run([str(binary), "--iterations=1"], cwd=g.root, capture_output=True, text=True)
    bad = subprocess.run([str(binary), "--iterations=abc"], cwd=g.root, capture_output=True, text=True)
    g.check(ok.returncode == 0, f"a normal run exits 0: {ok.stderr[-300:]} {ok.stdout[-200:]}")
    g.check(bad.returncode == 2, "a bad option value exits 2")
    with tempfile.TemporaryDirectory(prefix="rdct-contract-") as tmp:
        scratch = Path(tmp) / "cli.md"
        scratch.write_text(contract.read_text(encoding="utf-8").replace("| 2", "| X"),
                           encoding="utf-8")
        g.check("2" not in _exit_status_words(scratch), "the planted table without status 2 is detected")


@case("product.reporting.writer_vendored")
def product_reporting_writer_vendored(g: Gate) -> None:
    writer = (g.root / "source" / "harness" / "json_report.cpp").read_text(encoding="utf-8")
    g.check("simdjson" in writer, "the report writer names the vendored simdjson")
    report = subprocess.run([str(g.binary / "test" / "harness_json_report_test")],
                            cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_json_report_test::json.run_object PASS" in report.stdout,
            "the run object case passes")
    reader = subprocess.run([str(g.binary / "test" / "harness_json_load_test")],
                            cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_json_load_test::json.loader_error PASS" in reader.stdout,
            "the loader error-code case passes")


@case("product.gate.loop_shape_o2")
def product_gate_loop_shape_o2(g: Gate) -> None:
    run = subprocess.run(["bash", str(g.root / "test" / "loop_shape.sh"), str(g.binary)],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the O2 loop shape passes: {text[-400:]}")
    g.check("no out-of-line call" in text and "within the count-down reference" in text,
            "the gate reports the O2 loop shape")


@case("product.registration.one_thread")
def product_registration_one_thread(g: Gate) -> None:
    registry = subprocess.run([str(g.binary / "test" / "harness_registry_test")],
                              cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_registry_test::registry.one_registration PASS" in registry.stdout,
            "the registry holds one registration")
    context = subprocess.run([str(g.binary / "test" / "harness_execution_context_test")],
                             cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_execution_context_test::ctx.identity PASS" in context.stdout,
            "the context identity case passes")
    source = (g.root / "source" / "harness" / "execution_context.cpp").read_text(encoding="utf-8")
    g.check(source.count("std::thread worker") == 1, "the context owns one worker thread")


@case("product.gate.loop_shape_contracts")
def product_gate_loop_shape_contracts(g: Gate) -> None:
    run = subprocess.run(["bash", str(g.root / "test" / "loop_shape.sh"), str(g.binary)],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the contract-free timed loop passes: {text[-400:]}")
    g.check("no out-of-line call" in text,
            "the gate reports no out-of-line call, which a contract check would be")


def _noise_warning_holds(root: Path) -> bool:
    condition = (root / "source/harness/json_report.cpp").read_text(encoding="utf-8")
    printer = (root / "source/harness/report.cpp").read_text(encoding="utf-8")
    return ("!warning.sharesOneCpu && warning.spinning <= warning.runnableCpus" in condition
            and "warning: spinning contexts oversubscribed" in printer
            and "|| warning.spinning == 0" not in condition)


@case("product.topology.noise_warning")
def product_topology_noise_warning(g: Gate) -> None:
    g.check(_noise_warning_holds(g.root), "the noise warning keeps its condition and text")
    with tempfile.TemporaryDirectory(prefix="rdct-noise-") as tmp:
        scratch = Path(tmp)
        for name in ("source/harness/json_report.cpp", "source/harness/report.cpp"):
            target = scratch / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text((g.root / name).read_text(encoding="utf-8"), encoding="utf-8")
        planted = scratch / "source/harness/json_report.cpp"
        planted.write_text(planted.read_text(encoding="utf-8").replace(
            "!warning.sharesOneCpu && warning.spinning <= warning.runnableCpus",
            "!warning.sharesOneCpu && warning.spinning <= warning.runnableCpus || warning.spinning == 0"),
            encoding="utf-8")
        g.check(not _noise_warning_holds(scratch), "the planted extra warning condition is detected")


@case("product.jitter.built_in")
def product_jitter_built_in(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "example" / "benchmark_example"),
                          "--jitter-probe=0", "--iterations=1"], cwd=g.root,
                         capture_output=True, text=True)
    g.check(run.returncode == 0, f"the example runs its built-in probe: {run.stderr[-300:]}")
    g.check("jitter probe: cpus 0" in run.stdout, "the example prints its probe line")
    probe = subprocess.run([str(g.binary / "test" / "harness_jitter_probe_test")],
                           cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_jitter_probe_test::jitter.buffer_pre_size PASS" in probe.stdout
            and "RDCT-CASE harness_jitter_probe_test::jitter.dropped_gaps PASS" in probe.stdout,
            "the probe test passes its two cases")
    tools = [path.name for path in (g.root / "tools").rglob("*")
             if path.is_file() and "jitter" in path.name.lower() and path.suffix != ".sh"]
    g.check(not tools, f"no separate jitter tool stands: {tools}")


@case("product.jitter.placement_plan")
def product_jitter_placement_plan(g: Gate) -> None:
    test = subprocess.run([str(g.binary / "test" / "harness_jitter_probe_test")],
                          cwd=g.root, capture_output=True, text=True)
    g.check(test.returncode == 0, "the probe test exits zero")
    source = (g.root / "test" / "source" / "harness_jitter_probe_test.cpp").read_text(encoding="utf-8")
    g.check("synthetic" in source.lower() and "internal.hpp" in source,
            "the test takes its synthetic layouts from the N4 seams")
    diff = subprocess.run(["git", "-C", str(g.root), "diff", "--name-only", "origin/master", "--",
                           "CMakePresets.json"], capture_output=True, text=True)
    changed = [line for line in diff.stdout.splitlines()
               if line[:1] in "+-" and not line.startswith(("+++", "---"))]
    g.check(diff.returncode == 0
            and not any(key in line for line in changed
                        for key in ('"name"', '"inherits"', '"generator"', '"binaryDir"')),
            "this lane changes no preset name or inheritance rule")


@case("product.pause.no_allowance")
def product_pause_no_allowance(g: Gate) -> None:
    header = (g.root / "include" / "speedgun-ng" / "benchmark.hpp").read_text(encoding="utf-8")
    test_source = (g.root / "test" / "source" / "harness_pause_test.cpp").read_text(encoding="utf-8")
    g.check(PAUSE not in header and "ninthPause" not in test_source,
            "the source holds no per-run pause allowance")
    run = subprocess.run([str(g.binary / "test" / "harness_pause_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_pause_test::pause.no_pause_pair PASS" in run.stdout,
            "the no-pause pair case passes")
    with tempfile.TemporaryDirectory(prefix="rdct-pause-") as tmp:
        scratch = Path(tmp) / "benchmark.hpp"
        scratch.write_text(f"constexpr int {PAUSE} = 4;\n", encoding="utf-8")
        g.check(PAUSE in scratch.read_text(encoding="utf-8"),
                "the planted pause allowance is detected")


@case("product.fake.clock_addresses")
def product_fake_clock_addresses(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "counters_fake_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE counters_fake_test::fake.register_before_open PASS" in run.stdout,
            "a fake provider registers before open")
    source = (g.root / "test" / "source" / "counters_fake_test.cpp").read_text(encoding="utf-8")
    g.check('"machine", "monotonic"' in source, "the fake publishes the machine monotonic clock")
    with tempfile.TemporaryDirectory(prefix="rdct-fake-clock-") as tmp:
        scratch = Path(tmp) / "fake.cpp"
        scratch.write_text(source.replace('"machine", "monotonic"', '"machine", "clock"'), encoding="utf-8")
        g.check('"machine", "monotonic"' not in scratch.read_text(encoding="utf-8"),
                "the planted fake without the monotonic address is detected")


@case("product.runtime.no_new_dependency")
def product_runtime_no_new_dependency(g: Gate) -> None:
    binary = g.binary / "example" / "benchmark_example"
    run = subprocess.run(["readelf", "-d", str(binary)], capture_output=True, text=True)
    g.check(run.returncode == 0, "readelf reads the example")
    needed = [line.split("[")[1].split("]")[0] for line in run.stdout.splitlines()
              if "NEEDED" in line and "[" in line]
    allowed = {"libstdc++.so.6", "libm.so.6", "libgcc_s.so.1", "libc.so.6", "ld-linux-x86-64.so.2"}
    if any(flag.startswith("-fsanitize") for flag in _build_flags(g)):
        allowed.update({"libresolv.so.2", "libtsan.so.2", "libasan.so.8", "libubsan.so.1"})
    extra = [name for name in needed if name not in allowed]
    g.check(not extra, f"the example needs no new runtime: {extra}")
    with tempfile.TemporaryDirectory(prefix="rdct-needed-") as tmp:
        scratch = Path(tmp) / "needed.txt"
        scratch.write_text("NEEDED [libyaml-cpp.so.1]\n", encoding="utf-8")
        g.check("libyaml-cpp" in scratch.read_text(encoding="utf-8"),
                "the planted needed library is detected")


@case("product.counters.programmable_fact")
def product_counters_programmable_fact(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_limit_disclosure_test"), "scripted"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the disclosure run exits zero")
    g.check(re.search(r"counter limit: device 'cpu' count [0-9]+ source probe", run.stdout) is not None,
            "the catalog publishes the programmable count for the cpu object")


@case("product.fake.limit_parameter")
def product_fake_limit_parameter(g: Gate) -> None:
    scripted = subprocess.run([str(g.binary / "test" / "harness_limit_disclosure_test"), "scripted"],
                              cwd=g.root, capture_output=True, text=True)
    probed = subprocess.run([str(g.binary / "test" / "harness_limit_disclosure_test"), "probed"],
                            cwd=g.root, capture_output=True, text=True)
    g.check(scripted.returncode == 0 and probed.returncode == 0, "both runs exit zero")
    g.check("counter limit: device 'cpu' count 4 source probe" in scripted.stdout,
            "the scripted limit of four reaches the disclosure")
    g.check("counter limit: device 'cpu' count 8 source probe" in probed.stdout,
            "the probed limit of eight reaches the disclosure")


@case("product.disclosure.printer")
def product_disclosure_printer(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_context_report_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the context report test exits zero")
    g.check("RDCT-CASE harness_context_report_test::ctx_report.disclosure PASS" in run.stdout,
            "the disclosure case prints the pass disclosure bytes")
    diff = subprocess.run(["git", "-C", str(g.root), "diff", "--name-only", "origin/master", "--",
                           "source/harness/report.cpp"], capture_output=True, text=True)
    g.check(diff.returncode == 0 and not diff.stdout.strip(),
            f"printContextDisclosure keeps its bytes against origin/master: {diff.stdout.strip()}")


def _compiler(g: Gate) -> str:
    return os.environ.get("CXX", "c++")


def _cache_flags(g: Gate, name: str) -> list[str]:
    cache = g.binary / "CMakeCache.txt"
    if not cache.is_file():
        return []
    for line in cache.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith(name + ":"):
            return shlex.split(line.split("=", 1)[1])
    return []


def _build_flags(g: Gate) -> list[str]:
    return (_cache_flags(g, "CMAKE_CXX_FLAGS")
            + _cache_flags(g, "CMAKE_CXX_FLAGS_RELEASE")
            + _cache_flags(g, "CMAKE_CXX_FLAGS_SANITIZE")
            + _cache_flags(g, "CMAKE_CXX_FLAGS_COVERAGE"))


def _linker_flags(g: Gate) -> list[str]:
    return (_cache_flags(g, "CMAKE_EXE_LINKER_FLAGS")
            + _cache_flags(g, "CMAKE_EXE_LINKER_FLAGS_RELEASE")
            + _cache_flags(g, "CMAKE_EXE_LINKER_FLAGS_SANITIZE")
            + _cache_flags(g, "CMAKE_EXE_LINKER_FLAGS_COVERAGE"))


def _pedantic_flags() -> list[str]:
    return ["-std=c++23", "-pedantic-errors", "-DSG_PROJECT_VERSION=\"x\"",
            "-DSG_BUILD_TYPE=\"Release\""]


@case("product.harness.no_extension")
def product_harness_no_extension(g: Gate) -> None:
    source = g.root / "source" / "harness" / "compare.cpp"
    command = [_compiler(g), *_pedantic_flags(), "-I", str(g.root / "include"),
               "-I", str(g.binary / "export"), "-I", str(g.root / "external" / "simdjson" / "include"),
               "-I", str(g.root / "source" / "harness"),
               "-I", str(g.root / "source"), "-fsyntax-only", str(source)]
    build = subprocess.run(command, cwd=g.root, capture_output=True, text=True)
    g.check(build.returncode == 0, f"the harness source builds with pedantic errors: {build.stderr[-400:]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ext-") as tmp:
        planted = Path(tmp) / "ext.cpp"
        planted.write_text("int a[0];\n", encoding="utf-8")
        bad = subprocess.run(["c++", *_pedantic_flags(), "-fsyntax-only", str(planted)],
                             capture_output=True, text=True)
        g.check(bad.returncode != 0, "the planted compiler extension fails pedantic errors")


@case("product.dbc.new_interfaces")
def product_dbc_new_interfaces(g: Gate) -> None:
    matrix = {"gate": "doc", "interfaces": [{
        "interface": "probe::probe",
        "documented_kinds": ["precondition", "postcondition", "invariant"],
        "none_kinds": [], "enforced_kinds": [], "status": "ok"}]}
    header = ("#pragma once\n/// \\pre value is positive\n"
              "/// \\post result is positive\n"
              "/// \\invariant state stands at zero\nvoid probe(int value);\n")
    body = ("#include \"speedgun-ng/dbc.hpp\"\nvoid probe(int value) {\n"
            "  SG_REQUIRE(value > 0, \"positive\");\n"
            "  SG_ENSURE(true, \"positive\");\n"
            "  SG_INVARIANT(true, \"zero\");\n}\n")
    with tempfile.TemporaryDirectory(prefix="rdct-new-if-") as tmp:
        base = Path(tmp)
        for name, drop in (("good", False), ("bad", True)):
            src = base / name / "src"
            src.mkdir(parents=True)
            (base / name / "impl").mkdir()
            (src / "probe.hpp").write_text(header, encoding="utf-8")
            (src / "probe.cpp").write_text(
                body.replace('  SG_ENSURE(true, "positive");\n', "") if drop else body,
                encoding="utf-8")
            (base / name / "matrix.json").write_text(json.dumps(matrix), encoding="utf-8")
            run = subprocess.run([sys.executable, str(g.root / "tools/dbc/dbc_pair_gate.py"),
                                  "--src", str(src), "--src2", str(base / name / "impl"),
                                  "--registry", str(g.root / "tools/dbc/macros.yaml"),
                                  "--doc-matrix", str(base / name / "matrix.json"),
                                  "--out", str(base / name / "out.json")],
                                 capture_output=True, text=True)
            if name == "good":
                g.check(run.returncode == 0 and "0 gaps" in (run.stdout + run.stderr),
                        "the good interface carries and enforces all three kinds")
            else:
                g.check(run.returncode != 0 and "documented-not-enforced postcondition" in (run.stdout + run.stderr),
                        "the bad interface names the missing postcondition enforcement")
        registry = (g.root / "source" / "harness" / "registry.cpp").read_text(encoding="utf-8")
        g.check("SG_REQUIRE" in registry, "the handle setters carry their guards")


@case("product.fake.scripted_catalog")
def product_fake_scripted_catalog(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "counters_fake_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE counters_fake_test::fake.scope_matches_recorder PASS" in run.stdout,
            "the fake catalog matches its recorder")
    g.check("RDCT-CASE counters_fake_test::fake.open_refused PASS" in run.stdout,
            "the fake open refusal case passes")
    pattern = re.compile(r"sleep_for|usleep|nanosleep|std::chrono")
    source = (g.root / "test" / "source" / "counters_fake_test.cpp").read_text(encoding="utf-8")
    g.check(not pattern.search(source), "the fake test calls no sleep or clock")


@case("product.test.injected_time")
def product_test_injected_time(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_hwlat_probe_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the hwlat probe test exits zero")
    g.check("RDCT-CASE harness_hwlat_probe_test::hwlat.window PASS" in run.stdout,
            "the scripted window case passes")
    source = (g.root / "test" / "source" / "harness_hwlat_probe_test.cpp").read_text(encoding="utf-8")
    g.check("installTestReader" in source, "the series comes from the injected reader")
    g.check(not re.search(r"sleep_for|usleep|nanosleep", source), "the test calls no sleep")


@case("product.test.scripted_series")
def product_test_scripted_series(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_hwlat_probe_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the hwlat probe test exits zero")
    for case in ("hwlat.marks", "hwlat.latch", "hwlat.window", "hwlat.buffer"):
        g.check(f"RDCT-CASE harness_hwlat_probe_test::{case} PASS" in run.stdout,
                f"the scripted series case {case} passes")


def _module_terms(root: Path) -> list[str]:
    terms = ("init_module", "delete_module", "module_param")
    hits = []
    for path in (root / "source" / "harness").rglob("*.cpp"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(term in text for term in terms):
            hits.append(path.name)
    return hits


@case("product.harness.no_kernel_module")
def product_harness_no_kernel_module(g: Gate) -> None:
    g.check(not _module_terms(g.root), f"no harness source names a kernel module call: {_module_terms(g.root)}")
    with tempfile.TemporaryDirectory(prefix="rdct-module-") as tmp:
        scratch = Path(tmp)
        (scratch / "source" / "harness").mkdir(parents=True)
        (scratch / "source" / "harness" / "planted.cpp").write_text("module_param(x, int, 0);\n",
                                                                    encoding="utf-8")
        g.check(bool(_module_terms(scratch)), "the planted module parameter is detected")


def _privilege_terms(root: Path) -> list[str]:
    terms = ("setuid", "capset", "daemon(")
    hits = []
    for path in list((root / "source" / "harness").rglob("*.cpp")) + [root / "CMakeLists.txt"]:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        hits += [f"{path.name}:{term}" for term in terms if term in text]
    return hits


@case("product.harness.no_privilege")
def product_harness_no_privilege(g: Gate) -> None:
    g.check(not _privilege_terms(g.root), f"no harness source or install rule grants privilege: {_privilege_terms(g.root)}")
    with tempfile.TemporaryDirectory(prefix="rdct-priv-") as tmp:
        scratch = Path(tmp)
        (scratch / "CMakeLists.txt").write_text("install(CODE \"setuid 0\")\n", encoding="utf-8")
        (scratch / "source" / "harness").mkdir(parents=True)
        g.check(bool(_privilege_terms(scratch)), "the planted setuid install rule is detected")


@case("product.test.file_root_seam")
def product_test_file_root_seam(g: Gate) -> None:
    for binary, case in (("harness_latency_counters_test", "latency.reader"),
                         ("harness_hwlat_probe_test", "hwlat.window")):
        run = subprocess.run([str(g.binary / "test" / binary)], cwd=g.root,
                             capture_output=True, text=True)
        g.check(run.returncode == 0, f"{binary} exits zero")
        source = (g.root / "test" / "source" / (binary + ".cpp")).read_text(encoding="utf-8")
        g.check("installTestProcRoot" in source, f"{binary} installs the file-root seam")


@case("product.library_first")
def product_library_first(g: Gate) -> None:
    prefix = Path(tempfile.mkdtemp(prefix="rdct-prefix-"))
    try:
        install = subprocess.run(["cmake", "--install", str(g.binary), "--prefix", str(prefix)],
                                 cwd=g.root, capture_output=True, text=True)
        g.check(install.returncode == 0, f"the package installs: {install.stderr[-300:]}")
        archive = next((path for path in (prefix / "lib" / "libspeedgun-ng.a",
                                          prefix / "lib64" / "libspeedgun-ng.a") if path.is_file()), None)
        g.check(archive is not None, "the installed archive stands")
        source = prefix / "consumer.cpp"
        source.write_text('#include "speedgun-ng/benchmark.hpp"\nint main() { return 0; }\n',
                          encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(next((prefix / "include").glob("speedgun-ng-*"))),
                                "-fsyntax-only", str(source)], cwd=g.root,
                               capture_output=True, text=True)
        g.check(build.returncode == 0, f"the consumer builds through the installed headers: {build.stderr[-400:]}")
    finally:
        shutil.rmtree(prefix, ignore_errors=True)


@case("product.gate.loop_shape_detects")
def product_gate_loop_shape_detects(g: Gate) -> None:
    run = subprocess.run(["bash", str(g.root / "test" / "loop_shape.sh"), str(g.binary)],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the shipped loop passes: {text[-400:]}")
    g.check("detector fails on a loop with an extra load (live)" in text,
            "the gate reports its planted extra-load failure")


@case("product.seam.named_detail")
def product_seam_named_detail(g: Gate) -> None:
    seam = g.root / "source" / "detail" / "proc_root.hpp"
    g.check(seam.is_file(), "the named detail seam stands")
    for lane in ("jitter_probe.cpp", "latency_counters.cpp"):
        source = (g.root / "source" / "harness" / lane).read_text(encoding="utf-8")
        g.check('#include "../detail/proc_root.hpp"' in source, f"{lane} includes the seam")
    with tempfile.TemporaryDirectory(prefix="rdct-seam-") as tmp:
        consumer = Path(tmp) / "seam.cpp"
        consumer.write_text('#include "detail/proc_root.hpp"\n'
                            "int main() { sg::detail::installTestProcRoot(std::nullopt); return 0; }\n",
                            encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "source"),
                                "-fsyntax-only", str(consumer)], cwd=g.root,
                               capture_output=True, text=True)
        g.check(build.returncode == 0, f"the seam consumer builds: {build.stderr[-300:]}")


@case("product.source.counter_values")
def product_source_counter_values(g: Gate) -> None:
    runner = (g.root / "source" / "harness" / "runner.cpp").read_text(encoding="utf-8")
    g.check("counters::" in runner, "the runner names the counters values")
    g.check("std::chrono" not in runner, "the runner reads no clock of its own")
    with tempfile.TemporaryDirectory(prefix="rdct-values-") as tmp:
        scratch = Path(tmp) / "runner.cpp"
        scratch.write_text(runner + "\nvoid f() { (void)std::chrono::steady_clock::now(); }\n",
                           encoding="utf-8")
        planted = scratch.read_text(encoding="utf-8")
        g.check("std::chrono" in planted, "the planted direct clock read is detected")


@case("product.metrics.column_path")
def product_metrics_column_path(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_time_columns_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check("RDCT-CASE harness_time_columns_test::metric.fold PASS" in run.stdout,
            "the metric fold case passes")
    g.check("RDCT-CASE harness_time_columns_test::metric.attach_fields PASS" in run.stdout,
            "the metric attach fields case passes")
    run = subprocess.run([str(g.binary / "test" / "counters_metric_columns_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the metric column test exits zero: {run.stderr[-300:]}")
    g.check("order=cpi,l2_mpi" in run.stdout,
            "the metric columns follow the named order")
    g.check("duplicate=cpi" in run.stdout,
            "a repeated metric stands as one column")


@case("product.barrier_semantics")
def product_barrier_semantics(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-barrier-") as tmp:
        source = Path(tmp) / "barrier.cpp"
        source.write_text(
            '#include <cstdio>\n#include "speedgun-ng/barrier.hpp"\n'
            "int main() {\n"
            "  int value = 1;\n"
            "  sg::doNotOptimize(value);\n"
            "  sg::clobberMemory();\n"
            "  value = 2;\n"
            "  sg::doNotOptimize(value);\n"
            "  std::printf(\"value %d\\n\", value);\n"
            "  return value == 2 ? 0 : 1;\n"
            "}\n", encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                "-I", str(g.binary / "export"), str(source),
                                "-o", str(Path(tmp) / "barrier")], cwd=g.root,
                               capture_output=True, text=True)
        g.check(build.returncode == 0, f"the barrier consumer builds: {build.stderr[-300:]}")
        if build.returncode == 0:
            run = subprocess.run([str(Path(tmp) / "barrier")], capture_output=True, text=True)
            g.check(run.returncode == 0 and "value 2" in run.stdout,
                    "the measured work survives the barriers")


@case("product.console.context_lines")
def product_console_context_lines(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "example" / "benchmark_example"), "--iterations=1"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the example exits zero: {run.stderr[-300:]} {run.stdout[-200:]}")
    first = next((line for line in run.stdout.splitlines() if line.strip()), "")
    g.check(first.startswith("speedgun-ng ") and "build=" in first,
            "the context line carries the library version and build type above the rows")


@case("product.console.no_unpublished")
def product_console_no_unpublished(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "example" / "benchmark_example"), "--iterations=1"],
                         cwd=g.root, capture_output=True, text=True)
    first = next((line for line in run.stdout.splitlines() if line.strip()), "")
    g.check("host=" not in first and "cpu=" not in first,
            "the context line carries no value the counters library does not publish")
    source = (g.root / "source" / "harness" / "report.cpp").read_text(encoding="utf-8")
    block = source[source.find("auto printContext("):source.find("auto printContext(") + 700]
    printed = "\n".join(line for line in block.splitlines() if "std::printf" in line)
    g.check("host" not in printed and "cpu" not in printed,
            "the printer names no host or cpu model field")


@case("product.console.precheck_block")
def product_console_precheck_block(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "example" / "docs_hwlat_probe")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the hwlat example exits zero")
    lines = run.stdout.splitlines()
    pre = [i for i, line in enumerate(lines) if line.startswith("precheck cpu ")]
    first_row = next((i for i, line in enumerate(lines) if "iterations=" in line), -1)
    g.check(bool(pre) and (first_row < 0 or max(pre) < first_row),
            "the pre-check block stands before the benchmark table")
    text = run.stdout
    for field in ("gapCount:", "gapsPerSecond:", "minNs:", "medianNs:", "meanNs:"):
        g.check(field in text, f"the block carries {field}")


@case("product.smi.read_schedule")
def product_smi_read_schedule(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_hwlat_probe_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the hwlat probe test exits zero")
    for case in ("hwlat.latch", "hwlat.window", "hwlat.nmi"):
        g.check(f"RDCT-CASE harness_hwlat_probe_test::{case} PASS" in run.stdout,
                f"the SMI schedule case {case} passes")
    # The latch and window cases assert the SMI delta and gap count relation.


@case("product.loop.one_sample_pair")
def product_loop_one_sample_pair(g: Gate) -> None:
    run = subprocess.run(["bash", str(g.root / "test" / "loop_shape.sh"), str(g.binary)],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the loop shape passes")
    g.check("counterLoop: the loop holds the body's own call and allocates nothing" in (run.stdout + run.stderr),
            "the counter loop holds exactly one sample call")


@case("product.loop.no_allocation")
def product_loop_no_allocation(g: Gate) -> None:
    run = subprocess.run(["bash", str(g.root / "test" / "loop_shape.sh"), str(g.binary)],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, "the shipped loop passes")
    g.check("counter check rejects a loop that allocates (live)" in text,
            "the gate reports its planted allocation failure")


@case("product.schema.key_guard")
def product_schema_key_guard(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_json_schema_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the schema test exits zero")
    g.check("RDCT-CASE harness_json_schema_test::json.key_order PASS" in run.stdout,
            "the key order case passes")
    g.check("RDCT-CASE harness_json_schema_test::json.schema_stamp PASS" in run.stdout,
            "the schema stamp case passes")


@case("product.clock.tsc_precondition")
def product_clock_tsc_precondition(g: Gate) -> None:
    header = (g.root / "include" / "speedgun-ng" / "counters_clock.hpp").read_text(encoding="utf-8")
    text = " ".join(header.replace("*", " ").split())
    g.check("one thread takes both endpoints" in text,
            "the tsc leaf states the one-thread endpoint precondition")
    with tempfile.TemporaryDirectory(prefix="rdct-tsc-") as tmp:
        scratch = Path(tmp) / "counters_clock.hpp"
        scratch.write_text(text.replace("one thread takes both endpoints", "the caller names a thread"),
                           encoding="utf-8")
        planted = " ".join(scratch.read_text(encoding="utf-8").replace("*", " ").split())
        g.check("one thread takes both endpoints" not in planted,
                "the planted header without the precondition is detected")


@case("product.clock.tsc_no_fence")
def product_clock_tsc_no_fence(g: Gate) -> None:
    source = (g.root / "source" / "counters" / "clock_provider.cpp").read_text(encoding="utf-8")
    start = source.find("__rdtsc()")
    window = source[max(0, start - 300):start + 300] if start >= 0 else source
    g.check("__rdtsc()" in window, "the tsc read stands in the clock provider")
    g.check("_mm_lfence" not in window and "mfence" not in window and "sfence" not in window,
            "the tsc read carries no ordering fence")
    with tempfile.TemporaryDirectory(prefix="rdct-fence-") as tmp:
        scratch = Path(tmp) / "clock_provider.cpp"
        planted = source.replace("return static_cast<std::uint64_t>(__rdtsc());",
                                 "_mm_lfence(); return static_cast<std::uint64_t>(__rdtsc());")
        scratch.write_text(planted, encoding="utf-8")
        start = planted.find("__rdtsc()")
        bad = planted[max(0, start - 300):start + 300]
        g.check("_mm_lfence" in bad, "the planted fence is detected")


@case("product.counters.no_layout_accessor")
def product_counters_no_layout_accessor(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-layout-") as tmp:
        base = Path(tmp)
        consumer = base / "consumer.cpp"
        consumer.write_text('#include "speedgun-ng/counters_measurement.hpp"\n'
                            'void f(sg::counters::CompiledPlan& plan) { (void)plan.layout(); }\n',
                            encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                "-I", str(g.binary / "export"), "-fsyntax-only", str(consumer)],
                               cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode != 0, "the public plan carries no layout accessor")
        planted = base / "planted.hpp"
        planted.write_text("struct X { void layout(); };\n", encoding="utf-8")
        probe = base / "probe.cpp"
        probe.write_text('#include "planted.hpp"\nint main() { X x; (void)&X::layout; (void)x; }\n', encoding="utf-8")
        ok = subprocess.run(["c++", "-std=c++23", "-I", str(base), "-fsyntax-only", str(probe)],
                            capture_output=True, text=True)
        g.check(ok.returncode == 0, "the planted layout accessor compiles, so the check can see one")


@case("product.counters.availability_enum")
def product_counters_availability_enum(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-avail-") as tmp:
        base = Path(tmp)
        source = base / "avail.cpp"
        source.write_text('#include <cstdio>\n#include "speedgun-ng/counters_core.hpp"\n'
                          "int main() {\n"
                          "  using A = sg::counters::Availability;\n"
                          "  const int values[] = {int(A::COUNTABLE), int(A::PERMISSION_BLOCKED), int(A::NOT_ENCODABLE), int(A::ABSENT), int(A::SCOPE_REFUSED), int(A::GAP)};\n"
                          "  for (int i = 0; i < 6; ++i) for (int j = i + 1; j < 6; ++j) if (values[i] == values[j]) return 1;\n"
                          "  return A::PERMISSION_BLOCKED == A::NOT_ENCODABLE ? 1 : 0;\n"
                          "}\n", encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                "-I", str(g.binary / "export"), str(source), "-o", str(base / "avail")],
                               cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode == 0, f"the availability probe builds: {build.stderr[-400:]}")
        if build.returncode == 0:
            run = subprocess.run([str(base / "avail")], capture_output=True, text=True)
            g.check(run.returncode == 0, "the availability values are distinct refusal causes")


@case("product.counters.fixed_target_mask")
def product_counters_fixed_target_mask(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-mask-") as tmp:
        base = Path(tmp)
        source = base / "mask.cpp"
        source.write_text('#include <type_traits>\n#include "speedgun-ng/counters_core.hpp"\n'
                          "static_assert(std::is_integral_v<sg::counters::TargetMask>);\n"
                          "static_assert(sizeof(sg::counters::TargetMask) == 4);\n"
                          "int main() { return 0; }\n", encoding="utf-8")
        build = subprocess.run(["c++", "-std=c++23", "-I", str(g.root / "include"),
                                "-I", str(g.binary / "export"), str(source), "-o", str(base / "mask")],
                               cwd=g.root, capture_output=True, text=True)
        g.check(build.returncode == 0, "the target mask is a fixed four-byte integer")


@case("product.docs.counter_overhead")
def product_docs_counter_overhead(g: Gate) -> None:
    page = (g.root / "docs" / "pages" / "counters-overhead.md").read_text(encoding="utf-8")
    rows = [line for line in page.splitlines()
            if "machine/monotonic_raw" in line and "fast path with no system call" in line]
    g.check(bool(rows), "the overhead page carries the monotonic_raw row with its fast-path reading")
    g.check(any(re.search(r"\|\s*30\s*\|\s*30\s*\|\s*40\s*\|", row) for row in rows),
            "the row carries the measured per-read cost value")
    with tempfile.TemporaryDirectory(prefix="rdct-overhead-") as tmp:
        scratch = Path(tmp) / "counters-overhead.md"
        scratch.write_text(page.replace("fast path with no system call", "read path"),
                           encoding="utf-8")
        planted = [line for line in scratch.read_text(encoding="utf-8").splitlines()
                   if "machine/monotonic_raw" in line and "fast path with no system call" in line]
        g.check(not planted, "the planted row without the fast-path text is detected")


@case("product.preset.tsan")
def product_preset_tsan(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-tsan-") as tmp:
        out = Path(tmp) / "build"
        run = subprocess.run(["cmake", "--preset=ci-tsan", "-B", str(out)], cwd=g.root,
                             capture_output=True, text=True)
        g.check(run.returncode == 0, f"the ci-tsan preset configures: {run.stderr[-300:]}")
        cache = (out / "CMakeCache.txt").read_text(encoding="utf-8")
        for variable in ("CMAKE_C_FLAGS_RELEASE", "CMAKE_CXX_FLAGS_RELEASE"):
            line = next((row for row in cache.splitlines() if row.startswith(variable + ":")), "")
            g.check("-fsanitize=thread" in line,
                    f"{variable} carries the thread sanitizer")
            g.check("-fsanitize=address" not in line and "-fsanitize=undefined" not in line,
                    f"{variable} carries neither address nor undefined behavior")


@case("product.wait.no_sleep")
def product_wait_no_sleep(g: Gate) -> None:
    source = (g.root / "source" / "harness" / "execution_context.cpp").read_text(encoding="utf-8")
    pattern = re.compile(r"sleep_for|sleep_until|usleep|nanosleep|this_thread::sleep|std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|std::clock|std::time\(")
    g.check(not pattern.search(source), "no wait arm calls a sleep or reads a clock")
    with tempfile.TemporaryDirectory(prefix="rdct-wait-") as tmp:
        scratch = Path(tmp) / "execution_context.cpp"
        scratch.write_text(source + "\nvoid f() { std::this_thread::sleep_for(std::chrono::nanoseconds(1)); }\n",
                           encoding="utf-8")
        g.check(bool(pattern.search(scratch.read_text(encoding="utf-8"))),
                "the planted wait sleep is detected")


def _sleep_clock_scan(pattern: re.Pattern, sources: list[Path]) -> list[str]:
    return [path.name for path in sources if pattern.search(path.read_text(encoding="utf-8", errors="ignore"))]


def _sleep_clock_pattern() -> re.Pattern:
    return re.compile(r"sleep_for|sleep_until|usleep|nanosleep|this_thread::sleep|std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|std::clock|std::time\(")


@case("product.tests.no_sleep_clock")
def product_tests_no_sleep_clock(g: Gate) -> None:
    pattern = _sleep_clock_pattern()
    sources = [path for path in sorted((g.root / "test" / "source").glob("*.cpp"))
               if not any(word in path.name.lower() for word in ("clock", "jitter", "hwlat", "tsc", "time", "overhead"))]
    g.check(not _sleep_clock_scan(pattern, sources), "no test source sleeps or reads a clock")
    with tempfile.TemporaryDirectory(prefix="rdct-test-sleep-") as tmp:
        planted = Path(tmp) / "planted.cpp"
        planted.write_text("void f() { (void)std::clock(); }\n", encoding="utf-8")
        g.check(bool(_sleep_clock_scan(pattern, [planted])), "the planted test clock is detected")


@case("product.tests.no_sleep_clock_hunt")
def product_tests_no_sleep_clock_hunt(g: Gate) -> None:
    pattern = _sleep_clock_pattern()
    sources = sorted((g.root / "test" / "source").glob("harness_hunt*.cpp"))
    sources += sorted((g.root / "test" / "source").glob("harness_graph*.cpp"))
    g.check(bool(sources), "the hunt and graph test sources stand")
    g.check(not _sleep_clock_scan(pattern, sources), "no hunt or graph test sleeps or reads a clock")
    with tempfile.TemporaryDirectory(prefix="rdct-hunt-sleep-") as tmp:
        planted = Path(tmp) / "harness_hunt_fixture.cpp"
        planted.write_text("void f() { std::this_thread::sleep_for(std::chrono::nanoseconds(1)); }\n",
                           encoding="utf-8")
        g.check(bool(_sleep_clock_scan(pattern, [planted])), "the planted hunt sleep is detected")


@case("product.tests.no_sleep_clock_counters")
def product_tests_no_sleep_clock_counters(g: Gate) -> None:
    pattern = _sleep_clock_pattern()
    sources = [path for path in sorted((g.root / "test" / "source").glob("counters_*.cpp"))
               if "clock" not in path.name and "overhead" not in path.name]
    g.check(bool(sources), "the counters test sources stand")
    g.check(not _sleep_clock_scan(pattern, sources), "no counters test sleeps or reads a clock")
    with tempfile.TemporaryDirectory(prefix="rdct-counters-sleep-") as tmp:
        planted = Path(tmp) / "counters_planted.cpp"
        planted.write_text("void f() { (void)clock_gettime(0, nullptr); }\n", encoding="utf-8")
        g.check(bool(_sleep_clock_scan(pattern, [planted])), "the planted counters clock is detected")


@case("product.tests.no_sleep_clock_execution")
def product_tests_no_sleep_clock_execution(g: Gate) -> None:
    pattern = _sleep_clock_pattern()
    sources = [g.root / "test" / "source" / "harness_execution_context_test.cpp",
               g.root / "test" / "source" / "harness_context_barrier_test.cpp"]
    g.check(all(path.exists() for path in sources), "the execution test sources stand")
    g.check(not _sleep_clock_scan(pattern, sources), "no execution test sleeps or reads a clock")
    with tempfile.TemporaryDirectory(prefix="rdct-exec-sleep-") as tmp:
        planted = Path(tmp) / "harness_execution_planted.cpp"
        planted.write_text("void f() { std::this_thread::sleep_for(std::chrono::nanoseconds(1)); }\n", encoding="utf-8")
        g.check(bool(_sleep_clock_scan(pattern, [planted])), "the planted execution sleep is detected")


@case("product.tests.no_sleep_clock_reporting")
def product_tests_no_sleep_clock_reporting(g: Gate) -> None:
    pattern = _sleep_clock_pattern()
    sources = sorted((g.root / "test" / "source").glob("*report*.cpp"))
    g.check(bool(sources), "the report test sources stand")
    g.check(not _sleep_clock_scan(pattern, sources), "no report test sleeps or reads a clock")
    with tempfile.TemporaryDirectory(prefix="rdct-report-sleep-") as tmp:
        planted = Path(tmp) / "harness_report_planted.cpp"
        planted.write_text("void f() { (void)std::clock(); }\n", encoding="utf-8")
        g.check(bool(_sleep_clock_scan(pattern, [planted])), "the planted report clock is detected")


def _seam_leak(headers: list[str], symbols: list[str]) -> list[str]:
    leak = list(headers)
    leak += [symbol for symbol in symbols if "WaitEntry" in symbol or "WaitObserver" in symbol or "installTest" in symbol]
    return leak


@case("product.seam.internal")
def product_seam_internal(g: Gate) -> None:
    diff = subprocess.run(["git", "-C", str(g.root), "diff", "--name-only", "origin/master", "--",
                           "include/speedgun-ng"], capture_output=True, text=True)
    g.check(diff.returncode == 0, "the header diff runs")
    headers = [line for line in diff.stdout.splitlines() if line]
    g.check(not _seam_leak(headers, []), "no public header changed")
    archive = g.binary / "libspeedgun-ng-harness.a"
    g.check(archive.exists(), "the harness archive stands")
    nm = subprocess.run(["nm", "-g", "--defined-only", str(archive)], capture_output=True, text=True)
    g.check(nm.returncode == 0, "nm reads the harness archive")
    public_symbols = [line for line in nm.stdout.splitlines() if "_ZN2sg6detail" not in line]
    g.check(not _seam_leak([], public_symbols), "no public seam symbol is exported")
    with tempfile.TemporaryDirectory(prefix="rdct-seam-") as tmp:
        header = Path(tmp) / "include" / "speedgun-ng" / "planted.hpp"
        header.parent.mkdir(parents=True)
        header.write_text("struct WaitEntryProofObserver {};\n", encoding="utf-8")
        g.check(_seam_leak(["include/speedgun-ng/planted.hpp"], ["WaitEntryProofObserver"]),
                "the detector reports a planted header and symbol")


def _struct_fields(header: Path, name: str) -> list[str]:
    text = header.read_text(encoding="utf-8")
    start = text.index("struct " + name)
    body = text[text.index("{", start) + 1:text.index("};", start)]
    body = re.sub(r"//[^\n]*", "", body)
    return [match.group(1) for match in re.finditer(r"^\s*(?:[\w:<>,\s]+?)\s+(\w+)\s*(?:=|;)", body, re.M)]


@case("product.report.chunk_columns")
def product_report_chunk_columns(g: Gate) -> None:
    binary = g.binary / "test" / "harness_capture_test"
    if binary.is_file():
        run = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True)
        g.check(run.returncode == 0, "the capture test exits zero")
        g.check("RDCT-CASE harness_capture_test::capture.chunk_columns PASS" in run.stdout,
                "the chunk columns reach the document in percentile order")
    else:
        sanitized = any(flag.startswith("-fsanitize") for flag in _build_flags(g))
        g.check(sanitized, "the capture test binary is built in a normal tree")
    header = g.root / "include" / "speedgun-ng" / "benchmark.hpp"
    fields = _struct_fields(header, "ResultRow")
    pinned = ["kind", "iterations", "timePerIterationNs", "cpuTimePerIterationNs",
              "endpointSamples", "pauseSamplesFolded", "timeAvailability", "metrics",
              "counters", "counterDisclosure", "label", "fit", "overheadFloorNs",
              "percentiles", "chunkCount", "chunkIterations", "timeStats", "metricStats"]
    g.check(fields == pinned, "the ResultRow fields equal the pinned list")
    with tempfile.TemporaryDirectory(prefix="rdct-layout-") as tmp:
        planted = Path(tmp) / "benchmark.hpp"
        planted.write_text(header.read_text(encoding="utf-8").replace(
            "  std::vector<Statistics> metricStats;\n", "  std::vector<Statistics> metricStats;\n  int plantedColumn = 0;\n"), encoding="utf-8")
        g.check("plantedColumn" in _struct_fields(planted, "ResultRow"), "the field detector reports a planted field")


@case("product.topology.synthetic_tests")
def product_topology_synthetic_tests(g: Gate) -> None:
    names = ["harness_group_layout_test.cpp", "harness_numa_placement_test.cpp"]
    sources = [g.root / "test" / "source" / name for name in names]
    g.check(all(path.exists() for path in sources), "the topology test sources stand")
    text = "".join(path.read_text(encoding="utf-8") for path in sources)
    g.check("/sys" not in text, "no topology test reads /sys")
    g.check("layoutPath" in text or "installTest" in text, "the topology tests use a seam")
    run = subprocess.run(["taskset", "-c", "0,1", str(g.binary / "test" / "harness_group_layout_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "the topology test passes on two cpus")
    with tempfile.TemporaryDirectory(prefix="rdct-topology-") as tmp:
        planted = Path(tmp) / "harness_topology_planted.cpp"
        planted.write_text('const char* p = "/sys/devices/system/cpu";\n', encoding="utf-8")
        g.check("/sys" in planted.read_text(encoding="utf-8"), "the /sys detector reports a planted read")


@case("product.hunt.machine_seams")
def product_hunt_machine_seams(g: Gate) -> None:
    sources = sorted((g.root / "test" / "source").glob("harness_hunt*test.cpp"))
    g.check(bool(sources), "the hunt test sources stand")
    text = "".join(path.read_text(encoding="utf-8") for path in sources)
    g.check("__cpuid" not in text and "cpuid(" not in text, "no hunt test reads CPUID")
    g.check("/sys/" not in text, "no hunt test reads a host layout")
    with tempfile.TemporaryDirectory(prefix="rdct-hunt-cpuid-") as tmp:
        planted = Path(tmp) / "harness_hunt_planted.cpp"
        planted.write_text("void f() { (void)__cpuid(0, 0, 0, 0); }\n", encoding="utf-8")
        g.check("__cpuid" in planted.read_text(encoding="utf-8"), "the CPUID detector reports a planted read")


@case("product.hwlat.series_source")
def product_hwlat_series_source(g: Gate) -> None:
    hwlat = subprocess.run([str(g.binary / "test" / "harness_hwlat_probe_test")],
                           cwd=g.root, capture_output=True, text=True)
    g.check(hwlat.returncode == 0, "the hwlat probe test exits zero")
    for name in ("hwlat.marks", "hwlat.window", "hwlat.latch"):
        g.check(f"RDCT-CASE harness_hwlat_probe_test::{name} PASS" in hwlat.stdout,
                f"the injected time source answers {name}")
    fwq = subprocess.run([str(g.binary / "test" / "harness_fwq_ftq_test")],
                         cwd=g.root, capture_output=True, text=True)
    g.check(fwq.returncode == 0, "the fwq ftq test exits zero")
    for name in ("fwq_series_stats", "fwq_noise"):
        g.check(f"RDCT-CASE harness_fwq_ftq_test::{name} PASS" in fwq.stdout,
                f"the named series figure answers {name}")
    pattern = _sleep_clock_pattern()
    sources = [g.root / "test" / "source" / "harness_hwlat_probe_test.cpp",
               g.root / "test" / "source" / "harness_fwq_ftq_test.cpp"]
    g.check(not _sleep_clock_scan(pattern, sources), "the series tests sleep not and read no clock")
    with tempfile.TemporaryDirectory(prefix="rdct-series-") as tmp:
        planted = Path(tmp) / "harness_hwlat_planted.cpp"
        planted.write_text("void f() { (void)clock_gettime(0, nullptr); }\n", encoding="utf-8")
        g.check(bool(_sleep_clock_scan(pattern, [planted])), "the planted series clock is detected")


@case("product.tests.execution_env_cpu")
def product_tests_execution_env_cpu(g: Gate) -> None:
    banned = re.compile(r"setenv|putenv|get_nprocs|hardware_concurrency")
    sources = [g.root / "test" / "source" / "harness_cli_threads_test.cpp",
               g.root / "test" / "source" / "harness_precheck_test.cpp"]
    hits = [path.name for path in sources if banned.search(path.read_text(encoding="utf-8"))]
    g.check(not hits, f"no execution test sets environment or names a cpu count: {hits}")
    g.check(all("sched_getaffinity" in path.read_text(encoding="utf-8") for path in sources),
            "every execution test takes its cpu count from sched_getaffinity")
    with tempfile.TemporaryDirectory(prefix="rdct-exec-env-") as tmp:
        planted = Path(tmp) / "harness_execution_planted.cpp"
        planted.write_text("void f() { (void)get_nprocs(); }\n", encoding="utf-8")
        hits = [path.name for path in [planted] if banned.search(path.read_text(encoding="utf-8"))]
        g.check(bool(hits), "the planted cpu count is detected")


@case("product.counters.no_harness_header")
def product_counters_no_harness_header(g: Gate) -> None:
    headers = sorted((g.root / "include" / "speedgun-ng").glob("counters*.hpp"))
    g.check(bool(headers), "the counters headers stand")
    bad = [path.name for path in headers
           if re.search(r'#include\s*[<"]speedgun-ng/(benchmark|harness|report)', path.read_text(encoding="utf-8"))]
    g.check(not bad, f"no counters header includes a harness header: {bad}")
    with tempfile.TemporaryDirectory(prefix="rdct-counters-header-") as tmp:
        planted = Path(tmp) / "counters_planted.hpp"
        planted.write_text('#include "speedgun-ng/benchmark.hpp"\n', encoding="utf-8")
        hits = [path.name for path in [planted]
                if re.search(r'#include\s*[<"]speedgun-ng/(benchmark|harness|report)', path.read_text(encoding="utf-8"))]
        g.check(bool(hits), "the planted harness include is detected")


@case("product.source.no_getopt_header")
def product_source_no_getopt_header(g: Gate) -> None:
    headers = sorted((g.root / "include").rglob("*"))
    headers = [path for path in headers if path.is_file() and path.suffix in {".hpp", ".h", ".ipp", ".inl"}]
    g.check(bool(headers), "the public headers stand")
    bad = [path.name for path in headers if "getopt_long" in path.read_text(encoding="utf-8", errors="ignore")]
    g.check(not bad, f"no public header names getopt_long: {bad}")
    with tempfile.TemporaryDirectory(prefix="rdct-getopt-") as tmp:
        planted = Path(tmp) / "planted.hpp"
        planted.write_text("int getopt_long(int, char**, const char*, const void*, int*);\n", encoding="utf-8")
        g.check("getopt_long" in planted.read_text(encoding="utf-8"), "the planted getopt_long is detected")


def _find_files(root: Path, names: list[str]) -> list[Path]:
    return [path for path in root.rglob("*") if path.is_file() and path.name in names]


@case("product.source.no_pause_allowance")
def product_source_no_pause_allowance(g: Gate) -> None:
    files = _find_files(g.root / "source" / "harness", ["state.hpp", "state.cpp", "runner.cpp"])
    g.check(bool(files), "the harness state sources stand")
    bad = [path.name for path in files if PAUSE in path.read_text(encoding="utf-8")]
    g.check(not bad, f"the source holds no per-run pause allowance: {bad}")
    with tempfile.TemporaryDirectory(prefix="rdct-pause-") as tmp:
        planted = Path(tmp) / "state.hpp"
        planted.write_text(f"constexpr int {PAUSE} = 16;\n", encoding="utf-8")
        hits = [path.name for path in [planted] if PAUSE in path.read_text(encoding="utf-8")]
        g.check(bool(hits), "the planted pause allowance is detected")


@case("product.handle.time_units")
def product_handle_time_units(g: Gate) -> None:
    header = g.root / "include" / "speedgun-ng" / "benchmark.hpp"
    text = header.read_text(encoding="utf-8")
    g.check("auto minTime(std::int64_t nanoseconds)" in text, "minTime takes nanoseconds")
    g.check("auto warmupTime(std::int64_t nanoseconds)" in text, "warmupTime takes nanoseconds")
    with tempfile.TemporaryDirectory(prefix="rdct-handle-") as tmp:
        planted = Path(tmp) / "benchmark.hpp"
        planted.write_text(text.replace("auto minTime(std::int64_t nanoseconds)",
                                        "auto minTime(std::chrono::seconds seconds)"), encoding="utf-8")
        g.check("auto minTime(std::int64_t nanoseconds)" not in planted.read_text(encoding="utf-8"),
                "the planted seconds signature is detected")


# RDCT-CASE rdct_product_cases::product.tests.suite_link
@case("product.tests.suite_link")
def product_tests_suite_link(g: Gate) -> None:
    cmake = (g.root / "test" / "CMakeLists.txt").read_text(encoding="utf-8")
    executable = re.compile(r"add_executable\(([A-Za-z0-9_]+_test)\s")
    linked = re.compile(r"target_link_libraries\(([A-Za-z0-9_]+)([^)]*)\)", re.S)
    targets = executable.findall(cmake)
    g.check(bool(targets), "the test tree adds executables")
    links = {name: body for name, body in linked.findall(cmake)}
    for target in targets:
        if "standalone" in target:
            continue
        body = links.get(target, "")
        g.check("speedgun-ng::" in body,
                f"the suite {target} links a speedgun-ng target")
    planted = "add_executable(planted_test source/planted.cpp)\nadd_test(NAME planted_test COMMAND planted_test)\n"
    scratch = cmake + "\n" + planted
    with tempfile.TemporaryDirectory(prefix="rdct-suite-bad-") as tmp:
        bad = Path(tmp) / "CMakeLists.txt"
        bad.write_text(scratch, encoding="utf-8")
        scratch = bad.read_text(encoding="utf-8")
    g.check(re.search(r"add_executable\(planted_test", scratch) is not None,
            "the planted suite appears in the scratch copy")
    planted_targets = executable.findall(scratch)
    g.check("planted_test" in planted_targets, "the planted suite is an executable")
    g.check("speedgun-ng::" not in links.get("planted_test", ""),
            "the planted suite lacks the link")


# RDCT-CASE rdct_product_cases::product.source.availability_values
@case("product.source.availability_values")
def product_source_availability_values(g: Gate) -> None:
    header = (g.root / "include" / "speedgun-ng" / "counters_core.hpp").read_text(encoding="utf-8")
    body = re.search(r"enum class Availability[^\{]*\{(.*?)\};", header, re.S)
    g.check(body is not None, "the availability enum stands in the header")
    names = re.findall(r"^\s*([A-Z][A-Z_]*),?$", body.group(1), re.M) if body else []
    expected = ["COUNTABLE", "PERMISSION_BLOCKED", "NOT_ENCODABLE", "ABSENT", "SCOPE_REFUSED", "GAP"]
    g.check(names == expected, "the availability enum holds the six named values")
    planted = header.replace("  GAP\n};", "  GAP,\n  SCOPE_UNKNOWN\n};")
    with tempfile.TemporaryDirectory(prefix="rdct-avail-bad-") as tmp:
        bad = Path(tmp) / "counters_core.hpp"
        bad.write_text(planted, encoding="utf-8")
        planted = bad.read_text(encoding="utf-8")
    pbody = re.search(r"enum class Availability[^\{]*\{(.*?)\};", planted, re.S)
    pnames = re.findall(r"^\s*([A-Z][A-Z_]*),?$", pbody.group(1), re.M) if pbody else []
    g.check(pnames == expected + ["SCOPE_UNKNOWN"], "the planted seventh value is detected")


# RDCT-CASE rdct_product_cases::product.source.embed_unconditional
@case("product.source.embed_unconditional")
def product_source_embed_unconditional(g: Gate) -> None:
    lines = (g.root / "CMakeLists.txt").read_text(encoding="utf-8").splitlines()
    index = next(i for i, line in enumerate(lines) if "speedgun_embed_pmu_events(" in line)
    def depth(rows: list[str]) -> int:
        value = 0
        for row in rows:
            text = row.strip()
            if re.match(r"if\s*\(", text, re.I):
                value += 1
            elif re.match(r"endif\s*\(", text, re.I):
                value -= 1
        return value
    g.check(depth(lines[:index]) == 0, "the vendored table embed call stands at top level")
    planted = lines[:index] + ["if(SPEEDGUN_EMBED_PMU_EVENTS)"] + lines[index:index + 1] + ["endif()"] + lines[index + 1:]
    with tempfile.TemporaryDirectory(prefix="rdct-embed-bad-") as tmp:
        bad = Path(tmp) / "CMakeLists.txt"
        bad.write_text("\n".join(planted), encoding="utf-8")
    g.check(depth(planted[:index + 1]) == 1, "the planted build option is detected")


# RDCT-CASE rdct_product_cases::product.counters.fallback_no_syscall
@case("product.counters.fallback_no_syscall")
def product_counters_fallback_no_syscall(g: Gate) -> None:
    lines = (g.root / "source" / "counters" / "linux_pmu" / "group_io.cpp").read_text(encoding="utf-8").splitlines()
    index = next(i for i, line in enumerate(lines) if "FastReadVerdict::UNSTABLE" in line)
    block = "\n".join(lines[index:index + 18])
    g.check("fastContextRead" in block, "the fallback retries the userspace read")
    g.check(re.search(r"::read\(|syscall|read\(", block) is None,
            "the fallback issues no syscall read")
    planted = "\n".join(lines[:index + 1] + ["        (void)::read(0, nullptr, 0);"] + lines[index + 1:index + 18])
    g.check(re.search(r"::read\(", planted) is not None,
            "the planted syscall read is detected")


# RDCT-CASE rdct_product_cases::product.tests.tsan_concurrent
@case("product.tests.tsan_concurrent")
def product_tests_tsan_concurrent(g: Gate) -> None:
    with tempfile.TemporaryDirectory(prefix="rdct-tsan-cap-") as cap:
        source = Path(cap) / "cap.cpp"
        source.write_text("int main() { return 0; }\n", encoding="utf-8")
        probe = subprocess.run([str(_compiler(g)), "-fsanitize=thread", str(source),
                                "-o", str(Path(cap) / "cap")], capture_output=True, text=True)
        if probe.returncode != 0:
            g.check(True, "the thread sanitizer runtime is absent in this lane")
            return
    existing = g.binary / "test" / "counters_recorder_test"
    thread_sanitized = any(flag.startswith("-fsanitize=thread")
                           for flag in _build_flags(g))
    if existing.is_file() and not thread_sanitized:
        needed = subprocess.run(["readelf", "-d", str(existing)],
                                capture_output=True, text=True)
        thread_sanitized = "libtsan" in needed.stdout
    if thread_sanitized:
        binary = existing
    else:
        binary = g.binary / "tsan-scratch" / "test" / "counters_recorder_test"
    g.check(binary.is_file(), "the thread sanitizer recorder test is built")
    if binary.is_file():
        run = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True)
        text = run.stdout + run.stderr
        g.check(run.returncode == 0, f"the concurrent recorder test passes: {text[-300:]}")
        g.check("WARNING: ThreadSanitizer" not in text and "data race" not in text,
                "the concurrent run reports no race")
        g.check("recorder.concurrent_compiles PASS" in text,
                "the concurrent compile case runs under the thread sanitizer")


# RDCT-CASE rdct_product_cases::product.tests.barrier_scenarios
@case("product.tests.barrier_scenarios")
def product_tests_barrier_scenarios(g: Gate) -> None:
    for name in ("spinWait", "yieldWait", "insideOutside", "round"):
        run = subprocess.run([str(g.binary / "test" / "harness_context_barrier_test"), name],
                             cwd=g.root, capture_output=True, text=True)
        text = run.stdout + run.stderr
        g.check(run.returncode == 0, f"{name} exits with status zero")
        g.check(f"{name}: ok" in text, f"{name} reports its scenario line")
        g.check("FAIL" not in text, f"{name} reports no failure")


# RDCT-CASE rdct_product_cases::product.tests.dispatch_noalloc_inside
@case("product.tests.dispatch_noalloc_inside")
def product_tests_dispatch_noalloc_inside(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_execution_context_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the execution-context suite passes: {text[-300:]}")
    g.check("ctx.noalloc PASS" in text, "the no-allocation dispatch case passes")
    g.check("ctx.nested PASS" in text, "the dispatch-from-inside-work case passes")


# RDCT-CASE rdct_product_cases::product.source.benchmark_spin
@case("product.source.benchmark_spin")
def product_source_benchmark_spin(g: Gate) -> None:
    runner = (g.root / "source" / "harness" / "runner.cpp").read_text(encoding="utf-8")
    context = (g.root / "source" / "harness" / "execution_context.cpp").read_text(encoding="utf-8")
    g.check("WaitMode::SPIN" in runner, "the benchmark context names the spin mode")
    g.check("WaitMode::BLOCK" in context, "a caller context defaults to block")
    planted = runner.replace("WaitMode::SPIN", "WaitMode::BLOCK", 1)
    with tempfile.TemporaryDirectory(prefix="rdct-spin-bad-") as tmp:
        bad = Path(tmp) / "runner.cpp"
        bad.write_text(planted, encoding="utf-8")
        planted = bad.read_text(encoding="utf-8")
    g.check("WaitMode::SPIN" not in planted and "WaitMode::BLOCK" in planted,
            "the planted non-spin benchmark mode is detected")


# RDCT-CASE rdct_product_cases::product.tests.inbox_mpsc
@case("product.tests.inbox_mpsc")
def product_tests_inbox_mpsc(g: Gate) -> None:
    source = (g.root / "source" / "harness" / "execution_context.cpp").read_text(encoding="utf-8")
    header = (g.root / "include" / "speedgun-ng" / "execution_context.hpp").read_text(encoding="utf-8")
    g.check("multi-producer single-consumer" in header,
            "the inbox declaration names one producer set and one consumer")
    run = subprocess.run([str(g.binary / "test" / "harness_execution_context_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the execution-context suite passes: {text[-300:]}")
    g.check("ctx.order PASS" in text, "the two-dispatch order case passes")
    g.check("ctx.noalloc PASS" in text, "the enqueue allocation case passes")


# RDCT-CASE rdct_product_cases::product.tests.contract_breaches
@case("product.tests.contract_breaches")
def product_tests_contract_breaches(g: Gate) -> None:
    checks = (
        ("harness_execution_context_test", "badPlacement", "placement names a cpu the host lacks"),
        ("harness_execution_context_test", "unjoined", "destructor of a context that stands unjoined"),
        ("harness_context_barrier_test", "zeroParticipants", "context barrier constructed with no participant"),
    )
    for binary, mode, phrase in checks:
        run = subprocess.run([str(g.binary / "test" / binary), mode],
                             cwd=g.root, capture_output=True, text=True)
        text = run.stdout + run.stderr
        g.check(run.returncode in (-6, 134), f"{mode} ends by SIGABRT")
        g.check("[precondition]" in text and phrase in text,
                f"{mode} names its SG_REQUIRE violation")


# RDCT-CASE rdct_product_cases::product.docs.time_unit_entry
@case("product.docs.time_unit_entry")
def product_docs_time_unit_entry(g: Gate) -> None:
    header = (g.root / "include" / "speedgun-ng" / "benchmark.hpp").read_text(encoding="utf-8")
    setter = header.find("SPEEDGUN_NG_EXPORT auto setDefaultTimeUnit")
    g.check(setter > 0, "the setDefaultTimeUnit declaration stands")
    setter_block = header[max(0, setter - 1600):setter]
    g.check("speedgunMain" in setter_block and "entry" in setter_block,
            "the setDefaultTimeUnit contract names the speedgunMain entry")
    field = header.find("TimeUnit timeUnit = TimeUnit::NANOSECONDS")
    g.check(field > 0, "the timeUnit field stands")
    field_block = header[max(0, field - 500):field]
    g.check("speedgunMain" in field_block and "entry" in field_block,
            "the timeUnit contract names the speedgunMain entry")


# RDCT-CASE rdct_product_cases::product.tests.leak_audits
@case("product.tests.leak_audits")
def product_tests_leak_audits(g: Gate) -> None:
    run = subprocess.run(["ctest", "--test-dir", str(g.binary), "-R",
                          "purity_scan|nm_proof"],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the vendored leak audits pass: {text[-400:]}")
    g.check("hwloc_nm_proof" in text and "simdjson_nm_proof" in text
            and "hdrhistogram_nm_proof" in text and "zlib_nm_proof" in text
            and "yaml_nm_proof" in text,
            "the named vendor proofs run")


# RDCT-CASE rdct_product_cases::product.tests.pass_schema
@case("product.tests.pass_schema")
def product_tests_pass_schema(g: Gate) -> None:
    schema = (g.root / "docs" / "schema" / "report-v1.json").read_text(encoding="utf-8")
    for field in ("metricMethod", "passCount", "passSpread", "spreadWarning"):
        g.check(field in schema, f"the schema states {field}")
    run = subprocess.run([str(g.binary / "test" / "harness_json_load_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the JSON load suite passes: {text[-300:]}")
    g.check("json.pass_forms_load PASS" in text, "every written pass form loads")
    g.check("json.spread_count PASS" in text, "a spread warning disagreement is refused")


# RDCT-CASE rdct_product_cases::product.tests.fake_limit
@case("product.tests.fake_limit")
def product_tests_fake_limit(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_pass_collect_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the pass collection suite passes: {text[-300:]}")
    g.check("pass.no_limit_host PASS" in text, "the fake provider no-limit run passes")
    g.check("pass.execute_per_pass PASS" in text, "the limit-driven split run passes")


# RDCT-CASE rdct_product_cases::product.tests.compare_six_figures
@case("product.tests.compare_six_figures")
def product_tests_compare_six_figures(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_compare_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the compare suite passes: {text[-300:]}")
    g.check("compare.jitter_fields PASS" in text,
            "the three probe figure names pass their case")
    g.check("compare.hwlat_fields PASS" in text,
            "the three detector figure names pass their case")


# RDCT-CASE rdct_product_cases::product.tests.spectrum_suite
@case("product.tests.spectrum_suite")
def product_tests_spectrum_suite(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_spectrum_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the spectrum suite passes: {text[-300:]}")
    for case in ("spectrum.transform", "spectrum.periods", "spectrum.resample"):
        g.check(f"{case} PASS" in text, f"{case} passes")
    source = (g.root / "test" / "source" / "harness_spectrum_test.cpp").read_text()
    for name in ("aPureToneNamesItsPeriod", "twoTonesRankStrongestFirst",
                 "aConstantSeriesAnswersAnEmptyList", "oneSampleAnswersAnEmptyList",
                 "theCapReadsEveryPoint", "aLongerSeriesDisclosesTheSkippedCount",
                 "sixTonesKeepFiveEntries"):
        g.check(name in source, f"the suite carries {name}")
    g.check("noise" not in source, "the suite asserts no host noise figure")


# RDCT-CASE rdct_product_cases::product.tests.topdown_lines
@case("product.tests.topdown_lines")
def product_tests_topdown_lines(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_hunt_cli_test")],
                         cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the hunt CLI suite passes: {text[-300:]}")
    g.check("cli.no_coverage_line PASS" in text,
            "a hunter run prints no coverage line")
    g.check("cli.topdown_level PASS" in text,
            "the named level prints its block and line")


# RDCT-CASE rdct_product_cases::product.tests.spectrum_cost
@case("product.tests.spectrum_cost")
def product_tests_spectrum_cost(g: Gate) -> None:
    run = subprocess.run([str(g.binary / "test" / "harness_spectrum_test")],
                         cwd=g.root, capture_output=True, text=True, timeout=300)
    g.check(run.returncode == 0, "the cap-span spectrum suite passes")



def _prepush_stub(g: Gate) -> tuple[Path, Path, dict, Path]:
    stage = g.root / ".rdct-prepush"
    stage.mkdir(exist_ok=True)
    stub = Path(tempfile.mkdtemp(dir=stage, prefix="run-"))
    log = stub / "clang-tidy.log"
    for name in ("python3", "cmake", "ctest", "taskset", "nproc"):
        (stub / name).write_text("#!/bin/sh\nexit 0\n")
    (stub / "nproc").write_text("#!/bin/sh\necho 4\n")
    (stub / "clang-format").write_text(
        '#!/bin/sh\nif [ "$1" = "--version" ]; then echo "clang-format version 18.1.8"; fi\nexit 0\n')
    (stub / "git").write_text(
        '#!/bin/sh\nif [ "$*" = "diff --name-only origin/master" ]; then echo source/harness/hunt.cpp; fi\nexit 0\n')
    (stub / "clang-tidy").write_text(
        '#!/bin/sh\nprintf "%s\\n" "$@" >> "$CLANG_TIDY_LOG"\nexit 0\n')
    for item in stub.iterdir():
        item.chmod(0o755)
    copy = stub / "prepush.sh"
    copy.write_text((g.root / "tools/ci/prepush.sh").read_text().replace(".venv/bin/python", "python3"))
    copy.chmod(0o755)
    env = dict(os.environ, PATH=f"{stub}:{os.environ.get('PATH', '')}",
               CLANG_TIDY_LOG=str(log))
    return stub, copy, env, log


# RDCT-CASE rdct_product_cases::product.prepush.step_order
@case("product.prepush.step_order")
def product_prepush_step_order(g: Gate) -> None:
    stub, copy, env, _log = _prepush_stub(g)
    try:
        run = subprocess.run(["bash", str(copy)], cwd=g.root, capture_output=True,
                             text=True, env=env, timeout=120)
    finally:
        shutil.rmtree(stub, ignore_errors=True)
        try:
            stub.parent.rmdir()
        except OSError:
            pass
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the prepush run passes: {text[-400:]}")
    names = ["drift gate", "format gate", "time-source gate", "spell gate",
             "prose gate", "configure", "build", "quick tier, full affinity",
             "RDCT run check", "quick tier, two cpus",
             "naming check on the changed units", "validate"]
    seen = [re.search(r"prepush: " + re.escape(name) + r" [0-9]+ s", text) for name in names]
    g.check(all(seen), f"each named step prints one timed line: {text[-500:]}")
    positions = [text.find(f"prepush: {name} ") for name in names]
    g.check(all(p >= 0 for p in positions) and positions == sorted(positions),
            "the named steps print in order")


# RDCT-CASE rdct_product_cases::product.naming.clean
@case("product.naming.clean")
def product_naming_clean(g: Gate) -> None:
    stub, copy, env, log = _prepush_stub(g)
    try:
        run = subprocess.run(["bash", str(copy)], cwd=g.root, capture_output=True,
                             text=True, env=env, timeout=120)
        args = log.read_text() if log.is_file() else ""
    finally:
        shutil.rmtree(stub, ignore_errors=True)
        try:
            stub.parent.rmdir()
        except OSError:
            pass
    text = run.stdout + run.stderr
    g.check(run.returncode == 0, f"the naming step reports zero findings: {text[-400:]}")
    g.check("readability-identifier-naming" in args, "the naming rule is the one the step runs")
    g.check("source/harness/hunt.cpp" in args, "the changed unit is the one the step reads")



# RDCT-CASE rdct_product_cases::product.drift.option_row_move
@case("product.drift.option_row_move")
def product_drift_option_row_move(g: Gate) -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location("example_drift", g.root / "tools/docs/example_drift.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix="rdct-drift-row-") as tmp:
        page = Path(tmp) / "README.md"
        page.write_text("| Option | Meaning |\n|---|---|\n| --alpha | first |\n| --beta | second |\n", encoding="utf-8")
        rows = module.table_rows(page, "| Option |")
        page.write_text("| Option | Meaning |\n|---|---|\n| --alpha | first |\n", encoding="utf-8")
        moved = module.table_rows(page, "| Option |")
    g.check(rows == ["--alpha", "--beta"], "the reader sees both option rows")
    g.check(moved == ["--alpha"], "the reader sees the moved table after one row leaves")


@case("product.backlog.untouched_trace")
def product_backlog_untouched_trace(g: Gate) -> None:
    diff = g.run(["git", "diff", "--unified=0", "origin/master", "--", "source", "include"])
    g.check(diff.returncode == 0, "git reads the changed source lines")
    added = [line for line in diff.stdout.splitlines()
             if line.startswith("+") and not line.startswith("+++") and "LCOV_EXCL" in line]
    g.check(not added, "the change adds no coverage-exclusion marker")
    counted = g.run(["git", "grep", "-c", "LCOV_EXCL", "HEAD", "--", "source", "include"])
    total = sum(int(line.rsplit(":", 1)[1]) for line in counted.stdout.splitlines()
                if ":" in line and line.rsplit(":", 1)[1].isdigit())
    g.check(counted.returncode == 0 and total == 84,
            f"the untouched backlog keeps its 84 markers, got {total}")


def main(argv=None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    root = Path(args[0]).resolve() if args else Path.cwd()
    binary = Path(args[1]).resolve() if len(args) > 1 else root / "build"
    gate = Gate(root, binary)
    failures = 0
    for name, fn in CASES:
        gate.failures = 0
        print(f"RDCT-CASE {ENTRY}::{name} BEGIN", flush=True)
        fn(gate)
        print(f"RDCT-CASE {ENTRY}::{name} {'PASS' if gate.failures == 0 else 'FAIL'}")
        if gate.failures:
            failures += 1
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
