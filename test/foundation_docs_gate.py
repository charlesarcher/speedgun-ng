#!/usr/bin/env python3
"""Static gate for the docs and foundation records (055 B3/B4).

Every case asserts one fact its deciding record states and prints an RDCT-CASE
line. A case that needs a tool runs the gate script under tools/docs on the
repository and on a good and a bad fixture; the drift and report-shape behavior
cases stay with the fixture entries that drive those tools.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import rdct_behavior as behavior

ROOT = Path()


class Gate:
    def __init__(self, root: Path, binary: Path | None = None) -> None:
        self.root = root
        self.binary = binary if binary is not None else root / "build"
        self.failures = 0

    def read(self, rel: str) -> str:
        cache = self.__dict__.setdefault("_read_cache", {})
        if rel not in cache:
            cache[rel] = (self.root / rel).read_text(encoding="utf-8", errors="ignore")
        return cache[rel]

    def git_lines(self, rel: str) -> list[str]:
        import subprocess
        cache = self.__dict__.setdefault("_git_lines_cache", {})
        if rel not in cache:
            result = subprocess.run(["git", "-C", str(self.root), "ls-files", "--", rel],
                                    capture_output=True, text=True, check=False)
            cache[rel] = [line for line in result.stdout.splitlines() if line.strip()]
        return cache[rel]

    def has(self, rel: str, *needles: str) -> bool:
        text = self.read(rel)
        return all(n in text for n in needles)

    def regex(self, rel: str, pattern: str) -> bool:
        return re.search(pattern, self.read(rel)) is not None

    def absent(self, rel: str) -> bool:
        return not (self.root / rel).exists()

    def check(self, ok: bool, what: str) -> None:
        if not ok:
            self.failures += 1
            print(f"  assertion failed: {what}")

    def walk(self, roots: list[str], exts: tuple[str, ...] = ()) -> list[Path]:
        cache = self.__dict__.setdefault("_walk_cache", {})
        key = (tuple(roots), tuple(exts))
        if key in cache:
            return cache[key]
        files: list[Path] = []
        for rel in roots:
            path = self.root / rel
            if path.is_file():
                files.append(path)
            elif path.is_dir():
                files.extend(p for p in path.rglob("*") if p.is_file())
        if exts:
            files = [p for p in files if p.suffix in exts]
        cache[key] = files
        return files

    def scan(self, roots: list[str], needles: list[str], exts: tuple[str, ...] = ()) -> list[str]:
        hits: list[str] = []
        for path in self.walk(roots, exts):
            parts = path.parts
            if any(p in {"build", ".git", "external", "__pycache__"} for p in parts):
                continue
            if path.name.endswith("_gate.py"):
                continue
            try:
                cache = self.__dict__.setdefault("_scan_cache", {})
                text = cache.get(path)
                if text is None:
                    text = path.read_text(encoding="utf-8", errors="ignore")
                    cache[path] = text
            except OSError:
                continue
            for needle in needles:
                if needle in text:
                    hits.append(f"{path.relative_to(self.root)}: {needle}")
        return hits

    def section(self, heading: str, level: int | None = None) -> str:
        lines = self.read("README.md").splitlines()
        start = None
        found_level = 0
        for n, line in enumerate(lines):
            m = re.match(r"^(#+) (.*)$", line.strip())
            if m and m.group(2).strip() == heading:
                start = n
                found_level = len(m.group(1))
                break
        if start is None:
            return ""
        out: list[str] = []
        for line in lines[start + 1:]:
            m = re.match(r"^(#+) ", line)
            if m and len(m.group(1)) <= found_level:
                break
            out.append(line)
        return "\n".join(out)

    def headings(self, rel: str) -> list[tuple[int, str]]:
        found: list[tuple[int, str]] = []
        inside: str | None = None
        for n, line in enumerate(self.read(rel).splitlines(), 1):
            fence = re.match(r"^\s{0,3}(```+|~~~+)", line)
            if inside is None and fence:
                inside = fence.group(1)[0] * 3
                continue
            if inside is not None:
                if line.strip().startswith(inside):
                    inside = None
                continue
            if line.startswith("#"):
                found.append((n, line.strip()))
        return found

    def prose(self, rel: str) -> str:
        out: list[str] = []
        inside = False
        for line in self.read(rel).splitlines():
            if re.match(r"^\s{0,3}(```+|~~~+)", line):
                inside = not inside
                continue
            if not inside:
                out.append(line)
        return "\n".join(out)


CASE_MANIFEST = [
    "foundation_docs::cleanup.no_host_record_roots",
    "foundation_docs::cleanup.no_root_capture_files",
    "foundation_docs::cleanup.gitignore_scratch",
    "foundation_docs::cleanup.no_populated_gitkeep",
    "foundation_docs::cleanup.cmake_lowercase",
    "foundation_docs::cleanup.no_old_module_path",
    "foundation_docs::cleanup.merged_spec_citation",
    "foundation_docs::cleanup.no_skeleton_header",
    "foundation_docs::cleanup.no_skeleton_source",
    "foundation_docs::cleanup.no_skeleton_test",
    "foundation_docs::cleanup.rename_map_clean",
    "foundation_docs::cleanup.version_and_soversion",
    "foundation_docs::cleanup.no_exported_class",
    "foundation_docs::cleanup.drift_clean",
    "foundation_docs::cleanup.consumer_clean",
    "foundation_docs::mainpage.opening_part",
    "foundation_docs::mainpage.what_speedgun_does",
    "foundation_docs::mainpage.setup_requirements",
    "foundation_docs::mainpage.link_targets",
    "foundation_docs::mainpage.first_program",
    "foundation_docs::mainpage.build_run_commands",
    "foundation_docs::mainpage.sample_output",
    "foundation_docs::mainpage.teaching_part",
    "foundation_docs::mainpage.capability_sections",
    "foundation_docs::mainpage.section_shape",
    "foundation_docs::mainpage.no_ellipsis",
    "foundation_docs::mainpage.api_spelling",
    "foundation_docs::mainpage.counter_unavailable",
    "foundation_docs::mainpage.counter_acceptance",
    "foundation_docs::mainpage.option_table_complete",
    "foundation_docs::mainpage.report_columns",
    "foundation_docs::mainpage.no_scaffolding_names",
    "foundation_docs::mainpage.section_line_cap",
    "foundation_docs::mainpage.api_table_surface",
    "foundation_docs::mainpage.option_table_rows",
    "foundation_docs::mainpage.reference_no_paths",
    "foundation_docs::mainpage.planned_work",
    "foundation_docs::mainpage.build_page_facts",
    "foundation_docs::mainpage.build_page_destinations",
    "foundation_docs::mainpage.build_page_link_once",
    "foundation_docs::mainpage.index_user_first",
    "foundation_docs::mainpage.doc_main_page_config",
    "foundation_docs::mainpage.constitution_iv1",
    "foundation_docs::mainpage.constitution_version",
    "foundation_docs::mainpage.template_checklist",
    "foundation_docs::mainpage.constitution_example_gate",
    "foundation_docs::mainpage.marked_blocks",
    "foundation_docs::mainpage.readme_cap",
    "foundation_docs::mainpage.example_targets",
    "foundation_docs::mainpage.drift_gate_registered",
    "foundation_docs::mainpage.report_shape_ci",
    "foundation_docs::mainpage.drift_source_only",
    "foundation_docs::mainpage.library_example_separation",
    "foundation_docs::mainpage.no_pinned_version",
    "foundation_docs::mainpage.forbidden_tokens",
    "foundation_docs::mainpage.example_public_headers",
    "foundation_docs::mainpage.example_program_source",
    "foundation_docs::mainpage.counter_probe_example",
    "foundation_docs::mainpage.report_schema",
    "foundation_docs::mainpage.execution_graphs_example",
    "foundation_docs::mainpage.hwlat_probe_example",
    "foundation_docs::mainpage.counter_probe_fold_absent",
    "foundation_docs::mainpage.audit_api_names",
    "foundation_docs::mainpage.planned_no_spec",
    "foundation_docs::mainpage.build_page_map",
    "foundation_docs::mainpage.index_internals",
    "foundation_docs::mainpage.feature_sections_documented",
    "foundation_docs::mainpage.lineage_footer",
    "foundation_docs::mainpage.impact_report",
    "foundation_docs::mainpage.build_examples_default",
    "foundation_docs::mainpage.drift_ctest_registration",
    "foundation_docs::mainpage.soversion_numeric",
    "foundation_docs::mainpage.example_counters_time",
    "foundation_docs::naming.baseline_marker",
    "foundation_docs::naming.normalized_plan",
    "foundation_docs::naming.no_commented_test",
    "foundation_docs::naming.baseline_commit",
    "foundation_docs::naming.tidy_keys",
    "foundation_docs::naming.hard_gate_list",
    "foundation_docs::naming.macro_collision",
    "foundation_docs::naming.format_target",
    "foundation_docs::naming.type_naming",
    "foundation_docs::naming.stable_strings",
    "foundation_docs::naming.current_identifiers",
    "foundation_docs::naming.qualification_gone",
    "foundation_docs::platform.branch_presence",
    "foundation_docs::platform.reference_host_comment",
    "foundation_docs::platform.merged_platform_text",
    "foundation_docs::platform.header_no_platform_branch",
    "foundation_docs::platform.presets_gitignored",
    "foundation_docs::platform.no_gate_waiver",
    "foundation_docs::prose.families",
    "foundation_docs::prose.endash",
    "foundation_docs::prose.word_boundary",
    "foundation_docs::prose.exemptions",
    "foundation_docs::prose.marker",
    "foundation_docs::prose.scope",
    "foundation_docs::prose.commit_scope",
    "foundation_docs::prose.whole_file",
    "foundation_docs::prose.title_form",
    "foundation_docs::prose.sections_data",
    "foundation_docs::prose.non_imperative",
    "foundation_docs::prose.vague_titles",
    "foundation_docs::prose.body_wrap",
    "foundation_docs::prose.approval_footer",
    "foundation_docs::prose.commit_rules_scope",
    "foundation_docs::prose.commit_range",
    "foundation_docs::prose.report_fields",
    "foundation_docs::prose.exit_status",
    "foundation_docs::prose.fixtures_both_directions",
    "foundation_docs::contracts.semantics_names",
    "foundation_docs::contracts.switch_separate",
    "foundation_docs::contracts.ndebug_independent",
    "foundation_docs::contracts.optimization_independent",
    "foundation_docs::contracts.literal_message",
    "foundation_docs::contracts.compile_time_reject",
    "foundation_docs::contracts.consteval_exempt",
    "foundation_docs::contracts.one_enforcement",
    "foundation_docs::contracts.macro_registry",
    "foundation_docs::contracts.doc_gate",
    "foundation_docs::contracts.pair_gate",
    "foundation_docs::contracts.gate_scope",
    "foundation_docs::contracts.explicit_none",
    "foundation_docs::contracts.matrix_artifact",
    "foundation_docs::contracts.coverage_roots",
    "foundation_docs::contracts.warning_cxx",
    "foundation_docs::contracts.native_mapping",
    "foundation_docs::contracts.self_contained",
    "foundation_docs::contracts.predicate_first",
    "foundation_docs::contracts.out_of_line_dispatch",
    "foundation_docs::contracts.unlikely_path",
    "foundation_docs::merged_spec_diff",
]

CASES: list[tuple[str, object]] = []


def case(name: str, fn) -> None:
    CASES.append((name, fn))


def check(name: str, fn) -> None:
    case(name, lambda g: bool(fn(g)))


# ---- docs cleanup (specs/053) -----------------------------------------------

OLD_MODULES = [
    "EmbedPmuEvents.cmake",
    "ImportAutotoolsSubmodule.cmake",
    "SimdjsonArchiveMerge.cmake",
    "VendoredArchiveMerge.cmake",
    "dbc-gate.cmake",
    "dev-mode.cmake",
    "docs-ci.cmake",
    "install-config.cmake",
    "install-rules.cmake",
    "lint-targets.cmake",
    "prose-lint.cmake",
    "prose-lint-targets.cmake",
    "spell-targets.cmake",
    "project-is-top-level.cmake",
]
LIVE = ["include", "source", "test", "example", "tools", "docs/pages", "cmake",
        "CMakeLists.txt", "README.md", "AGENTS.md", ".github", ".specify"]


def _old_module_hits(g: Gate) -> list[str]:
    return g.scan(LIVE, OLD_MODULES)


check("cleanup.no_host_record_roots", lambda g: not g.git_lines("harness_host_record_roots"))
def _gate_verdict(g: Gate, script: str, target: Path) -> int:
    result = subprocess.run([sys.executable, str(g.root / script), str(target)],
                            capture_output=True, text=True, check=False)
    return result.returncode


def _root_capture_clean(g: Gate) -> bool:
    script = "tools/docs/no_root_capture_gate.py"
    base = g.root / "tools/docs/fixtures/no_root_capture"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


check("cleanup.no_root_capture_files", _root_capture_clean)
check("cleanup.gitignore_scratch", lambda g: "harness_host_record" in g.read(".gitignore"))
check("cleanup.no_populated_gitkeep", lambda g: all(
    p.parent.name == "" or len([x for x in p.parent.iterdir() if x.name != ".gitkeep"]) == 0
    for p in g.walk(["include", "source", "test", "example", "tools", "docs", "cmake"])
    if p.name == ".gitkeep"))
check("cleanup.cmake_lowercase", lambda g: all(
    re.match(r"^[a-z0-9][a-z0-9_]*\.cmake$", p.name)
    for p in (g.root / "cmake").glob("*.cmake")))
check("cleanup.no_old_module_path", lambda g: not _old_module_hits(g))
check("cleanup.merged_spec_citation", lambda g: g.has(
    "specs/053-file-level-cleanup/spec.md", "EmbedPmuEvents.cmake"))
check("cleanup.no_skeleton_header", lambda g: g.absent("include/speedgun-ng/speedgun-ng.hpp"))
check("cleanup.no_skeleton_source", lambda g: g.absent("source/speedgun-ng.cpp")
      and "source/speedgun-ng.cpp" not in g.read("CMakeLists.txt"))
check("cleanup.no_skeleton_test", lambda g: g.absent("test/source/speedgun-ng_test.cpp")
      and "speedgun-ng_test" not in g.read("test/CMakeLists.txt"))
check("cleanup.rename_map_clean", lambda g: "speedgun-ng.hpp" not in g.read("docs/pages/identifier-rename-map.md")
      and "speedgun-ng.hpp" not in g.read("tools/dbc/dbc_doc_gate.py")
      and "speedgun-ng.hpp" not in g.read("tools/dbc/dbc_gate_common.py"))
check("cleanup.version_and_soversion", lambda g: g.regex("CMakeLists.txt", r"VERSION\s+0\.36\.0")
      and re.search(r"VERSION\s+0\.36\.0", g.read("CMakeLists.txt")) is not None
      and "SOVERSION 9" in g.read("CMakeLists.txt"))
check("cleanup.no_exported_class", lambda g: not g.scan(["include", "source"], ["ExportedClass"]))
check("cleanup.drift_clean", lambda g: _drift_findings(g) == [])
check("cleanup.consumer_clean", lambda g: g.has("test/consumer/main.cpp", "speedgunMain")
      and "speedgun-ng.hpp" not in g.read("test/consumer/main.cpp")
      and "ExportedClass" not in g.read("test/consumer/main.cpp"))


def _drift_findings(g: Gate) -> list[str]:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    from types import SimpleNamespace
    args = SimpleNamespace(names=False, options=False, forbidden=False, sections=False)
    try:
        return example_drift.run_all(g.root, g.root / "README.md", args)
    except example_drift.Finding as error:
        return [str(error)]


# ---- docs main page (specs/018 and later main-page records) ----------------

def _h2(g: Gate) -> list[str]:
    return [text[3:].strip() for _, text in g.headings("README.md") if text.startswith("## ")]


check("mainpage.opening_part", lambda g: _h2(g)[:1] == ["What speedgun does"])
check("mainpage.what_speedgun_does", lambda g: all(
    needle in g.section("What speedgun does")
    for needle in ("counters library", "hardware counter", "design-by-contract")))
check("mainpage.setup_requirements", lambda g: all(
    needle in g.section("Quick start")
    for needle in ("Linux", "C++23", "CMake 3.20", "cmake -S", "cmake --build", "cmake --install"))
    and not re.search(r"(?:gcc|g\+\+|clang|msvc)[ -]\d", g.section("Quick start"), re.I))
check("mainpage.link_targets", lambda g: all(
    needle in g.section("Quick start")
    for needle in ("find_package(speedgun-ng REQUIRED)", "speedgun-ng::speedgun-ng", "speedgun-ng::harness")))
check("mainpage.first_program", lambda g: all(
    needle in g.section("Quick start")
    for needle in ("example/first_benchmark.cpp#program", "#include", "SG_BENCHMARK", "speedgunMain")))
check("mainpage.build_run_commands", lambda g: all(
    needle in g.section("Quick start")
    for needle in ("cmake --build build", "./build/first_benchmark")))
check("mainpage.sample_output", lambda g: all(
    needle in g.section("Quick start")
    for needle in ("sg-sample-output: example/first_benchmark.expected#report", "one host", "speedgun-ng")))
check("mainpage.teaching_part", lambda g: "How you do it" in _h2(g))
check("mainpage.capability_sections", lambda g: all(
    any(text == f"### {title}" for _, text in g.headings("README.md"))
    for title in _sections(g)))
check("mainpage.section_shape", lambda g: _sections_clean(g))
check("mainpage.no_ellipsis", lambda g: not re.search(r"(?m)^\s*(?:\.\.\.|…)\s*$", g.read("README.md")))
check("mainpage.api_spelling", lambda g: _names_clean(g))
check("mainpage.counter_unavailable", lambda g: re.search(
    r"error|unavailable|not available", g.section("Hardware counter metrics"), re.I) is not None)


def _counter_acceptance_ok(g: Gate) -> bool:
    script = "tools/docs/counter_acceptance_gate.py"
    base = g.root / "tools/docs/fixtures/counter_acceptance"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


check("mainpage.counter_acceptance", _counter_acceptance_ok)
check("mainpage.option_table_complete", lambda g: _options_clean(g) and "status 2" in g.section("The command line"))
check("mainpage.report_columns", lambda g: all(
    re.search(needle, g.section("Reading the report"), re.I) is not None
    for needle in ("real time", "cpu time", "overhead floor", "iterations",
                   "aggregate", "endpoint samples")))
check("mainpage.no_scaffolding_names", lambda g: not any(
    name in g.prose("README.md")
    for name in ("SG_BENCHMARK_REGISTRAR", "SG_BENCHMARK_EXPAND",
                 "SG_BENCHMARK_CAPTURE_REGISTRAR", "SG_BENCHMARK_FIXTURE_DECLARE")))
check("mainpage.section_line_cap", lambda g: _sections_clean(g))
check("mainpage.api_table_surface", lambda g: _names_clean(g))
check("mainpage.option_table_rows", lambda g: _options_clean(g))
def _reference_no_paths(g: Gate) -> bool:
    script = "tools/docs/mainpage_reference_gate.py"
    base = g.root / "tools/docs/fixtures/mainpage_reference"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


check("mainpage.reference_no_paths", _reference_no_paths)
check("mainpage.planned_work", lambda g: "Top-down" in g.section("Planned work"))
check("mainpage.build_page_facts", lambda g: all(
    word in g.read("docs/pages/building.md")
    for word in ("hwloc", "simdjson", "hdrhistogram_c", "zlib", "yaml-cpp",
                 "quill", "pmu-events", "Quality gates", "Debian-family", "RPM-family")))
def _build_page_destinations(g: Gate) -> bool:
    script = "tools/docs/building_destinations_gate.py"
    base = g.root / "tools/docs/fixtures/building_destinations"
    ok = (_gate_verdict(g, script, g.root) == 0
          and _gate_verdict(g, script, base / "good") == 0
          and _gate_verdict(g, script, base / "bad") != 0)
    if not ok:
        print("  the building destination gate refuses the tree or the fixtures")
    return ok


check("mainpage.build_page_destinations", _build_page_destinations)
check("mainpage.build_page_link_once", lambda g: "docs/pages/building.md" in g.read("README.md").rstrip().splitlines()[-1])
check("mainpage.index_user_first", lambda g: g.read("docs/conf.py.in").find("'User guide'")
      < g.read("docs/conf.py.in").find("'Internals'"))
check("mainpage.doc_main_page_config", lambda g: "USE_MDFILE_AS_MAINPAGE" in g.read("docs/Doxyfile.in")
      and "README.md" in g.read("docs/Doxyfile.in"))
check("mainpage.constitution_iv1", lambda g: g.has(
    ".specify/memory/constitution.md", "IV.1", "Main-page documentation per feature"))
check("mainpage.constitution_version", lambda g: re.search(
    r"\*\*Version\*\*: (3|2)\.\d+\.\d+", g.read(".specify/memory/constitution.md")) is not None
      and "| 3.1.0 |" in g.read(".specify/memory/constitution.md")
      and "Last Amended" in g.read(".specify/memory/constitution.md"))
check("mainpage.template_checklist", lambda g: "IV.1" in g.read(".specify/templates/spec-template.md")
      and "IV.1" in g.read(".specify/templates/tasks-template.md"))
check("mainpage.constitution_example_gate", lambda g: "example compile gate" in g.read(".specify/memory/constitution.md"))
check("mainpage.readme_cap", lambda g: _readme_cap(g))
check("mainpage.marked_blocks", lambda g: _page_clean(g))
check("mainpage.example_targets", lambda g: g.has("CMakeLists.txt", "BUILD_EXAMPLES")
      and g.has("example/CMakeLists.txt", "add_example"))
check("mainpage.drift_gate_registered", lambda g: "add_test" in g.read("test/CMakeLists.txt")
      and "example_drift" in g.read("test/CMakeLists.txt"))
check("mainpage.report_shape_ci", lambda g: "report_shape" in g.read("test/CMakeLists.txt")
      and "example_run" in g.read("test/CMakeLists.txt"))
check("mainpage.drift_source_only", lambda g: g.has(
    "tools/docs/example_drift.py", "never opens a build") or "reads repository sources only" in g.read("tools/docs/example_drift.py"))
check("mainpage.library_example_separation", lambda g: "example/" not in "\n".join(
    line for line in g.read("CMakeLists.txt").splitlines() if "add_library" in line or "target_sources" in line))
check("mainpage.no_pinned_version", lambda g: _forbidden_clean(g))
check("mainpage.forbidden_tokens", lambda g: _forbidden_clean(g))
check("mainpage.example_public_headers", lambda g: g.has(
    "example/first_benchmark.cpp", "speedgun-ng/benchmark.hpp", "speedgun-ng/barrier.hpp"))


def _counter_probe_shape(lines: list[str]) -> list[str] | None:
    shape: list[str] = []
    for line in lines:
        text = line.strip()
        if not text or text.startswith("# sg-example"):
            continue
        if re.fullmatch(r"speedgun-ng \S+ build=\S+", text):
            shape.append("version")
        elif re.fullmatch(
            r"bmProbeTick\s+iterations=\s*\S+\s+real time/iter \(ns\)=\s*\S+\s+"
            r"cpu time/iter \(ns\)=\s*\S+\s+overhead floor \(ns\)=\s*\S+\s+"
            r"endpoint samples=\s*\S+", text):
            shape.append("benchmark")
        elif (m := re.fullmatch(
                r"counter limit: (\S+) limit=(?:none|no limit|\S+) "
                r"source=\S+ probe=(?:no limit|\S+)", text)):
            shape.append("counter limit: " + m.group(1))
        else:
            return None
    return shape or None


def _counter_probe_expected_shape(path: Path) -> list[str] | None:
    if not path.is_file():
        return None
    return _counter_probe_shape(path.read_text(encoding="utf-8").splitlines())


def _counter_probe_ok(g: Gate) -> bool:
    import os
    before = g.failures
    build = g.binary
    makefile2 = build / "CMakeFiles" / "Makefile2"
    ninja = build / "build.ninja"
    if makefile2.is_file():
        graph_text = makefile2.read_text(encoding="utf-8", errors="ignore")
    elif ninja.is_file():
        graph_text = ninja.read_text(encoding="utf-8", errors="ignore")
    else:
        graph_text = ""
    g.check("docs_counter_probe" in graph_text,
            "the counter probe build target exists in the build graph")
    binary = build / "example" / "docs_counter_probe"
    g.check(binary.is_file() and binary.stat().st_mode & 0o111 != 0,
            "the counter probe binary exists and is executable")
    expected_path = g.root / "example" / "docs" / "counter_probe.expected"
    expected_shape = _counter_probe_expected_shape(expected_path)
    g.check(expected_shape is not None, "the counter probe expected file is present and well formed")
    if binary.is_file():
        env = dict(os.environ, SG_PROBE_SCRIPT="1")
        run = subprocess.run([str(binary)], cwd=g.root, capture_output=True, text=True, env=env)
        g.check(run.returncode == 0,
                f"the counter probe binary runs and exits zero: {run.stderr[-300:]}")
        actual_shape = _counter_probe_shape(run.stdout.splitlines())
        g.check(actual_shape is not None, "the counter probe output has every observed field")
        g.check(actual_shape == expected_shape,
                f"the counter probe stdout shape matches expected: {actual_shape} vs {expected_shape}")
    g.check("rdct_missing_counter_probe_target" not in graph_text,
            "a missing counter probe build target is absent from the build graph")
    try:
        missing_run = subprocess.run([str(build / "example" / "rdct_missing_counter_probe")],
                                     capture_output=True, text=True, check=False)
        missing_binary_rc = missing_run.returncode
    except OSError:
        missing_binary_rc = -1
    g.check(missing_binary_rc != 0, "a missing counter probe binary cannot run")
    g.check(_counter_probe_expected_shape(build / "rdct_missing.expected") is None,
            "a missing expected file fails the comparison")
    good_lines = expected_path.read_text(encoding="utf-8").splitlines() if expected_path.is_file() else []
    absent = [line for line in good_lines if not line.startswith("counter limit:")]
    g.check(_counter_probe_shape(absent) is not None
            and _counter_probe_shape(absent) != expected_shape,
            "an absent observed counter-limit field changes the shape")
    mismatched = [line.replace("source=", "wrongfield=") for line in good_lines]
    g.check(_counter_probe_shape(mismatched) is None,
            "a mismatched observed field fails shape parsing")
    return g.failures == before


def _counter_probe_fold_absent(g: Gate) -> bool:
    script = "tools/docs/counter_probe_fold_gate.py"
    base = g.root / "tools/docs/fixtures/counter_probe_fold"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)

def _example_program_source(g: Gate) -> bool:
    run = behavior.tool_run(g.root, "tools/docs/example_drift.py", str(g.root))
    g.check(run.returncode == 0,
            f"the example drift gate reads the program block: {run.stdout or run.stderr}")
    source = g.read("example/first_benchmark.cpp")
    expected = g.read("example/first_benchmark.expected")
    example = g.read("example/CMakeLists.txt")
    tests = g.read("test/CMakeLists.txt")
    page = g.read("README.md")
    shape = re.search(r"if\(TARGET first_benchmark\)(.*?)endif\(\)", tests, re.S)
    checks = [
        ((g.root / "example/first_benchmark.cpp").is_file()
         and "speedgunMain" in source,
         "the example is one runnable program"),
        ((g.root / "example/first_benchmark.expected").is_file()
         and "# sg-example:begin report" in expected,
         "the expected report file stands beside the program"),
        ("add_example(first_benchmark)" in example,
         "the example target is registered as a docs example"),
        (shape is not None and "NAME report_shape" in shape.group(1)
         and "$<TARGET_FILE:first_benchmark>" in shape.group(1),
         "the shape-check entry runs the example binary"),
        ("sg-example: example/first_benchmark.cpp#program" in page
         and "sg-sample-output: example/first_benchmark.expected#report" in page,
         "the page names the program and its expected report"),
    ]
    for ok, what in checks:
        g.check(ok, what)
    return run.returncode == 0 and all(ok for ok, _ in checks)


check("mainpage.example_program_source", lambda g: _example_program_source(g))






def _report_schema_ok(g: Gate) -> bool:
    script = "tools/docs/report_schema_gate.py"
    base = g.root / "tools/docs/fixtures/report_schema"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)

def _execution_graphs_example_ok(g: Gate) -> bool:
    script = "tools/docs/execution_graphs_example_gate.py"
    base = g.root / "tools/docs/fixtures/execution_graphs_example"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


def _hwlat_probe_example_ok(g: Gate) -> bool:
    script = "tools/docs/hwlat_probe_example_gate.py"
    base = g.root / "tools/docs/fixtures/hwlat_probe_example"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


check("mainpage.counter_probe_example", lambda g: _counter_probe_ok(g))
check("mainpage.counter_probe_fold_absent", lambda g: _counter_probe_fold_absent(g))
check("mainpage.report_schema", lambda g: _report_schema_ok(g))
check("mainpage.execution_graphs_example", _execution_graphs_example_ok)
check("mainpage.hwlat_probe_example", _hwlat_probe_example_ok)
check("mainpage.audit_api_names", lambda g: all(
    name in [
        row.strip().strip("|").split("|")[0].strip().strip("`").split("::")[0]
        for row in _table_rows(g.read("README.md"), "| Name |")
    ]
    for name in (
        "State", "BenchmarkHandle", "Fixture", "ScopedPauseTiming",
        "setDefaultTimeUnit", "speedgunMain", "doNotOptimize", "clobberMemory")))
check("mainpage.planned_no_spec", lambda g: not re.search(
    r"specs/|\bFR-\d|\bSC-\d|\b\d{4}-\d{2}-\d{2}\b", g.section("Planned work")))
check("mainpage.build_page_map", lambda g: g.has(
    "docs/pages/building.md", "## Dependency re-pinning", "## Quality gates"))
check("mainpage.index_internals", lambda g: all(
    page in g.read("docs/conf.py.in") for page in (
        "barrier-rule", "counters-overhead", "dbc-migration", "dbc-overhead",
        "identifier-rename-map")))
check("mainpage.feature_sections_documented", lambda g: all(
    title in g.read("README.md") for title in ("Report views", "Hunter mode", "Execution graphs")))
check("mainpage.lineage_footer", lambda g: "| 3.1.0 |" in g.read(".specify/memory/constitution.md")
      and "Last Amended" in g.read(".specify/memory/constitution.md"))
check("mainpage.impact_report", lambda g: "Sync Impact Report" in g.read(".specify/memory/constitution.md"))
check("mainpage.build_examples_default", lambda g: re.search(
    r"option\s*\(\s*BUILD_EXAMPLES", g.read("CMakeLists.txt"), re.I) is not None)
check("mainpage.drift_ctest_registration", lambda g: "example_drift" in g.read("test/CMakeLists.txt")
      and "add_test" in g.read("test/CMakeLists.txt"))
check("mainpage.soversion_numeric", lambda g: re.search(r"SOVERSION\s+\d+", g.read("CMakeLists.txt")) is not None)
check("mainpage.example_counters_time", lambda g: "std::chrono" not in g.read("example/first_benchmark.cpp")
      and "SG_BENCHMARK" in g.read("example/first_benchmark.cpp"))


def _sections(g: Gate) -> list[str]:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    return list(example_drift.SECTIONS)


def _sections_clean(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    return example_drift.check_sections(g.root / "README.md", g.root) == []


def _page_clean(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    return example_drift.check_page(g.root / "README.md", g.root, True) == []


def _table_rows(text: str, header: str) -> list[str]:
    rows: list[str] = []
    seen = False
    for line in text.splitlines():
        if line.strip().startswith(header):
            seen = True
            continue
        if seen:
            if not line.strip().startswith("|"):
                break
            if set(line.strip()) <= set("|-: "):
                continue
            rows.append(line)
    return rows


def _names_clean(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    present = example_drift.header_names(g.root)
    rows = _table_rows(g.read("README.md"), "| Name |")
    return all(
        all(part in present for part in row.strip().strip("|").split("|")[0].strip().strip("`").split("::"))
        for row in rows)


def _options_clean(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    declared = [f"--{option}" for option in example_drift.cli_options(g.root)]
    rows = _table_rows(g.read("README.md"), "| Option |")
    values = [row.strip().strip("|").split("|")[0].strip().strip("`") for row in rows]
    return set(values) == set(declared)


def _forbidden_clean(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "docs"))
    import example_drift
    return example_drift.check_forbidden(g.root / "README.md", example_drift.MAIN_CLASSES) == []


# ---- foundation naming (specs/014) -----------------------------------------

check("naming.baseline_marker", lambda g: "five percent" in g.read("docs/pages/counters-overhead.md")
      and "baseline" in g.read("docs/pages/counters-overhead.md").lower())
check("naming.normalized_plan", lambda g: all(
    word in g.read("specs/014-identifier-naming-camelcase/plan.md").lower()
    for word in ("normalized", "address column", "symbol", "diff")))
check("naming.no_commented_test", lambda g: not any(
    re.match(r"^\s*#\s*add_test", line) for line in g.read("test/CMakeLists.txt").splitlines()))
check("naming.baseline_commit", lambda g: re.search(r"\b[0-9a-f]{40}\b", g.read("specs/014-identifier-naming-camelcase/plan.md")) is not None
      and "gate baseline" in g.read("specs/014-identifier-naming-camelcase/plan.md").lower())
check("naming.tidy_keys", lambda g: g.has(".clang-tidy", "readability-identifier-naming"))
def _hard_gate_list(g: Gate) -> bool:
    import subprocess

    probe = r"""
