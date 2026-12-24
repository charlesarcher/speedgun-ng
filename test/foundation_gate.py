#!/usr/bin/env python3
"""Static foundation gate: constitution, platform, naming, and prose-doc facts.

Every case asserts one fact the foundation requirements state and prints an
RDCT-CASE line. Exit 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

CASE_MANIFEST = [
    "foundation_gate::naming_version_facts",
    "foundation_gate::naming_constitution_rules",
    "foundation_gate::naming_constitution_amendment",
    "foundation_gate::naming_constitution_authority",
    "foundation_gate::naming_exception_list",
    "foundation_gate::naming_gate",
    "foundation_gate::naming_rename_map",
    "foundation_gate::naming_suppressions",
    "foundation_gate::naming_stale_docs",
    "foundation_gate::platform_hard_gate_linux",
    "foundation_gate::platform_supported_definition",
    "foundation_gate::platform_release_preset",
    "foundation_gate::platform_open_deferrals",
    "foundation_gate::platform_amendment_lineage",
    "foundation_gate::platform_supersession",
    "foundation_gate::platform_merged_specs",
    "foundation_gate::platform_port_onramp",
    "foundation_gate::platform_presets_absent",
    "foundation_gate::platform_presets_valid",
    "foundation_gate::platform_ci_linux_only",
    "foundation_gate::platform_docs_platform",
    "foundation_gate::platform_docs_bootstrap",
    "foundation_gate::platform_autotools_diagnostics",
    "foundation_gate::platform_agents_presets",
    "foundation_gate::platform_no_support_claim",
    "foundation_gate::prose_local_command",
    "foundation_gate::prose_ci_job",
    "foundation_gate::prose_no_runtime_dependency",
    "foundation_gate::prose_constitution_amendment",
]

CASES: list[tuple[str, object]] = []


def case(fn):
    CASES.append((fn.__name__, fn))
    return fn


class Gate:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.failures = 0

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def lines(self, rel: str) -> list[str]:
        return self.read(rel).splitlines()

    def check(self, ok: bool, what: str) -> None:
        if not ok:
            self.failures += 1
            print(f"  assertion failed: {what}")


def _section(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start))
    return text[i : j if j >= 0 else len(text)]


def _gate_verdict(g: Gate, script: str, target: Path) -> int:
    result = subprocess.run([sys.executable, str(g.root / script), str(target)],
                            capture_output=True, text=True, check=False)
    return result.returncode


@case
def naming_version_facts(g: Gate) -> None:
    text = g.read("CMakeLists.txt")
    g.check(re.search(r"VERSION\s+0\.36\.0", text) is not None, "project version 0.36.0")
    g.check(re.search(r"SOVERSION\s+9", text) is not None, "harness SOVERSION 9")


@case
def naming_constitution_rules(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    flat = re.sub(r"\s+", " ", text)
    missing = [f"N-{n}" for n in range(1, 13) if f"N-{n} " not in text and f"N-{n}." not in text]
    g.check(not missing, f"constitution carries N-1..N-12, missing {missing}")
    g.check("One spelling rule governs every C++ identifier the project owns" in flat,
            "the naming rules govern every owned identifier")
    g.check("a local spelling yields to those rules" in flat,
            "a local spelling yields to the naming rules")
    g.check("Local style wins on indentation, comment conventions, and file organization" in flat,
            "local style keeps indentation, comments, and file organization")


def _amendment_missing(text: str) -> list[str]:
    gov = _section(text, "## Governance", "**Version lineage**")
    start = text.find("Sync Impact Report (2.14.0")
    end = text.find("-->", start) if start >= 0 else -1
    report = text[start:end] if start >= 0 and end > start else ""
    lineage_start = text.find("**Version lineage**")
    lineage = text[lineage_start:] if lineage_start >= 0 else ""
    row = next((line for line in lineage.splitlines() if line.startswith("| 2.14.0 |")), "")
    missing = []
    if not ("**Amendments:**" in gov and "documented here with rationale" in gov
            and "bump the version" in gov and "`Last Amended` date" in gov):
        missing.append("governance-procedure")
    if "Sync Impact Report (2.14.0, MINOR)" not in text:
        missing.append("version-bump")
    if "The addition binds every change." not in report:
        missing.append("rationale")
    if not report:
        missing.append("sync-impact-report")
    if not row:
        missing.append("lineage-row")
    if not re.search(r"\| 2\.14\.0 \| \d{4}-\d{2}-\d{2} \|", row):
        missing.append("date")
    return missing


@case
def naming_constitution_amendment(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    missing = _amendment_missing(text)
    g.check(not missing, f"the 2.14.0 amendment covers every statement clause: {missing}")
    plants = (
        ("governance-procedure", text.replace("**Amendments:**", "**Changes:**", 1)),
        ("version-bump",
         text.replace("Sync Impact Report (2.14.0, MINOR)",
                      "Sync Impact Report (2.14.0, PATCH)", 1)),
        ("rationale", text.replace("The addition binds every change.",
                                   "The addition changes the text.")),
        ("sync-impact-report",
         text.replace("Sync Impact Report (2.14.0", "Amendment note (2.14.0", 1)),
        ("lineage-row",
         text.replace("| 2.14.0 | 2026-10-07 |", "| 0.0.0 | 2026-10-07 |", 1)),
        ("date", text.replace("| 2.14.0 | 2026-10-07 |", "| 2.14.0 | |", 1)),
    )
    for label, planted in plants:
        g.check(label in _amendment_missing(planted),
                f"a planted missing {label} clause is reported")


@case
def naming_constitution_authority(g: Gate) -> None:
    const = g.read(".specify/memory/constitution.md")
    tidy = g.read(".clang-tidy")
    g.check("N-1 Types take PascalCase" in const, "constitution N-1")
    g.check("N-2 Functions take camelBack" in const, "constitution N-2")
    for key, value in (
        ("ClassCase", "CamelCase"),
        ("FunctionCase", "camelBack"),
        ("MethodCase", "camelBack"),
    ):
        g.check(
            re.search(rf"key: 'readability-identifier-naming\.{key}'\s*\n\s*value: '{value}'", tidy)
            is not None,
            f".clang-tidy {key}={value}",
        )


@case
def naming_exception_list(g: Gate) -> None:
    text = re.sub(r"\s+", " ", g.read(".specify/memory/constitution.md"))
    g.check("No exception exists outside this list" in text, "closed exception sentence")
    g.check("Standard container and range protocol" in text, "protocol exception family")
    g.check("`empty`" in text, "empty protocol spelling")


@case
def naming_rename_map(g: Gate) -> None:
    spec = g.read("specs/014-identifier-naming-camelcase/rename-map.md")
    docs = g.read("docs/pages/identifier-rename-map.md")
    for name, text in (("spec", spec), ("docs", docs)):
        g.check("| Commit | Scope |" in text, f"{name} map carries commit table")
        g.check("`f7591cc`" in text, f"{name} map carries an entry")


@case
def naming_suppressions(g: Gate) -> None:
    retired = [g.root / "include/speedgun-ng/dbc.hpp"]
    retired.extend(sorted((g.root / "test/compile-fail").glob("*.cpp")))
    hits = []
    for path in retired:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "readability-identifier-naming" in line and "NOLINT" in line:
                hits.append(f"{path.relative_to(g.root)}:{n}")
    g.check(not hits, f"the retired naming suppressions are absent: {hits[:3]}")
    flat = re.sub(r"\s+", " ", g.read(".specify/memory/constitution.md"))
    g.check("A spec, a plan, a local naming override, or a suppression comment creates no deviation" in flat,
            "no spec, plan, override, or suppression creates a deviation")
    g.check("A suppression names the V.2 exception entry it applies" in flat,
            "a suppression names the V.2 entry it applies")
    unlabelled = []
    suffixes = {".hpp", ".h", ".cpp", ".cc", ".cxx", ".c", ".inl", ".tpp"}
    for root in ("include", "source", "test", "example", "tools"):
        for path in sorted((g.root / root).rglob("*")):
            if path.suffix not in suffixes or not path.is_file():
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if "readability-identifier-naming" in line and "NOLINT" in line and "V.2" not in line:
                    unlabelled.append(f"{path.relative_to(g.root)}:{n}")
    g.check(not unlabelled, f"every naming suppression names V.2: {unlabelled[:3]}")


@case
def naming_gate(g: Gate) -> None:
    import tempfile

    config = g.root / ".clang-tidy"

    def run(name: str, source: str):
        with tempfile.TemporaryDirectory(prefix="rdct-naming-") as tmp:
            path = Path(tmp) / name
            path.write_text(source, encoding="utf-8")
            return subprocess.run(
                ["clang-tidy", "--checks=-*,readability-identifier-naming",
                 f"--config-file={config}", str(path), "--",
                 "-std=c++23", f"-I{g.root / 'include'}"],
                cwd=str(g.root), capture_output=True, text=True,
            )

    good = run("good.cpp", "auto readCount() -> int { return 0; }\n")
    bad = run("bad.cpp", "auto ReadCount() -> int { return 0; }\n")
    good_text = good.stdout + good.stderr
    bad_text = bad.stdout + bad.stderr
    g.check(good.returncode == 0,
            f"the naming gate passes a camelBack function: {good_text[:300]}")
    g.check(bad.returncode != 0 and "readability-identifier-naming" in bad_text,
            f"the naming gate rejects a PascalCase function: {bad_text[:300]}")


@case
def naming_stale_docs(g: Gate) -> None:
    docs = g.read("docs/pages/counters-overhead.md")
    spec = g.read("specs/013-counters-defect-followup/spec.md")
    checklist = g.read("specs/013-counters-defect-followup/checklists/requirements.md")
    g.check("pmu_probe_fast" not in docs, "docs drop the removed function name")
    g.check("hand-kept ABI number" in re.sub(r"\s+", " ", spec), "spec correction landed")
    g.check("hand-kept ABI number" in re.sub(r"\s+", " ", checklist), "checklist correction landed")
    g.check("major position" not in spec, "stale major-position claim gone")


@case
def platform_hard_gate_linux(g: Gate) -> None:
    text = _section(g.read(".specify/memory/constitution.md"), "### VIII.", "### IX.")
    g.check("Linux is the supported platform" in text, "VIII names Linux supported")
    g.check("macOS and Windows are unsupported" in text, "VIII names the unsupported pair")
    g.check("macOS and Windows are supported" not in text, "VIII does not claim the pair")
    flat = re.sub(r"\s+", " ", text)
    g.check("a future specification adds a platform" in flat, "VIII says a future spec adds a platform")
    g.check("An upstream port landing does not reinstate this gate" in flat,
            "VIII keeps the upstream-port rule")


@case
def platform_supported_definition(g: Gate) -> None:
    script = "tools/docs/platform_definition_gate.py"
    base = g.root / "tools/docs/fixtures/platform_definition"
    g.check(_gate_verdict(g, script, g.root) == 0,
            "the constitution states the supported platform definition")
    g.check(_gate_verdict(g, script, base / "good") == 0,
            "the good fixture states the definition")
    g.check(_gate_verdict(g, script, base / "bad") != 0,
            "the bad fixture is refused")


@case
def platform_release_preset(g: Gate) -> None:
    text = _section(g.read(".specify/memory/constitution.md"), "### IX.", "### X.")
    g.check("cmake --preset=ci-ubuntu" in text, "IX names ci-ubuntu")
    g.check("ci-macos" not in text and "ci-windows" not in text, "IX names no unsupported preset")


@case
def platform_open_deferrals(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    block = _section(text, "Open deferrals, binding until a spec lands them:", "-->")
    g.check(bool(block), "Open deferrals block present")
    g.check("macOS" not in block, "Open deferrals block carries no macOS entry")


@case
def platform_amendment_lineage(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    row = [line for line in text.splitlines() if line.startswith("| 2.11.0 |")]
    g.check(len(row) == 1, "one 2.11.0 lineage row")
    g.check(bool(row) and "supported platform narrowed to Linux" in row[0], "row carries the rationale")


@case
def platform_supersession(g: Gate) -> None:
    script = "tools/docs/supersession_gate.py"
    base = g.root / "tools/docs/fixtures/supersession"
    g.check(_gate_verdict(g, script, g.root) == 0,
            "the repository states the supersession report")
    g.check(_gate_verdict(g, script, base / "good") == 0,
            "the good fixture states the supersession report")
    g.check(_gate_verdict(g, script, base / "bad") != 0,
            "the bad fixture is refused")


@case
def platform_merged_specs(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    report = _section(text, "Sync Impact Report (2.11.0", "The on-ramp")
    for rel in (
        "specs/003-vendor-hwloc",
        "specs/004-vendor-simdjson",
        "specs/005-vendor-hdrhistogram",
        "specs/006-vendor-yaml-cpp",
        "specs/009-vendor-quill",
    ):
        g.check(rel in report, f"2.11.0 report names {rel}")


@case
def platform_port_onramp(g: Gate) -> None:
    script = "tools/docs/port_onramp_gate.py"
    base = g.root / "tools/docs/fixtures/port_onramp"
    g.check(_gate_verdict(g, script, g.root) == 0, "the repository states the port on-ramp")
    g.check(_gate_verdict(g, script, base / "good") == 0, "the good fixture states the port on-ramp")
    g.check(_gate_verdict(g, script, base / "bad") != 0, "the bad fixture is refused")


@case
def platform_presets_absent(g: Gate) -> None:
    result = subprocess.run(["cmake", "--list-presets=all"], cwd=str(g.root),
                            capture_output=True, text=True)
    names = re.findall(r'^\s+"([^"]+)"$', result.stdout, re.M)
    forbidden = re.compile(r"(?i)macos|windows|xcode|visual studio|appleclang|msvc|darwin|win64|mingw|msys")
    hits = [name for name in names if forbidden.search(name)]
    g.check(result.returncode == 0, f"cmake lists the presets: {result.stderr[:200]}")
    g.check(bool(names), "the preset list holds names")
    g.check(not hits, f"no forbidden preset name: {hits}")


@case
def platform_presets_valid(g: Gate) -> None:
    listed = subprocess.run(["cmake", "--list-presets=all"], cwd=g.root, capture_output=True, text=True)
    g.check(listed.returncode == 0, f"cmake lists every preset: {listed.stderr[:200]}")
    data = json.loads(g.read("CMakePresets.json"))
    for key in ("configurePresets", "buildPresets", "testPresets", "packagePresets"):
        names = {item.get("name") for item in data.get(key, [])}
        for item in data.get(key, []):
            parents = item.get("inherits", [])
            if isinstance(parents, str):
                parents = [parents]
            for parent in parents:
                g.check(parent in names, f"{key} {item.get('name')} inherits {parent}")


@case
def platform_ci_linux_only(g: Gate) -> None:
    workflow = g.root / ".github/workflows/ci.yml"
    probe = """