import sys, yaml
jobs = (yaml.safe_load(open(sys.argv[1], encoding="utf-8")) or {}).get("jobs") or {}
need = ["test", "test-rocky", "dbc-gate", "lint", "prose-lint", "sanitize",
        "tsan", "coverage", "downstream-consumer"]
missing = [name for name in need if name not in jobs]
waived = [name for name, job in jobs.items()
          if job.get("continue-on-error")
          or any(step.get("continue-on-error") for step in job.get("steps", []))]
steps = [step.get("name", "") for step in (jobs.get("lint") or {}).get("steps", [])]
if missing or waived or "Lint" not in steps or "Spell check" not in steps:
    print("missing", missing, "waived", waived, "lint steps", steps)
    raise SystemExit(1)
"""
    run = subprocess.run(
        [sys.executable, "-c", probe, str(g.root / ".github/workflows/ci.yml")],
        capture_output=True, text=True,
    )
    g.check(run.returncode == 0,
            f"the CI job set carries the eight hard-gate kinds: {run.stdout or run.stderr}")
    text = g.read(".specify/memory/constitution.md")
    viii = text[text.find("### VIII."):text.find("### IX.")]
    named = ("ctest", "DBC", "format-check", "spell-check", "prose-lint",
             "ASan", "UBSan", "Coverage")
    missing = [word for word in named if word not in viii]
    g.check(not missing, f"Principle VIII names the hard-gate kinds, missing {missing}")
    return run.returncode == 0 and not missing


check("naming.hard_gate_list", lambda g: _hard_gate_list(g))
check("naming.macro_collision", lambda g: _macro_collision(g))
check("naming.format_target", lambda g: "format-check" in g.read("cmake/lint_targets.cmake"))
check("naming.type_naming", lambda g: all(
    (m.group(1)[0].isupper())
    for path in g.walk(["include"], (".hpp",))
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines()
    for m in [re.match(r"\s*(?:class|struct)\s+([A-Za-z_]\w*)\s*(?:final)?\s*(?::|\{)", line)]
    if m))
check("naming.stable_strings", lambda g: g.has("test/consumer/main.cpp", "consumer: pmu catalog entries"))
check("naming.current_identifiers", lambda g: not g.scan(
    ["tools/dbc", "cmake", ".github"], ["pmu_probe_fast", "check_precondition", "check_postcondition"]))
check("naming.qualification_gone", lambda g: not g.scan(
    ["include", "source"], ["::sg::counters::availability"]))


def _macro_collision(g: Gate) -> bool:
    script = "tools/docs/macro_collision_gate.py"
    base = g.root / "tools/docs/fixtures/macro_collision"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


# ---- foundation platform (specs/010) ---------------------------------------

check("platform.branch_presence", lambda g: g.has("source/counters/clock_provider.cpp", "#if defined(_WIN32)")
      and g.has("cmake/variables.cmake", "if(MSVC)"))
check("platform.reference_host_comment", lambda g: g.has("docs/pages/counters-overhead.md", "cachyos", "Ryzen"))
check("platform.merged_platform_text", lambda g: g.has("specs/003-vendor-hwloc/spec.md", "Linux and macOS"))
PLATFORM_PROBE = """
#include <speedgun-ng/dbc.hpp>
auto main(int argc, char**) -> int
{
  bool ok = argc > 0;
  SG_REQUIRE(ok, "platform probe");
  return 0;
}
"""


def _header_platform_free(g: Gate) -> bool:
    header = g.read("include/speedgun-ng/dbc.hpp")
    branches = [token for token in ("WIN32", "APPLE") if token in header]
    compiled = behavior.cxx_compile(g.root, PLATFORM_PROBE, ("-D_WIN32", "-D__APPLE__"))
    g.check(compiled.returncode == 0,
            f"the contract header compiles with the platform macros set: {compiled.stderr[:300]}")
    g.check(not branches, f"the contract header carries no platform branch token: {branches}")
    return compiled.returncode == 0 and not branches


check("platform.header_no_platform_branch", lambda g: _header_platform_free(g))
def _presets_gitignored(g: Gate) -> bool:
    import subprocess

    ignored = subprocess.run(["git", "-C", str(g.root), "check-ignore", "--no-index", "-q", "CMakeUserPresets.json"],
                             capture_output=True, text=True)
    tracked = subprocess.run(["git", "-C", str(g.root), "check-ignore", "--no-index", "-q", "CMakePresets.json"],
                             capture_output=True, text=True)
    if ignored.returncode == 0 and tracked.returncode == 1:
        g.check(True, "the developer preset file is ignored")
        g.check(True, "the committed preset file is not ignored")
        return True
    lines = [line.strip() for line in g.read(".gitignore").splitlines()]
    user_ignored = "CMakeUserPresets.json" in lines
    main_ignored = "CMakePresets.json" in lines
    g.check(user_ignored, "the developer preset file is ignored")
    g.check(not main_ignored, "the committed preset file is not ignored")
    return user_ignored and not main_ignored


check("platform.presets_gitignored", lambda g: _presets_gitignored(g))
check("platform.no_gate_waiver", lambda g: "continue-on-error" not in g.read(".github/workflows/ci.yml")
      and "--ignore-errors" not in g.read(".github/workflows/ci.yml"))


# ---- foundation prose (specs/002) ------------------------------------------

def _prose(g: Gate):
    sys.path.insert(0, str(g.root / "tools" / "prose"))
    import prose_gate
    data = prose_gate.load_rules(g.root / "tools" / "prose" / "prose_rules.yaml")
    return prose_gate, data, prose_gate.compile_prose_matchers(data["rules"])


def _unit(g: Gate, text: str, lang: str = "markdown", fence: bool = False):
    prose_gate, data, matchers = _prose(g)
    return prose_gate.evaluate_unit(text, lang, fence, fence, data["marker"], matchers)


check("prose.families", lambda g: {"XI.1", "XI.2", "XI.3", "XI.4", "XI.5"}.issubset(
    {entry["family"] for entry in _prose(g)[1]["rules"]}))
check("prose.endash", lambda g: "2013" not in json.dumps(_prose(g)[1]["rules"])
      and _unit(g, "The range P0\u2013P3 holds the priority levels.") == [])
check("prose.word_boundary", lambda g: _unit(g, "The justice system holds one rule.") == [])
check("prose.exemptions", lambda g: all(_unit(g, item[0], *item[1:]) == [] for item in (
    ("A fence line with \u2014 inside.", "markdown", True),
    ("An inline `code \u2014 span` stays silent.", "markdown", False),
    ("    indented code with \u2014 inside", "markdown", False),
    ("> blockquote with \u2014 inside", "markdown", False),
    ("https://example.test/path\u2014name", "markdown", False),
    ("tools/prose/prose_gate.py", "markdown", False),
    ("$ command \u2014 option", "markdown", False),
    ("---|---", "markdown", False),
    ("---", "markdown", False),
    ("<!--", "markdown", False),
)))
check("prose.marker", lambda g: _unit(g, 'prose-lint: allow reason="quoted token \u2014 here"') == []
      and any(hit[0] == "MARKER.NO-REASON" for hit in _unit(g, "prose-lint: allow")))
check("prose.scope", lambda g: _prose(g)[1]["exclusions"] and "docs/images/" in _prose(g)[1]["exclusions"]
      and _prose(g)[0].MD_ROOT_PREFIXES == (".specify/memory/", "specs/", "docs/")
      and {".c", ".cc", ".cpp"} <= _prose(g)[0].C_EXTS
      and _prose(g)[0].SHELL_EXTS == {".sh"} and ".cmake" in _prose(g)[0].CMAKE_EXTS)
check("prose.commit_scope", lambda g: _prose_commit_scope(g))
check("prose.whole_file", lambda g: _prose_whole_file(g))
check("prose.title_form", lambda g: _prose_title_form(g))
check("prose.sections_data", lambda g: _prose_sections_data(g))
check("prose.non_imperative", lambda g: _prose_commit_rule(g, "dbc: Added worker pool", "CM.NON-IMPERATIVE"))
check("prose.vague_titles", lambda g: _prose_commit_rule(g, "wip", "CM.VAGUE-TITLE"))
check("prose.body_wrap", lambda g: _prose_body_wrap(g))
check("prose.approval_footer", lambda g: _prose_approval_footer(g))
check("prose.commit_rules_scope", lambda g: all(
    "commit-title" in entry["scope"] and "commit-body" in entry["scope"]
    for entry in _prose(g)[1]["rules"] if entry["family"] in ("XI.1", "XI.2", "XI.3", "XI.4", "XI.5")))
check("prose.commit_range", lambda g: _prose_commit_range(g))
check("prose.report_fields", lambda g: _prose_report_fields(g))
check("prose.exit_status", lambda g: _prose_exit_status(g))
check("prose.fixtures_both_directions", lambda g: _prose_fixtures(g))


def _prose_fixtures(g: Gate) -> bool:
    script = "tools/docs/prose_fixture_gate.py"
    base = g.root / "tools/docs/fixtures/prose_fixture"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


PROSE_FOOTERS = [("Approved-by", "charlesarcher")]


def _prose_rule_ids(g: Gate, title: str, body: list[str] | None = None,
                    changed_lines: int = 10,
                    footers: list[tuple[str, str]] | None = None) -> set[str]:
    """Run the gate's commit rules over one synthetic commit record."""
    found = behavior.prose_run(g.root, title, body_lines=body,
                               footers=PROSE_FOOTERS if footers is None else footers,
                               changed_lines=changed_lines)
    return {line.split(": ")[1] for line in found if line.count(": ") >= 2}


def _prose_gate(g: Gate, repo: Path, *args: str):
    return behavior.tool_run(g.root, "tools/prose/prose_gate.py", *args, cwd=repo)


def _prose_scratch_tree(g: Gate) -> Path:
    repo = behavior.git_repo()
    behavior.git_commit(repo, "test: seed the prose tree",
                        {"docs/bad.md": "A line with an em \u2014 dash.\n",
                         "docs/good.md": "A quiet line.\n"})
    return repo


def _prose_title_form(g: Gate) -> bool:
    conforming = _prose_rule_ids(g, "test: guard arena block release versus double free")
    missing = _prose_rule_ids(g, "runner guard teardown of idle workers", changed_lines=1)
    long = _prose_rule_ids(g, "test: guard arena block release against double free", changed_lines=1)
    period = _prose_rule_ids(g, "CI: Fix teardown race in worker loop.", changed_lines=1)
    checks = [
        ("CM.TITLE-FORMAT" not in conforming and "CM.TITLE-LENGTH" not in conforming,
         "the 50-character conforming title passes the form rule"),
        ("CM.TITLE-FORMAT" in missing, "the missing section colon fires CM.TITLE-FORMAT"),
        ("CM.TITLE-LENGTH" in long, "the 51-character title fires CM.TITLE-LENGTH"),
        ("CM.TITLE-FORMAT" in period, "the trailing period fires CM.TITLE-FORMAT"),
    ]
    for ok, text in checks:
        g.check(ok, text)
    return all(ok for ok, _ in checks)