import sys, yaml
data = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
runners = set()
for job in (data.get("jobs") or {}).values():
    value = job.get("runs-on")
    if isinstance(value, str):
        runners.add(value)
    elif isinstance(value, list):
        runners.update(str(item) for item in value)
if not runners or not all("ubuntu" in item for item in runners):
    raise SystemExit(1)
"""
    result = subprocess.run([sys.executable, "-c", probe, str(workflow)], capture_output=True, text=True)
    g.check(result.returncode == 0, f"the workflow declares only Ubuntu runners: {result.stderr[:200]}")
    text = g.read(".github/workflows/ci.yml")
    g.check("macos-" not in text and "windows-" not in text, "CI names no unsupported runner")


@case
def platform_docs_platform(g: Gate) -> None:
    text = g.read("docs/pages/building.md")
    g.check("Linux is the supported platform" in text, "building doc names Linux supported")
    g.check("macOS and Windows are unsupported" in text, "building doc names the unsupported pair")
    g.check("no build" in text, "building doc says no build is offered")


@case
def platform_docs_bootstrap(g: Gate) -> None:
    script = "tools/docs/building_bootstrap_gate.py"
    base = g.root / "tools/docs/fixtures/building_bootstrap"
    g.check(_gate_verdict(g, script, g.root) == 0,
            "the repository states the bootstrap instructions")
    g.check(_gate_verdict(g, script, base / "good") == 0,
            "the good fixture states the bootstrap instructions")
    g.check(_gate_verdict(g, script, base / "bad") != 0,
            "the bad fixture is refused")


@case
def platform_autotools_diagnostics(g: Gate) -> None:
    import os
    import shutil

    cmake = str(Path(shutil.which("cmake") or "cmake").resolve())
    scratch = g.root / "build" / "rdct-scratch" / "platform_diag"
    if scratch.exists():
        shutil.rmtree(scratch)
    project = scratch / "project"
    sub = project / "sub"
    (sub / "include").mkdir(parents=True)
    (sub / "include" / "x.h").write_text("int x;\n", encoding="utf-8")
    configure = sub / "configure"
    configure.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    configure.chmod(0o755)
    (project / "CMakeLists.txt").write_text(
        "cmake_minimum_required(VERSION 3.20)\n"
        "project(rdct_platform_diag NONE)\n"
        "list(APPEND CMAKE_MODULE_PATH \"${MODULE_DIR}\")\n"
        "include(import_autotools_submodule)\n"
        "import_autotools_submodule(NAME diag SUBMODULE_DIR \"${CMAKE_SOURCE_DIR}/sub\" "
        "BOOTSTRAP ${BOOTSTRAP} CONFIGURE_ARGS --help ARCHIVE libdiag.a)\n",
        encoding="utf-8")

    def copy_module(label: str, old_text: str | None = None,
                    new_text: str | None = None) -> Path:
        target = scratch / ("cmake-" + label)
        shutil.copytree(g.root / "cmake", target)
        if old_text is not None:
            path = target / "import_autotools_submodule.cmake"
            text = path.read_text(encoding="utf-8")
            if new_text is None:
                text = text.replace(old_text, "")
            else:
                text = text.replace(old_text, new_text)
            path.write_text(text, encoding="utf-8")
        return target

    def configure(name: str, module_dir: Path, system_name: str,
                  bootstrap: str = "PREGENERATED",
                  env: dict[str, str] | None = None,
                  extra: list[str] | None = None) -> subprocess.CompletedProcess[str]:
        build = scratch / ("build-" + name)
        return subprocess.run(
            [cmake, "-S", str(project), "-B", str(build),
             "-G", "Unix Makefiles",
             "-DCMAKE_SYSTEM_NAME=" + system_name,
             "-DCMAKE_BUILD_TYPE=Release",
             "-DMODULE_DIR=" + str(module_dir),
             "-DBOOTSTRAP=" + bootstrap] + (extra or []),
            capture_output=True, text=True, check=False,
            env=env if env is not None else os.environ.copy())

    good_module = g.root / "cmake"
    good_linux = configure("good-linux", good_module, "Linux")
    g.check(good_linux.returncode == 0 and "Configuring done" in good_linux.stdout,
            f"positive Linux configure succeeds: {good_linux.stderr[-300:]}")
    bad_linux_module = copy_module("bad-linux", "elseif(UNIX OR APPLE)", "elseif(FALSE)")
    bad_linux = configure("bad-linux", bad_linux_module, "Linux")
    g.check(not (bad_linux.returncode == 0 and "Configuring done" in bad_linux.stdout),
            "bad Linux fixture fails positive configure success")

    generic = configure("good-generic", good_module, "Generic")
    generic_text = generic.stdout + generic.stderr
    g.check(generic.returncode != 0
            and "Supported set: Linux" in generic_text
            and "contrib/windows-cmake/" in generic_text
            and "unsupported platform 'Generic'" in generic_text,
            "Generic unsupported configure names Linux alone and the Windows on-ramp")
    bad_generic_module = copy_module("bad-generic", "Supported set: Linux")
    bad_generic = configure("bad-generic", bad_generic_module, "Generic")
    bad_generic_text = bad_generic.stdout + bad_generic.stderr
    g.check("Supported set: Linux" not in bad_generic_text,
            "bad Generic fixture removes the expected Linux diagnostic")

    windows = configure("good-windows", good_module, "Windows")
    windows_text = windows.stdout + windows.stderr
    g.check(windows.returncode != 0
            and "supports Linux only" in windows_text
            and "contrib/windows-cmake/" in windows_text,
            "Windows configure names Linux-only support and the on-ramp")
    bad_windows_module = copy_module(
        "bad-windows",
        "Linux only. The documented Windows on-ramp is the ",
        "Unsupported platform. The documented Windows on-ramp is the ")
    bad_windows = configure("bad-windows", bad_windows_module, "Windows")
    bad_windows_text = bad_windows.stdout + bad_windows.stderr
    g.check("supports Linux only" not in bad_windows_text,
            "bad Windows fixture removes the expected Linux-only diagnostic")

    bin_dir = scratch / "bin"
    bin_dir.mkdir()
    for tool in ("make", "sh", "cc", "as", "ld", "ar", "ranlib", "git"):
        found = shutil.which(tool)
        if found:
            (bin_dir / tool).symlink_to(found)
    empty_path_env = dict(os.environ, PATH=str(bin_dir))
    missing_extra = ["-DCMAKE_FIND_USE_CMAKE_SYSTEM_PATH=OFF",
                     "-DCMAKE_MAKE_PROGRAM=" + str(shutil.which("make"))]
    missing = configure("good-missing", good_module, "Linux", "autogen.sh",
                        empty_path_env, missing_extra)
    missing_text = missing.stdout + missing.stderr
    g.check(missing.returncode != 0
            and "Debian-family:" in missing_text
            and "RPM-family:" in missing_text
            and "brew install" not in missing_text,
            "missing-tools configure names package families and no macOS package manager")
    bad_missing_module = copy_module("bad-missing", "Debian-family:")
    bad_missing = configure("bad-missing", bad_missing_module, "Linux", "autogen.sh",
                            empty_path_env, missing_extra)
    bad_missing_text = bad_missing.stdout + bad_missing.stderr
    g.check("Debian-family:" not in bad_missing_text,
            "bad missing-tools fixture removes the expected Debian-family diagnostic")
    print("  platform diag good-linux rc=" + str(good_linux.returncode)
          + " bad-linux rc=" + str(bad_linux.returncode))
    print("  platform diag good-generic rc=" + str(generic.returncode)
          + " linux=" + str("Supported set: Linux" in generic_text)
          + " bad-generic-linux=" + str("Supported set: Linux" in bad_generic_text))
    print("  platform diag good-windows rc=" + str(windows.returncode)
          + " linux-only=" + str("supports Linux only" in windows_text)
          + " bad-windows-linux-only=" + str("supports Linux only" in bad_windows_text))
    print("  platform diag good-missing rc=" + str(missing.returncode)
          + " debian=" + str("Debian-family:" in missing_text)
          + " rpm=" + str("RPM-family:" in missing_text)
          + " bad-missing-debian=" + str("Debian-family:" in bad_missing_text))


@case
def platform_agents_presets(g: Gate) -> None:
    script = "tools/docs/agents_presets_gate.py"
    base = g.root / "tools/docs/fixtures/agents_presets"
    g.check(_gate_verdict(g, script, g.root) == 0, "the repository follows the preset rule")
    g.check(_gate_verdict(g, script, base / "good") == 0, "the good fixture follows the preset rule")
    g.check(_gate_verdict(g, script, base / "bad") != 0, "the bad fixture is refused")


@case
def platform_no_support_claim(g: Gate) -> None:
    roots = [
        "README.md",
        "AGENTS.md",
        "CMakeLists.txt",
        "CMakePresets.json",
        ".codespellrc",
        ".github/workflows",
        "cmake",
        "tools",
        "test",
        "example",
        "docs",
        "include",
        "source",
    ]
    claim = re.compile(r"(?i)\b(macos|windows)\b[^.\n]{0,40}\b(is|are)\s+(fully\s+)?supported\b")
    hits = []
    for rel in roots:
        path = g.root / rel
        if path.is_file():
            files = [path]
        else:
            files = [p for p in path.rglob("*") if p.is_file()]
        for file in files:
            if "/prose-gate-fixture/" in str(file) or file.name == "foundation_gate.py":
                continue
            try:
                text = file.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for m in claim.finditer(text):
                hits.append(f"{file.relative_to(g.root)}: {m.group(0)}")
    g.check(not hits, f"no positive support claim: {hits[:3]}")


@case
def prose_local_command(g: Gate) -> None:
    script = "tools/docs/prose_local_command_gate.py"
    base = g.root / "tools/docs/fixtures/prose_local_command"
    g.check(_gate_verdict(g, script, g.root) == 0,
            "the repository follows the local prose lint command rule")
    g.check(_gate_verdict(g, script, base / "good") == 0,
            "the good fixture follows the local prose lint command rule")
    g.check(_gate_verdict(g, script, base / "bad") != 0,
            "the bad fixture is refused")


@case
def prose_ci_job(g: Gate) -> None:
    text = g.read(".github/workflows/ci.yml")
    job = _section(text, "  prose-lint:", "  docs:")
    g.check(bool(job), "prose-lint job present")
    g.check("cmake/prose_lint.cmake" in job, "job runs the gate")
    triggers = text.split("jobs:", 1)[0]
    g.check("pull_request" in triggers and "push" in triggers, "job runs on PR and push")


@case
def prose_no_runtime_dependency(g: Gate) -> None:
    probe = (
        "import sys; sys.path.insert(0, str(sys.argv[1])); "
        "import prose_gate; print('imported')"
    )
    result = subprocess.run(
        [sys.executable, "-c", probe, str(g.root / "tools/prose")],
        cwd=g.root, capture_output=True, text=True,
    )
    g.check(result.returncode == 0 and "imported" in result.stdout,
            f"the prose gate imports under the standing interpreter: {result.stderr[:200]}")
    text = g.read("tools/prose/prose_gate.py")
    imports = sorted(set(re.findall(r"^(?:from|import)\s+([A-Za-z_][\w.]*)", text, re.M)))
    allowed = {
        "__future__",
        "argparse",
        "os",
        "re",
        "subprocess",
        "sys",
        "pathlib",
        "typing",
        "yaml",
        "collections",
        "dataclasses",
        "difflib",
        "json",
    }
    extra = [name for name in imports if name.split(".")[0] not in allowed]
    g.check(not extra, f"gate imports only stdlib and PyYAML: {extra}")


def _prose_amendment_missing(text: str) -> list[str]:
    missing: list[str] = []
    deferral_start = text.find("Open deferrals, binding until a spec lands them:")
    deferral_end = text.find("-->", deferral_start) if deferral_start >= 0 else -1
    deferrals = (text[deferral_start:deferral_end]
                 if deferral_start >= 0 and deferral_end > deferral_start else "")
    row = next((line for line in text.splitlines() if line.startswith("| 2.5.0 |")), "")
    if not deferrals or "prose-lint" in deferrals or "deferrals closed" not in row:
        missing.append("deferral-resolutions")
    markers = set(re.findall(
        r'<!-- prose-lint: allow reason="([^"]*self-quotation[^"]*)" -->', text))
    required_markers = {
        "XI.2 self-quotation of the banned claim shape",
        "XI.2 self-quotation of the Wrong example",
        "XI.3 self-quotation of the banned voucher list",
        "XI.4 self-quotation of banned meta-editorializing patterns",
        "XI.5 self-quotation of the connective list XI.7 names",
        "XI.5 self-quotation of the filler and hedge list",
        "XI.5 self-quotation of the marketing vocabulary list",
    }
    if not required_markers <= markers:
        missing.append("self-quotation-markers")
    footer = next((line for line in reversed(text.splitlines())
                   if line.startswith("**Version**:")), "")
    version = re.search(r"\*\*Version\*\*:\s*(\d+\.\d+\.\d+)", footer)
    lineage_start = text.find("**Version lineage**")
    lineage = text[lineage_start:] if lineage_start >= 0 else ""
    first_row = next((line for line in lineage.splitlines()
                      if re.match(r"\|\s*\d+\.\d+\.\d+\s*\|", line)), "")
    lineage_version = first_row.split("|")[1].strip() if first_row else ""
    if not version or version.group(1) != lineage_version:
        missing.append("version")
    if row != ("| 2.5.0 | 2026-09-18 | prose-lint gate: XI.6 machine check, "
               "commit-template lint, deferrals closed |"):
        missing.append("lineage-row")
    if not (re.search(r"\*\*Ratified\*\*:\s*\d{4}-\d{2}-\d{2}", footer)
            and re.search(r"\*\*Last Amended\*\*:\s*\d{4}-\d{2}-\d{2}", footer)):
        missing.append("footer-dates")
    viii = _section(text, "### VIII.", "### IX.")
    if "prose-lint" not in viii:
        missing.append("run-check")
    return missing


@case
def prose_constitution_amendment(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    g.check("prose-lint" in text, "constitution names prose-lint")
    xi = _section(text, "### XI.", "## Refactoring")
    g.check("prose-lint" in xi, "Principle XI names the delivered check")
    viii = _section(text, "### VIII.", "### IX.")
    g.check("prose-lint" in viii, "Principle VIII gate list names the check")
    missing = _prose_amendment_missing(text)
    g.check(not missing, f"the prose amendment covers every statement clause: {missing}")
    plants = (
        ("deferral-resolutions",
         text.replace("Open deferrals, binding until a spec lands them:\n",
                      "Open deferrals, binding until a spec lands them:\n- prose-lint deferral\n", 1)),
        ("self-quotation-markers",
         text.replace("<!-- prose-lint: allow reason=", "<!-- prose-lint: note reason=")),
        ("version", text.replace("**Version**: 3.4.0", "**Version**: 0.0.0", 1)),
        ("lineage-row",
         text.replace("| 2.5.0 | 2026-09-18 | prose-lint gate: XI.6 machine check, "
                      "commit-template lint, deferrals closed |",
                      "| 2.5.0 | 2026-09-18 | other |", 1)),
        ("footer-dates",
         text.replace("**Last Amended**: 2026-12-24", "**Last Amended**: 2026-12-XX", 1)),
        ("run-check", text.replace(viii, viii.replace("prose-lint", "prose-check"))),
    )
    for label, planted in plants:
        g.check(label in _prose_amendment_missing(planted),
                f"a planted missing {label} clause is reported")


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    gate = Gate(root)
    failed_any = False
    for name, fn in CASES:
        print(f"RDCT-CASE foundation_gate::{name} BEGIN")
        before = gate.failures
        try:
            fn(gate)
        except Exception as exc:  # noqa: BLE001
            gate.failures += 1
            print(f"  exception: {exc}")
        if gate.failures == before:
            print(f"RDCT-CASE foundation_gate::{name} PASS")
        else:
            failed_any = True
            print(f"RDCT-CASE foundation_gate::{name} FAIL")
    print(f"foundation_gate: {len(CASES)} cases, {gate.failures} assertion failures")
    return 1 if failed_any else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