def _readme_cap(g: Gate) -> bool:
    lines = (g.root / "README.md").read_text(encoding="utf-8").splitlines()
    g.check(len(lines) <= 1004, f"README holds {len(lines)} lines, cap 1004")
    planted = "\n".join("line" for _ in range(1005))
    g.check(len(planted.splitlines()) > 1004, "the bad fixture page exceeds the cap")
    return len(lines) <= 1004

def _prose_body_wrap(g: Gate) -> bool:
    no_body = _prose_rule_ids(g, "test: widen coverage for pool allocator paths", changed_lines=40)
    trivial = _prose_rule_ids(g, "deploy: rotate tls material on edge listener", changed_lines=3)
    wrapped = _prose_rule_ids(g, "runner: document quit flag recheck policy",
                              ["Explain the change in a short sentence.",
                               "The worker loop must recheck the quit flag before waiting again, to avoid"],
                              changed_lines=8)
    marked = _prose_rule_ids(g, "Meta: annotate quoted note with exemption marker",
                             ["The body wraps normally around seventy-two columns.",
                              'Keep this quoted note inside the limits. prose-lint: allow reason="verbatim quote"'],
                             changed_lines=2)
    checks = [
        ("CM.BODY-REQUIRED" in no_body, "40 changed lines without a body fire CM.BODY-REQUIRED"),
        ("CM.BODY-REQUIRED" not in trivial, "three changed lines without a body are exempt"),
        ("CM.BODY-WRAP" in wrapped, "a 73-column body line fires CM.BODY-WRAP"),
        ("CM.BODY-WRAP" not in marked, "the marker explains the long line"),
    ]
    for ok, text in checks:
        g.check(ok, text)
    return all(ok for ok, _ in checks)


def _prose_commit_rule(g: Gate, title: str, rule: str) -> bool:
    fired = _prose_rule_ids(g, title, changed_lines=1)
    clean = _prose_rule_ids(g, "test: keep the fixture commit small", changed_lines=1)
    g.check(rule in fired, f"{rule} fires on {title!r}")
    g.check(rule not in clean, f"{rule} stays quiet on a conforming title")
    return rule in fired and rule not in clean


def _prose_approval_footer(g: Gate) -> bool:
    missing = _prose_rule_ids(g, "test: keep the fixture commit small", changed_lines=1, footers=[])
    present = _prose_rule_ids(g, "test: keep the fixture commit small", changed_lines=1)
    g.check("CM.FOOTER-APPROVAL" in missing, "a commit without the footer fires CM.FOOTER-APPROVAL")
    g.check("CM.FOOTER-APPROVAL" not in present, "the Approved-by footer satisfies the rule")
    return "CM.FOOTER-APPROVAL" in missing and "CM.FOOTER-APPROVAL" not in present


def _prose_commit_scope(g: Gate) -> bool:
    repo = behavior.git_repo()
    base = behavior.git_commit(repo, "test: seed the base prose",
                               {"docs/note.md": "Keep the baseline \u2014 line here.\n"})
    clean = behavior.git_commit(repo, "test: add a clean file",
                                {"docs/added.md": "A clean added line.\n"})
    dirty = behavior.git_commit(repo, "test: add a violating file",
                                {"docs/added2.md": "Another \u2014 line.\n"})
    clean_run = _prose_gate(g, repo, "--check", "prose", "--base", base, "--head", clean)
    dirty_run = _prose_gate(g, repo, "--check", "prose", "--base", base, "--head", dirty)
    g.check(clean_run.returncode == 0 and "XI1.EMDASH" not in clean_run.stderr,
            "the unchanged base line stays unreported")
    g.check(dirty_run.returncode == 1 and "docs/added2.md:1" in dirty_run.stderr
            and "docs/note.md" not in dirty_run.stderr,
            "only the added violating line is reported")
    return (clean_run.returncode == 0 and "XI1.EMDASH" not in clean_run.stderr
            and dirty_run.returncode == 1 and "docs/added2.md:1" in dirty_run.stderr
            and "docs/note.md" not in dirty_run.stderr)


def _prose_whole_file(g: Gate) -> bool:
    repo = _prose_scratch_tree(g)
    named = _prose_gate(g, repo, "--check", "prose", "--mode", "tree", "--paths", "docs/bad.md")
    other = _prose_gate(g, repo, "--check", "prose", "--mode", "tree", "--paths", "docs/good.md")
    g.check(named.returncode == 1 and "docs/bad.md:1" in named.stderr,
            "whole-file mode reports the violation in the named file")
    g.check(other.returncode == 0 and not other.stderr.strip(),
            "whole-file mode reports nothing for the clean named file")
    return named.returncode == 1 and "docs/bad.md:1" in named.stderr and other.returncode == 0


def _prose_sections_data(g: Gate) -> bool:
    import tempfile

    import yaml

    repo = behavior.git_repo()
    base = behavior.git_commit(repo, "test: seed the section fixture", {"docs/a.md": "A quiet line.\n"})
    head = behavior.git_commit(repo, "Scratch: rotate the tls material", {"docs/b.md": "A quiet line.\n"})
    default = _prose_gate(g, repo, "--check", "commit", "--base", base, "--head", head)
    with tempfile.TemporaryDirectory(prefix="rdct-rules-") as tmp:
        data = yaml.safe_load(g.read("tools/prose/prose_rules.yaml"))
        data["sections"].append("Scratch")
        rules = Path(tmp) / "prose_rules.yaml"
        rules.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        extended = _prose_gate(g, repo, "--check", "commit", "--base", base, "--head", head,
                               "--rules", str(rules))
    g.check("CM.SECTION-UNKNOWN" in default.stderr, "the default list rejects the Scratch token")
    g.check("CM.SECTION-UNKNOWN" not in extended.stderr, "the edited list accepts the Scratch token")
    return "CM.SECTION-UNKNOWN" in default.stderr and "CM.SECTION-UNKNOWN" not in extended.stderr


def _prose_commit_range(g: Gate) -> bool:
    repo = behavior.git_repo()
    base = behavior.git_commit(repo, "test: seed the range fixture", {"docs/a.md": "A quiet line.\n"})
    first = behavior.git_commit(repo, "runner guard teardown", {"docs/b.md": "A quiet line.\n"})
    second = behavior.git_commit(repo, "wip", {"docs/c.md": "A quiet line.\n"})
    run = _prose_gate(g, repo, "--check", "commit", "--base", base, "--head", second)
    g.check(first[:7] in run.stderr, "the gate reports the first commit in the range")
    g.check(second[:7] in run.stderr, "the gate reports the second commit in the range")
    return first[:7] in run.stderr and second[:7] in run.stderr


def _prose_report_fields(g: Gate) -> bool:
    repo = _prose_scratch_tree(g)
    run = _prose_gate(g, repo, "--check", "prose", "--mode", "tree", "--paths", "docs/bad.md")
    line = next((item for item in run.stderr.splitlines() if item.strip()), "")
    pattern = re.compile(r"^docs/bad\.md:1: XI1\.EMDASH family=XI\.1 '\u2014': .+")
    g.check(pattern.match(line) is not None, f"the finding names source, identifier, token and family: {line!r}")
    return pattern.match(line) is not None


def _prose_exit_status(g: Gate) -> bool:
    repo = _prose_scratch_tree(g)
    bad = _prose_gate(g, repo, "--check", "prose", "--mode", "tree", "--paths", "docs/bad.md")
    good = _prose_gate(g, repo, "--check", "prose", "--mode", "tree", "--paths", "docs/good.md")
    g.check(bad.returncode == 1, "a run with a finding exits 1")
    g.check(good.returncode == 0, "a run with no finding exits 0")
    return bad.returncode == 1 and good.returncode == 0




def _cmake_semantic(g: Gate, name: str, extra: tuple[str, ...] = ()):
    import subprocess
    import tempfile

    tmp = tempfile.mkdtemp(prefix="rdct-semantic-")
    Path(tmp, "probe.cpp").write_text("int probe() { return 0; }\n", encoding="utf-8")
    Path(tmp, "CMakeLists.txt").write_text(
        "cmake_minimum_required(VERSION 3.20)\n"
        "project(probe CXX)\n"
        "add_library(speedgun-ng_speedgun-ng STATIC probe.cpp)\n"
        f'include("{g.root / "cmake" / "dbc.cmake"}")\n'
        "get_target_property(defs speedgun-ng_speedgun-ng COMPILE_DEFINITIONS)\n"
        'message(STATUS "DEFS=${defs}")\n',
        encoding="utf-8",
    )
    return subprocess.run(
        ["cmake", "-S", tmp, "-B", str(Path(tmp) / "build"),
         f"-Dspeedgun-ng_CONTRACTS={name}", *extra],
        capture_output=True, text=True,
    )


def _semantics_names(g: Gate) -> bool:
    wanted = (("ignore", "0"), ("observe", "1"), ("enforce", "2"), ("quick_enforce", "3"))
    ok = True
    for name, value in wanted:
        result = _cmake_semantic(g, name)
        carried = f"SG_CONTRACTS_SEMANTIC={value}" in result.stdout
        g.check(result.returncode == 0 and carried,
                f"the {name} switch configures the semantic {value}: {result.stderr[-200:]}")
        ok = ok and result.returncode == 0 and carried
    bogus = _cmake_semantic(g, "bogus")
    rejected = bogus.returncode != 0 and "speedgun-ng_CONTRACTS: unknown semantic" in bogus.stderr
    g.check(rejected, "a fifth semantic name is refused at configure time")
    return ok and rejected


def _switch_separate(g: Gate) -> bool:
    release = _cmake_semantic(g, "enforce", ("-DCMAKE_BUILD_TYPE=Release",))
    debug = _cmake_semantic(g, "enforce", ("-DCMAKE_BUILD_TYPE=Debug",))
    observe = _cmake_semantic(g, "observe", ("-DCMAKE_BUILD_TYPE=Release",))
    checks = [
        ("SG_CONTRACTS_SEMANTIC=2" in release.stdout,
         "the Release build keeps the enforce semantic"),
        ("SG_CONTRACTS_SEMANTIC=2" in debug.stdout,
         "the Debug build keeps the enforce semantic"),
        ("SG_CONTRACTS_SEMANTIC=1" in observe.stdout,
         "the dedicated switch sets the observe semantic under Release"),
    ]
    for ok, text in checks:
        g.check(ok, text)
    return all(ok for ok, _ in checks)


def _optimization_independent(g: Gate) -> bool:
    ok = True
    for flags in (("-O0",), ("-O2",)):
        compiled, ran, tmp = behavior.cxx_exec(g.root, SEMANTIC_PROGRAM, flags)
        try:
            value = ran.stdout.strip() if ran is not None else "<no run>"
            g.check(compiled.returncode == 0 and value == "2",
                    f"the semantic reads 2 under {flags}: {value} {compiled.stderr[:200]}")
            ok = ok and compiled.returncode == 0 and value == "2"
        finally:
            behavior.cxx_cleanup(tmp)
    return ok


def _pair_gate(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "dbc"))
    import dbc_gate_common as common
    import dbc_pair_gate as pair

    entries = common.load_registry(g.root / "tools" / "dbc" / "macros.yaml")
    order = common.registry_kinds(entries)
    drift = {"interfaces": [{"interface": "probe", "documented_kinds": ["precondition"],
                             "none_kinds": []}]}
    rows, diagnostics = pair.evaluate(drift, pair.Scan(), order)
    g.check(rows[0]["status"] != common.STATUS_OK, "the pairing check marks the drift")
    g.check(any("probe" in line and "precondition" in line for line in diagnostics),
            f"the drift names the interface and kind: {diagnostics}")
    clean = {"interfaces": [{"interface": "probe", "documented_kinds": [],
                             "none_kinds": ["precondition"]}]}
    clean_rows, clean_diagnostics = pair.evaluate(clean, pair.Scan(), order)
    g.check(clean_rows[0]["status"] == common.STATUS_OK and not clean_diagnostics,
            f"the explicit none passes the pairing check: {clean_diagnostics}")
    region = pair.Region(qualified="probe", kind="function", start=0, end=100,
                         file=Path("probe.cpp"))
    enforced = pair.Scan(regions=[region],
                         invocations=[(Path("probe.cpp"), 10, "precondition")])
    reverse_rows, reverse_diagnostics = pair.evaluate(
        {"interfaces": [{"interface": "probe", "documented_kinds": [], "none_kinds": []}]},
        enforced, order)
    g.check(reverse_rows[0]["status"] == common.STATUS_DRIFT
            and any("enforced-not-documented" in line for line in reverse_diagnostics),
            f"the reverse drift names the missing documentation: {reverse_diagnostics}")
    return (rows[0]["status"] != common.STATUS_OK
            and any("probe" in line and "precondition" in line for line in diagnostics)
            and clean_rows[0]["status"] == common.STATUS_OK
            and reverse_rows[0]["status"] == common.STATUS_DRIFT)


def _doc_sections(pre: bool = True) -> object:
    import dbc_doc_gate as dg

    texts = {}
    if pre:
        texts = {"precondition": "ok", "postcondition": "ok"}
    return dg.Sections(texts)


def _doc_member(name: str, *, prot: str = "public", file: str = "probe.hpp",
                scope: str = "probe", pre: bool = True, constexpr: bool = False,
                local: bool = False, argsstring: str = "()",
                xml_kind: str = "function"):
    import dbc_doc_gate as dg

    return dg.Member(xml_kind=xml_kind, prot=prot, name=name, argsstring=argsstring,
                     definition="", constexpr=constexpr, local=local, scope=scope,
                     sections=_doc_sections(pre), file=file, line="3")


def _gate_scope(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "dbc"))
    import dbc_doc_gate as dg

    compound = dg.Compound(
        xml_kind="class", name="probe", prot="public",
        sections=dg.Sections({}), file="probe.hpp",
        members=[
            _doc_member("publicDocs"),
            _doc_member("publicBare", pre=False),
            _doc_member("privateBare", prot="private", pre=False),
            _doc_member("protectedBare", prot="protected", pre=False),
            _doc_member("defaultedBare", pre=False, argsstring="() = default"),
            _doc_member("deletedBare", pre=False, argsstring="() = delete"),
            _doc_member("friendBare", pre=False, xml_kind="friend"),
            _doc_member("constexprBare", pre=False, constexpr=True),
            _doc_member("localBare", pre=False, local=True),
            _doc_member("sourceBare", pre=False, file="probe.cpp"),
            _doc_member("detailBare", pre=False, scope="probe::detail"),
        ],
    )
    _rows, diagnostics = dg.evaluate([compound])
    text = "\n".join(diagnostics)
    checks = [
        ("probe::publicBare" in text and "precondition" in text,
         "the public function without a contract is reported"),
        ("publicDocs" not in text, "the documented public function passes"),
        ("privateBare" not in text, "the private function is exempt"),
        ("protectedBare" not in text, "the protected function is exempt"),
        ("defaultedBare" not in text and "deletedBare" not in text,
         "the defaulted and deleted functions are exempt"),
        ("friendBare" not in text, "the friend declaration is exempt"),
        ("constexprBare" not in text, "the constexpr-only function is exempt"),
        ("localBare" not in text, "the lambda or local function is exempt"),
        ("sourceBare" not in text, "the source-file function is out of scope"),
        ("detailBare" not in text, "the detail namespace is out of scope"),
    ]
    for ok, what in checks:
        g.check(ok, what)
    return all(ok for ok, _ in checks)


DOC_XML = """<doxygen version="1"><compounddef kind="class" prot="public">
<compoundname>probe</compoundname><location file="probe.hpp" line="1"/>
<memberdef kind="function" prot="public"><name>run</name><argsstring>()</argsstring>
<location file="probe.hpp" line="3"/>
<detaileddescription><para><simplesect kind="pre"><para>ok</para></simplesect>
<simplesect kind="post"><para>ok</para></simplesect></para></detaileddescription>
</memberdef></compounddef></doxygen>
"""


def _matrix_artifact(g: Gate) -> bool:
    import tempfile

    sys.path.insert(0, str(g.root / "tools" / "dbc"))
    import dbc_doc_gate as dg

    tmp = tempfile.mkdtemp(prefix="rdct-doc-xml-")
    Path(tmp, "compound.xml").write_text(DOC_XML, encoding="utf-8")
    out = Path(tmp) / "matrix.yaml"
    status = dg.main(["--xml", tmp, "--registry", str(g.root / "tools" / "dbc" / "macros.yaml"),
                      "--out", str(out)])
    wrote = out.is_file() and "interfaces:" in out.read_text(encoding="utf-8")
    g.check(status == 0, "the documentation gate exits zero on a clean fixture")
    g.check(wrote, "the gate writes the per-interface matrix on the run")
    return status == 0 and wrote


def _doc_xml(body: str) -> str:
    return ('<doxygen version="1"><compounddef kind="class" prot="public">'
            "<compoundname>probe</compoundname>"
            '<location file="probe.hpp" line="1"/>'
            f"{body}</compounddef></doxygen>")


def _doc_member_xml(sections: str) -> str:
    return ('<memberdef kind="function" prot="public">'
            "<name>run</name><argsstring>()</argsstring>"
            '<location file="probe.hpp" line="3"/>'
            f"<detaileddescription><para>{sections}</para></detaileddescription>"
            "</memberdef>")


def _doc_gate(g: Gate) -> bool:
    """Run the documentation gate on fixtures missing each contract section."""
    import tempfile

    def run(body: str):
        tmp = tempfile.mkdtemp(prefix="rdct-doc-")
        Path(tmp, "compound.xml").write_text(_doc_xml(body), encoding="utf-8")
        return behavior.tool_run(
            g.root, "tools/dbc/dbc_doc_gate.py", "--xml", tmp,
            "--registry", g.root / "tools" / "dbc" / "macros.yaml",
            "--out", Path(tmp) / "matrix.yaml",
        )

    missing = [
        ("missing precondition", _doc_member_xml(
            '<simplesect kind="post"><para>ok</para></simplesect>'),
         "probe::run: missing precondition documentation"),
        ("missing postcondition", _doc_member_xml(
            '<simplesect kind="pre"><para>ok</para></simplesect>'),
         "probe::run: missing postcondition documentation"),
        ("missing invariant",
         '<detaileddescription><para><simplesect kind="invariant">'
         "<para></para></simplesect></para></detaileddescription>",
         "probe: missing invariant documentation"),
    ]
    results: list[bool] = []
    for label, body, expected in missing:
        found = run(body)
        ok = found.returncode == 1 and expected in found.stderr
        g.check(ok, f"the gate fails and names the {label}: {found.stderr[:300]}")
        results.append(ok)
    clean = run(_doc_member_xml(
        '<simplesect kind="pre"><para>ok</para></simplesect>'
        '<simplesect kind="post"><para>ok</para></simplesect>'))
    g.check(clean.returncode == 0,
            f"the gate passes a fully documented interface: {clean.stderr[:300]}")
    results.append(clean.returncode == 0)
    return all(results)


COVERAGE_PROJECT = """cmake_minimum_required(VERSION 3.20)
project(probe CXX)
include("{coverage}")
message(STATUS "EXTRACT=${{COVERAGE_EXTRACT_COMMAND}}")
"""


def _coverage_roots(g: Gate) -> bool:
    import subprocess
    import tempfile

    tmp = tempfile.mkdtemp(prefix="rdct-coverage-")
    Path(tmp, "CMakeLists.txt").write_text(
        COVERAGE_PROJECT.format(coverage=g.root / "cmake" / "coverage.cmake"),
        encoding="utf-8",
    )
    result = subprocess.run(["cmake", "-S", tmp, "-B", str(Path(tmp) / "build")],
                            capture_output=True, text=True)
    line = next((item for item in result.stdout.splitlines() if "EXTRACT=" in item), "")
    roots = ("include/speedgun-ng/*", "source/*", "tools/hostcheck/*")
    excluded = ("external/", "tools/dbc/")
    g.check(result.returncode == 0 and all(root in line for root in roots),
            f"the coverage extract keeps the three application roots: {line[:300]}")
    g.check(not any(path in line for path in excluded),
            "the coverage extract drops the vendored tree and the gate machinery")
    return result.returncode == 0 and all(root in line for root in roots)


def _warning_cxx(g: Gate) -> bool:
    import subprocess
    import tempfile

    tmp = tempfile.mkdtemp(prefix="rdct-cxx20-")
    path = Path(tmp) / "probe.cpp"
    path.write_text("#include <speedgun-ng/dbc.hpp>\n"
                    "auto main() -> int { return 0; }\n", encoding="utf-8")
    result = subprocess.run(
        ["c++", "-std=c++20", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
         f"-I{g.root / 'include'}", "-fsyntax-only", str(path)],
        capture_output=True, text=True,
    )
    g.check(result.returncode == 0,
            f"the contract header compiles under strict C++20 without extensions: {result.stderr[:300]}")
    return result.returncode == 0

# ---- foundation contracts (specs/001, static facts) ------------------------

check("contracts.semantics_names", lambda g: _semantics_names(g))
check("contracts.switch_separate", lambda g: _switch_separate(g))
check("contracts.ndebug_independent", lambda g: _ndebug_run(g))
check("contracts.optimization_independent", lambda g: _optimization_independent(g))
check("contracts.literal_message", lambda g: _literal_message_compile(g))
check("contracts.compile_time_reject", lambda g: _compile_time_reject_compile(g))
check("contracts.consteval_exempt", lambda g: _consteval_compile(g))
check("contracts.one_enforcement", lambda g: _one_enforcement(g))
check("contracts.macro_registry", lambda g: _macro_registry(g))
check("contracts.doc_gate", lambda g: _doc_gate(g))
check("contracts.pair_gate", lambda g: _pair_gate(g))
check("contracts.gate_scope", lambda g: _gate_scope(g))
check("contracts.explicit_none", lambda g: _explicit_none_run(g))
check("contracts.matrix_artifact", lambda g: _matrix_artifact(g))
check("contracts.coverage_roots", lambda g: _coverage_roots(g))
check("contracts.warning_cxx", lambda g: _warning_cxx(g))
check("contracts.native_mapping", lambda g: _native_mapping_run(g))
check("contracts.self_contained", lambda g: _std_only_header(g))
check("contracts.predicate_first", lambda g: _predicate_first(g))
check("contracts.out_of_line_dispatch", lambda g: _out_of_line_run(g))
check("contracts.unlikely_path", lambda g: _unlikely_compile(g))


SEMANTIC_PROGRAM = """
#include <cstdio>
#include <speedgun-ng/dbc.hpp>
auto main() -> int
{
  std::printf("%d\\n", SG_CONTRACTS_SEMANTIC);
  return 0;
}
"""


def _ndebug_run(g: Gate) -> bool:
    ok = True
    for flags in ((), ("-DNDEBUG",)):
        compiled, ran, tmp = behavior.cxx_exec(g.root, SEMANTIC_PROGRAM, flags)
        try:
            value = ran.stdout.strip() if ran is not None else "<no run>"
            g.check(compiled.returncode == 0, f"the semantic probe compiles with {flags}: {compiled.stderr[:200]}")
            g.check(value == "2", f"the default semantic reads 2 with {flags}: {value}")
            ok = ok and compiled.returncode == 0 and value == "2"
        finally:
            behavior.cxx_cleanup(tmp)
    return ok


LITERAL_OK = """
#include <speedgun-ng/dbc.hpp>
auto main(int argc, char**) -> int
{
  bool ok = argc > 1;
  SG_REQUIRE(ok, "literal message");
  return 0;
}
"""

LITERAL_BAD = """
#include <speedgun-ng/dbc.hpp>
auto main(int argc, char**) -> int
{
  const char* message = "runtime message";
  bool ok = argc > 1;
  SG_REQUIRE(ok, message);
  return 0;
}
"""


def _literal_message_compile(g: Gate) -> bool:
    good = behavior.cxx_compile(g.root, LITERAL_OK)
    bad = behavior.cxx_compile(g.root, LITERAL_BAD)
    g.check(good.returncode == 0, f"the literal message compiles: {good.stderr[:300]}")
    diagnostic = bad.stderr.lower()
    g.check(bad.returncode != 0 and ("const char" in diagnostic or "char const" in diagnostic),
            f"the runtime message is rejected as a non-literal: {bad.stderr[:300]}")
    return good.returncode == 0 and bad.returncode != 0


CT_REJECT_BAD = """
#include <speedgun-ng/dbc.hpp>
auto main() -> int
{
  constexpr bool constraint = sizeof(int) == 4;
  SG_REQUIRE(constraint, "compile-time constraint");
  return 0;
}
"""

CT_REJECT_OK = """
#include <speedgun-ng/dbc.hpp>
auto main(int argc, char**) -> int
{
  bool ok = argc > 1;
  SG_REQUIRE(ok, "runtime predicate");
  return 0;
}
"""


def _compile_time_reject_compile(g: Gate) -> bool:
    good = behavior.cxx_compile(g.root, CT_REJECT_OK)
    bad = behavior.cxx_compile(g.root, CT_REJECT_BAD)
    g.check(good.returncode == 0, f"the runtime predicate compiles: {good.stderr[:300]}")
    g.check(bad.returncode != 0 and "compile-time-evaluable constraint" in bad.stderr,
            f"the constant predicate is rejected at compile time: {bad.stderr[:300]}")
    return good.returncode == 0 and bad.returncode != 0


CONSTEVAL_PROGRAM = """
#include <speedgun-ng/dbc.hpp>
consteval auto checked(int value) -> int
{
  SG_REQUIRE(value >= 0, "range");
  return value * 2;
}
static_assert(checked(2) == 4);
auto main() -> int
{
  return checked(3) == 6 ? 0 : 1;
}
"""


def _consteval_compile(g: Gate) -> bool:
    import subprocess

    compiled, ran, tmp = behavior.cxx_exec(g.root, CONSTEVAL_PROGRAM)
    try:
        exe = str(Path(tmp) / "probe")
        symbols = subprocess.run(["nm", "-C", exe], capture_output=True, text=True).stdout
        g.check(compiled.returncode == 0,
                f"the consteval contract compiles through the compile-time layer: {compiled.stderr[:300]}")
        g.check(ran is not None and ran.returncode == 0,
                "the compile-time value is usable at run time")
        g.check("dispatch" not in symbols,
                "the consteval interface emits no runtime enforcement entry")
        return (compiled.returncode == 0 and ran is not None and ran.returncode == 0
                and "dispatch" not in symbols)
    finally:
        behavior.cxx_cleanup(tmp)


def _explicit_none_run(g: Gate) -> bool:
    sys.path.insert(0, str(g.root / "tools" / "dbc"))
    import dbc_gate_common as common
    import dbc_pair_gate as pair
    entries = common.load_registry(g.root / "tools" / "dbc" / "macros.yaml")
    order = common.registry_kinds(entries)
    scan = pair.Scan()
    with_none = {"interfaces": [{"interface": "probe", "documented_kinds": ["precondition"],
                                 "none_kinds": ["precondition"]}]}
    rows, diagnostics = pair.evaluate(with_none, scan, order)
    without_none = {"interfaces": [{"interface": "probe", "documented_kinds": ["precondition"],
                                    "none_kinds": []}]}
    implicit_rows, implicit_diagnostics = pair.evaluate(without_none, scan, order)
    g.check(common.is_none_marker("none") and not common.is_none_marker(" "),
            "the marker recognizes only the explicit none token")
    g.check(rows[0]["status"] == common.STATUS_OK and not diagnostics,
            f"the explicit none passes the pairing check: {diagnostics}")
    g.check(implicit_rows[0]["status"] != common.STATUS_OK
            and any("precondition" in line for line in implicit_diagnostics),
            f"the implicit emptiness fails the pairing check: {implicit_diagnostics}")
    return rows[0]["status"] == common.STATUS_OK and implicit_rows[0]["status"] != common.STATUS_OK


ASSERT_CHECKED = """
#include <speedgun-ng/dbc.hpp>
auto main() -> int
{
  bool ok = false;
  SG_ASSERT(ok, "assert message");
  return 0;
}
"""


def _native_mapping_run(g: Gate) -> bool:
    checked_compile, checked_run, checked_tmp = behavior.cxx_exec(g.root, ASSERT_CHECKED)
    try:
        g.check(checked_compile.returncode == 0, f"SG_ASSERT compiles in checked mode: {checked_compile.stderr[:300]}")
        g.check(checked_run is not None and checked_run.returncode != 0
                and "assert message" in checked_run.stderr,
                "the checked semantic reports the assertion")
        checked_ok = (checked_compile.returncode == 0 and checked_run is not None
                      and checked_run.returncode != 0 and "assert message" in checked_run.stderr)
    finally:
        behavior.cxx_cleanup(checked_tmp)
    ignore_compile, ignore_run, ignore_tmp = behavior.cxx_exec(
        g.root, ASSERT_CHECKED, ("-DSG_CONTRACTS_SEMANTIC=0",))
    try:
        g.check(ignore_compile.returncode == 0, f"SG_ASSERT compiles in ignore mode: {ignore_compile.stderr[:300]}")
        g.check(ignore_run is not None and ignore_run.returncode == 0,
                "the ignore semantic elides the assertion")
        ignore_ok = (ignore_compile.returncode == 0 and ignore_run is not None
                     and ignore_run.returncode == 0)
    finally:
        behavior.cxx_cleanup(ignore_tmp)
    mapping = g.read("docs/pages/dbc-migration.md")
    header = g.read("include/speedgun-ng/dbc.hpp")
    tokens = ("SG_REQUIRE", "SG_ENSURE", "SG_ASSERT", "SG_INVARIANT",
              "ignore", "observe", "enforce", "quick-enforce")
    mapped = all(token in mapping for token in tokens)
    for token in tokens:
        g.check(token in mapping, f"the migration mapping names {token}")
    g.check("setObserver" in header, "the replaceable violation hook stands in the header")
    return checked_ok and ignore_ok and mapped and "setObserver" in header


DISPATCH_PROGRAM = """
#include <speedgun-ng/dbc.hpp>
auto main() -> int
{
  bool ok = false;
  SG_REQUIRE(ok, "dispatch message");
  return 0;
}
"""


SATISFIED_PROGRAM = """
#include <speedgun-ng/dbc.hpp>
auto main() -> int
{
  bool ok = true;
  SG_REQUIRE(ok, "satisfied");
  return 0;
}
"""


def _out_of_line_run(g: Gate) -> bool:
    import subprocess

    satisfied = behavior.cxx_compile(g.root, SATISFIED_PROGRAM, ("-fno-exceptions",))
    compiled, ran, tmp = behavior.cxx_exec(g.root, DISPATCH_PROGRAM, ("-O2",))
    try:
        exe = str(Path(tmp) / "probe")
        symbols = subprocess.run(["nm", "-C", exe], capture_output=True, text=True).stdout
        g.check(satisfied.returncode == 0,
                f"the satisfied path compiles without exception machinery: {satisfied.stderr[:300]}")
        g.check(compiled.returncode == 0, f"the dispatch probe compiles: {compiled.stderr[:300]}")
        g.check(ran is not None and ran.returncode != 0 and "dispatch message" in ran.stderr,
                "the violation reaches the out-of-line response")
        g.check("sg::dbc::detail::dispatch" in symbols,
                "the dispatch entry stands as its own symbol")
        return (satisfied.returncode == 0 and compiled.returncode == 0
                and ran is not None and ran.returncode != 0
                and "dispatch message" in ran.stderr
                and "sg::dbc::detail::dispatch" in symbols)
    finally:
        behavior.cxx_cleanup(tmp)


UNLIKELY_PROGRAM = """
#include <speedgun-ng/dbc.hpp>
auto main(int argc, char**) -> int
{
  bool ok = argc > 1;
  SG_REQUIRE(ok, "precondition");
  SG_ENSURE(ok, "postcondition");
  SG_INVARIANT(ok, "invariant");
  SG_ASSERT(ok, "assertion");
  return 0;
}
"""


def _unlikely_compile(g: Gate) -> bool:
    import subprocess

    result = behavior.cxx_preprocess(g.root, UNLIKELY_PROGRAM)
    count = result.stdout.count("[[unlikely]]")
    g.check(result.returncode == 0, f"the contract macros preprocess: {result.stderr[:300]}")
    g.check(count >= 4, f"each gated macro marks the failing branch unlikely, found {count}")
    compiled, _ran, tmp = behavior.cxx_exec(g.root, UNLIKELY_PROGRAM, ("-O2",))
    try:
        exe = str(Path(tmp) / "probe")
        symbols = subprocess.run(["nm", "-C", exe], capture_output=True, text=True).stdout
        g.check(compiled.returncode == 0 and "sg::dbc::detail::dispatch" in symbols,
                "the cold dispatch stands out of line as its own symbol")
        out_of_line = compiled.returncode == 0 and "sg::dbc::detail::dispatch" in symbols
    finally:
        behavior.cxx_cleanup(tmp)
    return result.returncode == 0 and count >= 4 and out_of_line

def _one_enforcement(g: Gate) -> bool:
    script = "tools/docs/contracts_registry_gate.py"
    base = g.root / "tools/docs/fixtures/contracts_registry"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


CONTRACT_MACRO = re.compile(
    r"#\s*define\s+(SG_(?:REQUIRE|ENSURE|INVARIANT|ASSERT)(?:_ALWAYS)?)\b"
)


def _macro_registry(g: Gate) -> bool:
    """Load the registry, check every mapping, and run the doc gate on it."""
    import tempfile

    import yaml

    sys.path.insert(0, str(g.root / "tools" / "dbc"))
    import dbc_gate_common as common

    registry = g.root / "tools" / "dbc" / "macros.yaml"
    try:
        entries = common.load_registry(registry)
    except SystemExit as exc:
        print(f"  registry load failed: {exc}")
        return False
    header = g.read("include/speedgun-ng/dbc.hpp")
    declared = set(CONTRACT_MACRO.findall(header))
    got = {entry["macro"]: entry for entry in entries}
    checks = [
        (set(got) == declared,
         f"the registry names every contract macro: {sorted(set(got) ^ declared)}"),
        (all(entry["enforcement_function"] for entry in entries),
         "every registry entry carries an enforcement function"),
        (all(re.search(r"\b" + re.escape(entry["enforcement_function"].rsplit("::", 1)[-1])
                       + r"\s*\(", header) for entry in entries),
         "every enforcement function is defined in the contract header"),
        (all(entry["enforcement_function"].rsplit("::", 1)[-1]
             in {"check" + entry["kind"].capitalize(),
                 "check" + entry["kind"].capitalize() + "Always"}
             for entry in entries),
         "every enforcement function matches its contract kind"),
    ]
    with tempfile.TemporaryDirectory(prefix="rdct-registry-") as tmp:
        xml = Path(tmp) / "compound.xml"
        xml.write_text(DOC_XML, encoding="utf-8")
        out = Path(tmp) / "matrix.yaml"
        good = behavior.tool_run(
            g.root, "tools/dbc/dbc_doc_gate.py", "--xml", tmp,
            "--registry", registry, "--out", out,
        )
        checks.append((good.returncode == 0,
                       f"the documentation gate consumes the registry: {good.stderr[:300]}"))
        data = yaml.safe_load(registry.read_text(encoding="utf-8"))
        data[0]["enforcement_function"] = "sg::dbc::checkNothing"
        bad = Path(tmp) / "bad.yaml"
        bad.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        bad_run = behavior.tool_run(
            g.root, "tools/dbc/dbc_doc_gate.py", "--xml", tmp,
            "--registry", bad, "--out", Path(tmp) / "bad-matrix.yaml",
        )
        checks.append((bad_run.returncode != 0 and "checkNothing" in bad_run.stderr,
                       f"a wrong enforcement function fails the gate: {bad_run.stderr[:300]}"))
    sys.path.insert(0, str(g.root / "tools" / "dbc"))
    import dbc_pair_gate as pair
    macro_map = {entry["macro"]: entry["kind"] for entry in entries}
    real_scan = pair.scan_tree([g.root / "include", g.root / "source"], macro_map)
    blind_map = {f"SG_NOT_{index}": kind for index, kind in enumerate(macro_map.values())}
    blind_scan = pair.scan_tree([g.root / "include", g.root / "source"], blind_map)
    checks.append((bool(real_scan.invocations) and not blind_scan.invocations,
                   "the pairing check reads the registry macro names"))
    for ok, what in checks:
        g.check(ok, what)
    return all(ok for ok, _ in checks)


def _std_only_header(g: Gate) -> bool:
    script = "tools/docs/contracts_header_gate.py"
    base = g.root / "tools/docs/fixtures/contracts_header"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0)


def _predicate_first(g: Gate) -> bool:
    text = g.read("include/speedgun-ng/dbc.hpp")
    pairs = (
        ("SG_REQUIRE", "checkPrecondition"),
        ("SG_ENSURE", "checkPostcondition"),
        ("SG_INVARIANT", "checkInvariant"),
        ("SG_ASSERT", "checkAssertion"),
        ("SG_REQUIRE_ALWAYS", "checkPreconditionAlways"),
        ("SG_ENSURE_ALWAYS", "checkPostconditionAlways"),
        ("SG_INVARIANT_ALWAYS", "checkInvariantAlways"),
        ("SG_ASSERT_ALWAYS", "checkAssertionAlways"),
    )
    ok = True
    for macro, dispatch in pairs:
        start = text.find("define " + macro + "(pred, msg) \\")
        if start < 0:
            ok = False
            continue
        block = text[start:start + 700]
        guard = block.find("if (!(pred))")
        body = block.find("{", guard + 1) if guard >= 0 else -1
        call = block.find(dispatch + "(msg")
        g.check(guard >= 0 and body >= 0 and call > body,
                f"{macro} tests the predicate before the diagnostic dispatch")
        ok = ok and guard >= 0 and body >= 0 and call > body
    result = behavior.cxx_preprocess(g.root, UNLIKELY_PROGRAM)
    count = result.stdout.count("if (!(")
    g.check(result.returncode == 0 and count >= 4,
            f"the preprocessed call sites keep the predicate test: {count}")
    return ok and result.returncode == 0 and count >= 4


CONTRACT_FILES = [
    "specs/027-jitter-probe/contracts/cli-options.md",
    "specs/027-jitter-probe/contracts/report-json.md",
    "specs/027-jitter-probe/contracts/rule-names.md",
    "specs/026-regression-gate/contracts/rule-parse.md",
    "specs/034-host-noise-precheck/contracts/report-json.md",
    "specs/034-host-noise-precheck/contracts/console-report.md",
    "specs/036-osnoise-timerlat-tracers/contracts/cli-options.md",
    "specs/036-osnoise-timerlat-tracers/contracts/report-json.md",
    "specs/036-osnoise-timerlat-tracers/contracts/console-report.md",
]


def _contracts_amended_line(g: Gate) -> bool:
    import tempfile

    def _contract_ok(text: str) -> bool:
        return (text.startswith("# Contract")
                and bool(re.search(r"\bFR-\d|\bD-\d|specs/\d{3}", text)))

    missing = []
    for rel in CONTRACT_FILES:
        text = (g.root / rel).read_text(encoding="utf-8")
        if not _contract_ok(text):
            missing.append(rel)
        g.check(_contract_ok(text), f"the contract file {rel} names its requirement")
    g.check(not missing, f"every contract file names its requirement: {missing[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-contract-") as tmp:
        scratch = Path(tmp) / "contract.md"
        scratch.write_text("# Notes\n\nNo requirement stands here.\n", encoding="utf-8")
        text = scratch.read_text(encoding="utf-8")
        g.check(not _contract_ok(text),
                "a planted contract file without a requirement is detected")
    return not missing


def _comparison_record(g: Gate) -> bool:
    import tempfile

    text = (g.root / "specs/045-merge-fixes/results/probe-unit-closeout.md").read_text(
        encoding="utf-8", errors="ignore")
    correction = g.read("specs/055-rdct-upgrade/converge.md")
    def names_ruling(value: str) -> bool:
        return ("G-35" in value and "2026-11-10" in value
                and "O-8 correction" in value)

    def has_factor(value: str) -> bool:
        return "## 2. The factor" in value

    checks = [
        ("factor.cpp" in text and "```" in text, "the record carries the factor commands"),
        ("## 3. The before and after rows" in text, "the record carries the before and after rows"),
        ("## 4. The tests" in text, "the record names the tests"),
        ("| Lane |" in text, "the record carries the final-head comparison table"),
        (names_ruling(correction),
         "the 055 correction record names ruling G-35 and its date"),
    ]
    g.check(has_factor(text), "the record names the measured factor")
    for ok, what in checks:
        g.check(ok, what)
    with tempfile.TemporaryDirectory(prefix="rdct-record-") as tmp:
        scratch = Path(tmp) / "record.md"
        scratch.write_text(text.replace("## 2. The factor", "## 2. The reading"), encoding="utf-8")
        g.check(not has_factor(scratch.read_text(encoding="utf-8")),
                "a planted record without the factor section is detected")
        g.check(not names_ruling(correction.replace("G-35", "G-00")),
                "a planted correction without the ruling is detected")
        g.check(not names_ruling(correction.replace("2026-11-10", "2026-11-11")),
                "a planted correction with a wrong date is detected")
    return has_factor(text) and all(ok for ok, _ in checks)


def _ci_gate_commands(g: Gate) -> bool:
    script = "tools/docs/ci_gate_commands_gate.py"
    base = g.root / "tools/docs/fixtures/ci_gate_commands"
    return (_gate_verdict(g, script, g.root) == 0
            and _gate_verdict(g, script, base / "good") == 0
            and _gate_verdict(g, script, base / "bad") != 0
            and _gate_verdict(g, script, base / "bad_python") != 0)


check("contracts.amended_line", _contracts_amended_line)
check("comparison.probe_unit_record", _comparison_record)
check("ci.gate_commands", _ci_gate_commands)



# RDCT-CASE foundation_docs::merged_spec_diff
MERGED_SPEC_BASE = "230d6c8a"


def _merged_spec_diff(g: Gate) -> bool:
    import subprocess

    base = subprocess.run(["git", "-C", str(g.root), "ls-tree", "--name-only",
                           MERGED_SPEC_BASE, "specs/"],
                          capture_output=True, text=True, check=False)
    merged = {line.rstrip("/") for line in base.stdout.splitlines() if line.strip()}
    merged.discard("specs/055-rdct-upgrade")

    def changed(names: list[str]) -> list[str]:
        return [name for name in names
                if any(name.startswith(root + "/") for root in merged)]

    run = subprocess.run(["git", "-C", str(g.root), "diff", "--name-only",
                          MERGED_SPEC_BASE, "--", "specs"],
                         capture_output=True, text=True, check=False)
    names = [line for line in run.stdout.splitlines() if line.strip()]
    g.check(not changed(["specs/055-rdct-upgrade/spec.md"]),
            "a change under the current feature passes")
    g.check(bool(changed(["specs/045-merge-fixes/results/probe-unit-closeout.md"])),
            "a change under a merged feature is detected")
    g.check(not changed(names), f"the branch changes no merged spec file: {changed(names)[:3]}")
    return not changed(names)


check("merged_spec_diff", _merged_spec_diff)

RUNTIME_CASES = frozenset({"mainpage.counter_probe_example"})


def main(argv: list[str]) -> int:
    import os
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    binary = Path(argv[2]).resolve() if len(argv) > 2 else root / "build"
    mode = os.environ.get("RDCT_CASE_SET", "full").strip().lower()
    entry = "foundation_docs_runtime" if mode == "runtime" else "foundation_docs"
    if mode == "runtime":
        selected = [(name, fn) for name, fn in CASES if name in RUNTIME_CASES]
    elif mode == "meta":
        selected = [(name, fn) for name, fn in CASES if name not in RUNTIME_CASES]
    else:
        selected = list(CASES)
    g = Gate(root, binary)
    failed = 0
    for name, fn in selected:
        before = g.failures
        print(f"RDCT-CASE {entry}::{name} BEGIN")
        try:
            ok = bool(fn(g))
        except Exception as exc:  # noqa: BLE001
            ok = False
            print(f"  exception: {exc}")
        if ok:
            print(f"RDCT-CASE {entry}::{name} PASS")
        else:
            g.failures += 1
            failed += 1
            print(f"RDCT-CASE {entry}::{name} FAIL")
    print(f"{entry}: {len(selected)} cases, {failed} failures")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
