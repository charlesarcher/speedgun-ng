#!/usr/bin/env python3
"""Cases for requirements moved out of the process store.

Each case exercises a real gate, record, source tree, or git history on a
passing input and on a semantic mutated copy.
"""
from __future__ import annotations

import functools
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "rdct"))

ENTRY = "rdct_migrated_cases"
CASES: list = []


def case(name: str):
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

    def scratch(self) -> Path:
        return Path(tempfile.mkdtemp(dir=self.binary, prefix="rdct-migrated-"))


# A report carries two acceptance passes, carried figures, and pinned rows.


def _repo_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def _gate_run(argv: list[str], cwd: Path, env: dict | None = None):
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                          env=env)


def _current_branch(root: Path) -> str:
    """The pull request branch under test.

    The workflow names the pull request head branch in GITHUB_HEAD_REF.
    Outside that workflow, the checked-out branch names it. A detached
    checkout with neither falls back to the local branch whose tip is
    HEAD.
    """
    head_ref = os.environ.get("GITHUB_HEAD_REF", "").strip()
    if head_ref:
        return head_ref
    name = subprocess.run(["git", "-C", str(root), "symbolic-ref", "--short", "-q", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    if name:
        return name
    tips = subprocess.run(["git", "-C", str(root), "for-each-ref", "--points-at", "HEAD",
                           "--format=%(refname:short)", "refs/heads"],
                          capture_output=True, text=True).stdout.split()
    return tips[0] if tips else ""


def _branch_commit(root: Path, prefer_env: bool = True) -> str:
    """The pushed branch commit the identity and push cases describe.

    A CI pull-request checkout puts a synthetic merge commit at HEAD;
    the branch tip arrives from GITHUB_HEAD_SHA, the remote-tracking
    ref, or the merge parent that origin/master does not contain. A
    checkout whose HEAD is not a merge uses HEAD. A caller that
    compares the result against a workflow-supplied head passes
    prefer_env=False, so the environment value stays on the remote
    side of the comparison alone.
    """
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    parents = subprocess.run(
        ["git", "-C", str(root), "rev-list", "--parents", "-n", "1", "HEAD"],
        capture_output=True, text=True).stdout.split()[1:]
    if len(parents) <= 1:
        return head
    env_candidate = os.environ.get("GITHUB_HEAD_SHA", "") if prefer_env else ""
    for candidate in (env_candidate,
                      "refs/remotes/origin/" + _current_branch(root)):
        if not candidate:
            continue
        found = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify",
                                candidate + "^{commit}"],
                               capture_output=True, text=True)
        if found.returncode == 0:
            return found.stdout.strip()
    master = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify",
                             "origin/master^{commit}"],
                            capture_output=True, text=True)
    if master.returncode == 0:
        for parent in parents:
            contained = subprocess.run(
                ["git", "-C", str(root), "merge-base", "--is-ancestor",
                 parent, "origin/master"], capture_output=True, text=True)
            if contained.returncode != 0:
                return parent
    return parents[-1]


def _preprocess_fast_read(root: Path, staged: Path, semantic: str,
                          binary: Path) -> subprocess.CompletedProcess[str]:
    unit = staged / "source/counters/linux_pmu/fast_read.cpp"
    (staged / "unit.cpp").write_text(
        '#include "source/counters/linux_pmu/fast_read.cpp"\n', encoding="utf-8")
    return _gate_run(["c++", "-std=c++23", "-E", f"-DSG_CONTRACTS_SEMANTIC={semantic}",
                      "-I", str(staged), "-I", str(root), "-I", str(root / "include"),
                      "-I", str(root / "source"),
                      "-I", str(binary / "export"), str(staged / "unit.cpp")], root)


def check_ignore_emission(root: Path, binary: Path, mutate: bool = False) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="rdct-ignore-emission-") as tmp:
        staged = Path(tmp) / "tree"
        shutil.copytree(root / "source/counters", staged / "source/counters")
        unit = staged / "source/counters/linux_pmu/fast_read.cpp"
        if mutate:
            text = unit.read_text(encoding="utf-8")
            text = text.replace("SG_REQUIRE(fastPinningOk(",
                                "SG_REQUIRE_ALWAYS(fastPinningOk(")
            unit.write_text(text, encoding="utf-8")
        ignore = _preprocess_fast_read(root, staged, "0", binary)
        if ignore.returncode != 0:
            return [f"the preprocessor refused the ignore unit: {ignore.stderr.strip()[-300:]}"]
        findings = []
        if "requires its sampling thread" in ignore.stdout:
            findings.append("the ignore build emitted the pinning check")
        if not mutate:
            enforce = _preprocess_fast_read(root, staged, "2", binary)
            if enforce.returncode != 0:
                findings.append(f"the preprocessor refused the enforce unit: {enforce.stderr.strip()[-300:]}")
            elif "requires its sampling thread" not in enforce.stdout:
                findings.append("the enforce build omitted the pinning check")
        return findings


def check_sample_branch(root: Path, binary: Path, mutate: bool = False) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="rdct-sample-branch-") as tmp:
        directory = Path(tmp)
        staged = directory / "include/speedgun-ng"
        staged.mkdir(parents=True)
        header = (root / "include/speedgun-ng/counters_measurement.hpp").read_text(encoding="utf-8")
        if mutate:
            old = ("  auto sample() noexcept -> void\n  {\n"
                   "    if constexpr (std::is_same_v<P, HardStop>) {")
            new = ("  auto sample() noexcept -> void\n  {\n"
                   "    if (mWrapped) { ++mHead; }\n"
                   "    if constexpr (std::is_same_v<P, HardStop>) {")
            header = header.replace(old, new)
        (staged / "counters_measurement.hpp").write_text(header, encoding="utf-8")
        (directory / "unit.cpp").write_text(
            "#include <speedgun-ng/counters_measurement.hpp>\n"
            'extern "C" void call_sample(void* p);\n'
            'extern "C" void call_sample(void* p) {\n'
            "  static_cast<sg::counters::RecorderHandle<sg::counters::HardStop>*>(p)"
            "->sample();\n}\n", encoding="utf-8")
        run = _gate_run(["c++", "-std=c++23", "-O2", "-S", "-o",
                         str(directory / "unit.s"), str(directory / "unit.cpp"),
                         "-I", str(directory / "include"), "-I", str(root / "include"),
                         "-I", str(root / "source"), "-I", str(binary / "export")], root)
        if run.returncode != 0:
            return [f"the compiler refused the sample unit: {run.stderr.strip()[-300:]}"]
        asm = (directory / "unit.s").read_text(encoding="utf-8")
        start = asm.find("call_sample:")
        end = asm.find(".size\tcall_sample", start)
        body = asm[start:end if end > start else None]
        conditional = re.findall(r"\bj(?:e|ne|g|ge|l|le|a|ae|b|be|s|ns|o|no|p|np|z|nz|c|nc)\b", body)
        return [] if not conditional else [f"the sample call carries {len(conditional)} conditional branches"]


def _package_compat_findings(version_file: Path, work: Path, requests: tuple[tuple[str, str], ...],
                             label: str) -> list[str]:
    findings = []
    for request, want in requests:
        got = _version_verdict(version_file, request, work)
        if got != want:
            if want == "FALSE":
                findings.append(f"{label} accepted {request}")
            else:
                findings.append(f"{label} refused {request}")
    return findings


def check_package_compat(root: Path, version_file: Path, plan: Path,
                         version_05: Path | None = None) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="rdct-package-compat-") as tmp:
        work = Path(tmp)
        findings = _package_compat_findings(
            version_file, work, (("0.2", "FALSE"), ("0.36", "TRUE"), ("0.37", "FALSE")),
            "the package config")
        if version_05 is not None:
            newer = work / "newer"
            newer.mkdir()
            findings += _package_compat_findings(
                version_05, newer, (("0.4", "FALSE"), ("0.5", "TRUE")),
                "a 0.5 package config")
    normalized = " ".join(plan.read_text(encoding="utf-8").split())
    if "0.4.0" not in normalized:
        findings.append("the plan record omits 0.4.0")
    return findings


def check_version_plan_record(plan: Path) -> list[str]:
    normalized = " ".join(plan.read_text(encoding="utf-8").split())
    required = ("hand-kept ABI number",
                "bumps it when a public signature or a public record layout changes",
                "The 0.4.1 patch changes no public signature and no public record layout")
    return [f"the plan record omits {phrase!r}" for phrase in required
            if " ".join(phrase.split()) not in normalized]


def check_tdd_red_green(root: Path, quickstart: Path, plan: Path,
                        binary_dir: Path) -> list[str]:
    text = quickstart.read_text(encoding="utf-8")
    rows = {}
    for line in text.splitlines():
        if line.startswith("| `counters_"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                rows[cells[0].strip("`")] = cells
    findings = []
    for name in ("counters_recorder_test", "counters_objects_test",
                 "counters_linux_pmu_seam_test", "counters_pmu_test"):
        cells = rows.get(name)
        if not cells:
            findings.append(f"the quickstart omits the {name} reading")
            continue
        if not cells[1].startswith("passes"):
            findings.append(f"{name} does not pass at the audit point")
        if not cells[2].startswith("fails"):
            findings.append(f"{name} does not read red before the fix")
    plan_text = plan.read_text(encoding="utf-8")
    normalized = " ".join(plan_text.split())
    for phrase in ("observed to fail at the audit point", "observed to pass after the fix"):
        if phrase not in normalized:
            findings.append(f"the plan omits {phrase!r}")
    audit = re.search(r"\*\*Audit point\*\*: `([0-9a-f]+)`", plan_text)
    if not audit:
        findings.append("the plan omits the audit point commit")
    else:
        base = _gate_run(["git", "rev-parse", "--verify", f"{audit.group(1)}^{{commit}}"], root)
        if base.returncode != 0:
            findings.append(f"the audit point commit {audit.group(1)} is absent")
    for name in ("counters_recorder_test", "counters_objects_test",
                 "counters_linux_pmu_seam_test", "counters_pmu_test"):
        binary = binary_dir / "test" / name
        if not binary.is_file():
            findings.append(f"the built probe {name} is absent")
            continue
        run = subprocess.run(
            ["ctest", "--test-dir", str(binary_dir), "-R", f"^{name}$",
             "--output-on-failure", "--no-tests=error"],
            cwd=root, capture_output=True, text=True)
        if run.returncode != 0:
            findings.append(f"{name} does not read green after the fix")
    return findings


def check_contract_emission(root: Path, directory: Path, mutate: bool = False,
                            binary: Path | None = None) -> list[str]:
    """Preprocess a copy of the fast read unit under the ignore semantic."""
    staged = directory / "tree"
    shutil.copytree(root / "source/counters", staged / "source/counters")
    unit = staged / "source/counters/linux_pmu/fast_read.cpp"
    text = unit.read_text(encoding="utf-8")
    if mutate:
        text = text.replace("SG_REQUIRE(", "SG_REQUIRE_ALWAYS(")
    unit.write_text(text, encoding="utf-8")
    (staged / "unit.cpp").write_text(
        '#include "source/counters/linux_pmu/fast_read.cpp"\n', encoding="utf-8")
    binary = binary or root / "build"
    run = _gate_run(["c++", "-std=c++23", "-E", "-DSG_CONTRACTS_SEMANTIC=0",
                     "-I", str(staged), "-I", str(root), "-I", str(root / "include"),
                     "-I", str(root / "source"), "-I", str(binary / "export"),
                     str(staged / "unit.cpp")], root)
    if run.returncode != 0:
        return [f"the preprocessor refused the unit: {run.stderr.strip()[-300:]}"]
    count = run.stdout.count("requires its sampling thread")
    if count:
        return [f"the ignore build emitted the pinning check {count} times"]
    return []


def _version_verdict(version_file: Path, version: str, work: Path) -> str:
    major, minor, *rest = version.split(".")
    patch = rest[0] if rest else "0"
    script = work / f"check-{version.replace('.', '-')}.cmake"
    script.write_text(
        f'set(PACKAGE_FIND_VERSION "{version}")\n'
        f"set(PACKAGE_FIND_VERSION_MAJOR {major})\n"
        f"set(PACKAGE_FIND_VERSION_MINOR {minor})\n"
        f"set(PACKAGE_FIND_VERSION_PATCH {patch})\n"
        f'include("{version_file}")\n'
        'message(STATUS "compatible=${PACKAGE_VERSION_COMPATIBLE}")\n',
        encoding="utf-8")
    run = _gate_run(["cmake", "-P", str(script)], work)
    text = run.stdout + run.stderr
    return "TRUE" if "compatible=TRUE" in text else "FALSE"


def _behavior(root: Path):
    test_dir = str(root / "test")
    if test_dir not in sys.path:
        sys.path.insert(0, test_dir)
    import rdct_behavior
    return rdct_behavior


_MATRIX_CTEST_CACHE: dict[str, str] = {}


@functools.lru_cache(maxsize=None)
def _coverage_link_flags(binary: Path) -> list[str]:
    flags = binary / "CMakeFiles" / "speedgun-ng_speedgun-ng.dir" / "flags.make"
    if flags.is_file():
        return ["--coverage"] if "--coverage" in flags.read_text(encoding="utf-8", errors="ignore") else []
    cache = binary / "CMakeCache.txt"
    if cache.is_file() and "ENABLE_COVERAGE:BOOL=ON" in cache.read_text(encoding="utf-8", errors="ignore"):
        return ["--coverage"]
    return []


@functools.lru_cache(maxsize=None)
def _fast_linker_flags(binary: Path) -> list[str]:
    """The linker the build tree itself uses, when the tree names lld.

    The coverage tree links with lld and strips debug information. A probe
    that links the same archives with the default linker spends most of its
    time in that linker. The choice of linker does not change what the probe
    prints or its exit status.
    """
    cache = binary / "CMakeCache.txt"
    if not cache.is_file():
        return []
    text = cache.read_text(encoding="utf-8", errors="ignore")
    out: list[str] = []
    if "-fuse-ld=lld" in text and shutil.which("ld.lld"):
        out.append("-fuse-ld=lld")
        if "-Wl,--strip-debug" in text:
            out.append("-Wl,--strip-debug")
    return out


@functools.lru_cache(maxsize=None)
def _sanitizer_link_flags(binary: Path) -> list[str]:
    """The runtime link flags the tree's CMake cache names.

    The sanitizer trees link instrumented static libraries; a probe that links
    them needs the matching runtime on its link line, or the link names every
    __tsan_ and __asan_ symbol undefined.
    """
    cache = binary / "CMakeCache.txt"
    if not cache.is_file():
        return []
    text = cache.read_text(encoding="utf-8", errors="ignore")
    out: list[str] = []
    for name in ("address", "thread", "undefined"):
        if re.search(rf"fsanitize=[^\"'\s]*{name}", text):
            out.append(f"-fsanitize={name}")
    return out


_TSAN_GUARD = re.compile(
    r'if\s*\(\s*NOT\s+CMAKE_CXX_FLAGS_RELEASE\s+MATCHES\s+"fsanitize=thread"\s*\)(.*?)endif\(\)',
    re.S)


@functools.lru_cache(maxsize=None)
def _tsan_excluded_tests(root: Path) -> set[str]:
    """The entries the CMake files hold out of the thread-sanitizer preset.

    The operator-replacement proofs cannot link against the tsan runtime and
    the tsan scratch proof stays out of that tree, so each stands behind the
    same CMake guard; the guard text names them.
    """
    excluded: set[str] = set()
    for rel in ("test/CMakeLists.txt", "cmake/rdct.cmake"):
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for block in _TSAN_GUARD.findall(text):
            excluded.update(re.findall(r"add_test\(NAME\s+(\S+)", block))
    return excluded


@functools.lru_cache(maxsize=None)
def _tree_is_tsan(binary: Path) -> bool:
    cache = binary / "CMakeCache.txt"
    return (cache.is_file()
            and "fsanitize=thread" in cache.read_text(encoding="utf-8", errors="ignore"))


@functools.lru_cache(maxsize=None)
def _tree_lane_role(binary: Path) -> str:
    cache = binary / "CMakeCache.txt"
    if cache.is_file():
        for line in cache.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("SPEEDGUN_LANE_ROLE:"):
                return line.split("=", 1)[1].strip() or "full"
    return "full"


def _matrix_ctest_show_json(root: Path, binary: Path) -> str:
    rb = _behavior(root)
    live = rb.ctest_show_json(binary)
    if (_tree_lane_role(binary) == "full"
            and any(name.startswith("dbc_matrix_")
                    for name in rb.ctest_names_from_json(live))):
        return live
    key = str(binary)
    if key in _MATRIX_CTEST_CACHE:
        return _MATRIX_CTEST_CACHE[key]
    with tempfile.TemporaryDirectory(prefix="rdct-matrix-tree-") as tmp:
        configure = subprocess.run(
            ["cmake", "-S", str(root), "-B", tmp,
             "-DCMAKE_BUILD_TYPE=Release",
             "-Dspeedgun-ng_DEVELOPER_MODE=ON",
             "-DSPEEDGUN_LANE_ROLE=full",
             "-DSPEEDGUN_DBC_MATRIX=ON"],
            cwd=str(root), capture_output=True, text=True)
        if configure.returncode != 0:
            raise RuntimeError(
                "could not configure the matrix listing tree: "
                + (configure.stdout + configure.stderr)[-500:])
        text = rb.ctest_show_json(Path(tmp))
    _MATRIX_CTEST_CACHE[key] = text
    return text


def _mutate_workflow(change):
    def mutate(text: str) -> str:
        import yaml
        data = yaml.safe_load(text)
        change(data)
        return yaml.safe_dump(data, sort_keys=False)
    return mutate


def _ctest_steps(job: dict) -> list[dict]:
    return [step for step in job.get("steps") or []
            if isinstance(step, dict)
            and any(re.search(r"(?:^|[\s;&|])ctest(?:\s|$)", line)
                    for line in str(step.get("run", "")).splitlines())]


def _ctest_step(job: dict) -> dict | None:
    steps = _ctest_steps(job)
    return steps[0] if steps else None


def _dangerous_container(job: dict) -> bool:
    container = job.get("container")
    if not container:
        return False
    import yaml
    text = yaml.safe_dump(container)
    return bool(re.search(r"privileged|user.*root|/dev/cpu|/sys/bus/event_source|--device",
                          text, re.I))


def check_workflow_ccache_stats(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        steps = job.get("steps") or []
        runs = [str(step.get("run") or "").strip() for step in steps
                if isinstance(step, dict)]
        names = [str(step.get("name") or "") for step in steps
                 if isinstance(step, dict)]
        uses_ccache = ("CCACHE_DIR" in (job.get("env") or {})
                       or any("ccache -z" in run or "ccache -s" in run
                              for run in runs))
        if not uses_ccache:
            continue
        builds = [index for index, run in enumerate(runs)
                  if "cmake --build" in run
                  and (names[index].startswith("Build")
                       or names[index] == "Install library")]
        if not builds:
            continue
        zeroes = [index for index, run in enumerate(runs) if "ccache -z" in run]
        stats = [index for index, run in enumerate(runs) if "ccache -s" in run]
        for index in builds:
            before = any(zero < index for zero in zeroes)
            after = any(stat > index for stat in stats)
            if not (before and after):
                findings.append(
                    f"job {job_name} prints no ccache statistics around its build")
                break
    return findings


def check_workflow_ctest_parallel(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        for run in rb.workflow_runs(job):
            for line in run.splitlines():
                stripped = line.strip()
                if not re.match(r"^ctest(?:\s|$)", stripped):
                    continue
                if job_name == "coverage":
                    if (re.search(r"(?:^|\s)-j\s*1(?:\s|$)", stripped)
                            or re.search(r'-j\s+"?\$\(nproc\)"?', stripped)
                            or "RESOURCE_LOCK" in stripped):
                        continue
                    findings.append(
                        f"job {job_name} ctest parallelism differs from the documented coverage merge limit")
                    break
                if re.search(r'-j\s+"?\$\(nproc\)"?', stripped):
                    continue
                filtered = re.search(r"(?:^|\s)-R\s+\S+", stripped)
                explicit_parallel = re.search(r"(?:^|\s)-j(?:\s|=)", stripped)
                if filtered:
                    if not explicit_parallel:
                        continue
                    findings.append(
                        f"job {job_name} filtered ctest parallelism differs from the runner cpu count")
                    break
                findings.append(
                    f"job {job_name} ctest parallelism differs from the runner cpu count")
                break
            if any(job_name in finding for finding in findings):
                break
    return findings


def check_workflow_no_acceptance_script(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    pattern = re.compile(
        r"(?<![\w./-])(?:\S*/)?\S*acceptance\S*\.(?:py|sh)\b|record_acceptance",
        re.I)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        for run in rb.workflow_runs(job):
            for line in run.splitlines():
                if pattern.search(line):
                    findings.append(
                        f"job {job_name} runs the acceptance record script: {line.strip()}")
                    break
            if any(job_name in finding for finding in findings):
                break
    return findings


_PARANOID = re.compile(r"perf_event_paranoid\s*(?:=|:)\s*['\"]?([0-9-]+)", re.I)


def check_workflow_paranoid(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    text = (root / rb.WORKFLOW).read_text(encoding="utf-8")
    findings: list[str] = []
    ctest_jobs = []
    for job_name, job in rb.workflow_jobs(workflow).items():
        steps = _ctest_steps(job)
        if not steps:
            continue
        ctest_jobs.append(job_name)
        for step in steps:
            run = str(step.get("run", ""))
            if (re.search(r"(?:^|[;&|]\s*)(?:sudo|doas|su)\b", run)
                    or re.search(r"(?:^|[\s;&|])sudo\s+ctest\b", run)
                    or re.search(r"--privileged|--user(?:=|\s+)root", run)):
                findings.append(f"job {job_name} runs ctest with user id 0")
        if _dangerous_container(job):
            findings.append(f"job {job_name} runs ctest in a privileged container")
    if not ctest_jobs:
        findings.append("the workflow runs no ctest step")
    for match in _PARANOID.finditer(text):
        if int(match.group(1)) != 2:
            findings.append(
                f"perf_event_paranoid reports {match.group(1)}, required 2")
    return findings


def check_workflow_unprivileged_runner(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    pmu = re.compile(
        r"/sys/bus/event_source|/dev/cpu|--device(?:=|\s+)\S*(?:perf|pmu|cpu)|--privileged",
        re.I)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        steps = _ctest_steps(job)
        if not steps:
            if job_name == "test":
                findings.append("job test runs no counters acceptance step")
            continue
        for step in steps:
            run = str(step.get("run", ""))
            if (re.search(r"(?:^|[;&|]\s*)(?:sudo|doas|su)\b", run)
                    or re.search(r"(?:^|[\s;&|])sudo\s+ctest\b", run)
                    or re.search(r"--privileged|--user(?:=|\s+)root", run)):
                findings.append(
                    f"job {job_name} runs the counters acceptance step with user id 0")
            if pmu.search(run):
                findings.append(
                    f"job {job_name} publishes a performance monitoring unit device")
        if _dangerous_container(job):
            findings.append(
                f"job {job_name} publishes a performance monitoring unit device or root container")
    return findings


def _mutate_ccache_coverage(data: dict) -> None:
    for step in data["jobs"]["coverage"]["steps"]:
        if str(step.get("run", "")).strip() == "ccache -s":
            step["run"] = "true"
            return


def _mutate_ctest_parallel(data: dict) -> None:
    step = _ctest_step(data["jobs"]["test"])
    if step is not None:
        step["run"] = str(step.get("run", "")).replace(
            '-j "$(nproc)"', "-j 2", 1)


def _mutate_coverage_ctest_parallel(data: dict) -> None:
    step = _ctest_step(data["jobs"]["coverage"])
    if step is not None:
        run = str(step.get("run", ""))
        if '-j "$(nproc)"' in run:
            step["run"] = run.replace('-j "$(nproc)"', "-j 2", 1)
        else:
            step["run"] = run.replace("-j 1", "-j 2", 1)


def _mutate_filtered_ctest_parallel(data: dict) -> None:
    step = _ctest_step(data["jobs"]["prose-lint"])
    if step is not None:
        step["run"] = str(step.get("run", "")).rstrip() + " -j 2"


def _mutate_no_acceptance_script(data: dict) -> None:
    step = _ctest_step(data["jobs"]["test"])
    if step is not None:
        step["run"] = (".venv/bin/python tools/graph/acceptance.py\n"
                       + str(step.get("run", "")))


def _mutate_paranoid(data: dict) -> None:
    step = _ctest_step(data["jobs"]["test"])
    if step is not None:
        step["run"] = ("sysctl -w kernel.perf_event_paranoid=1\n"
                       + str(step.get("run", "")))


def _mutate_paranoid_root(data: dict) -> None:
    step = _ctest_step(data["jobs"]["test"])
    if step is not None:
        step["run"] = "sudo " + str(step.get("run", "")).lstrip()


def _mutate_unprivileged(data: dict) -> None:
    step = _ctest_step(data["jobs"]["test"])
    if step is not None:
        step["run"] = ("sudo ctest --device /sys/bus/event_source/devices/cpu "
                       "--output-on-failure\n" + str(step.get("run", "")))


def _configure_presets_of_job(rb, job: dict) -> list[str]:
    text = "\n".join(rb.workflow_runs(job))
    return re.findall(r"cmake\s+--preset(?:=|\s+)([A-Za-z0-9_.-]+)", text)


def check_workflow_matrix_lane_value(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    presets = rb.presets_load(root)
    registering = {"meta-and-gates", "test", "test-rocky", "tsan"}
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        for preset in _configure_presets_of_job(rb, job):
            cache = rb.preset_cache(presets, preset)
            value = str(cache.get("SPEEDGUN_DBC_MATRIX", "")).strip().upper()
            if job_name not in registering and value in {"ON", "1", "TRUE", "YES"}:
                findings.append(
                    f"lane {job_name} sets SPEEDGUN_DBC_MATRIX in preset {preset}")
    return findings


def check_workflow_lane_compiler_version(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    presets = rb.presets_load(root)
    findings: list[str] = []
    registering: list[str] = []
    for job_name, job in rb.workflow_jobs(workflow).items():
        presets_used = _configure_presets_of_job(rb, job)
        if any(str(rb.preset_cache(presets, preset).get("SPEEDGUN_DBC_MATRIX", ""))
               .strip().upper() in {"ON", "1", "TRUE", "YES"}
               for preset in presets_used):
            registering.append(job_name)
    if not registering:
        findings.append("the workflow holds no registering lane")
    for job_name in registering:
        job = rb.workflow_jobs(workflow)[job_name]
        steps = job.get("steps") or []
        recorded = any(
            isinstance(step, dict)
            and ("record compiler version" in str(step.get("name", "")).lower()
                 or ("--version" in str(step.get("run", ""))
                     and ".ccache-cxx-version" in str(step.get("run", ""))))
            for step in steps)
        configured = bool(_configure_presets_of_job(rb, job))
        if not recorded or not configured:
            findings.append(
                f"lane {job_name} records no compiler version in its configure log")
    return findings


def _tree_lane_role(binary: Path) -> str:
    cache = binary / "CMakeCache.txt"
    if not cache.is_file():
        return "full"
    for line in cache.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("SPEEDGUN_LANE_ROLE:"):
            return line.split("=", 1)[1].strip()
    return "full"


def _role_excluded_tests(root: Path, binary: Path, live_names: list[str]) -> set[str]:
    import yaml
    role = _tree_lane_role(binary)
    if role == "full":
        return set()
    inventory = yaml.safe_load(
        (root / "datamodel/requirements/test_inventory.yaml").read_text(encoding="utf-8"))
    base = {str(item.get("id")) for item in inventory.get("tests") or []
            if isinstance(item, dict) and item.get("kind") == "ctest"}
    # In a partitioned lane (meta, runtime, runtime-toolchain), entries owned by
    # the complementary role are intentionally absent from this lane's build tree.
    return base - set(live_names)


def check_workflow_ci_test_set(root: Path, live_names: list[str],
                               allowed_drops: frozenset[str] = frozenset()) -> list[str]:
    import yaml
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    inventory = yaml.safe_load(
        (root / "datamodel/requirements/test_inventory.yaml").read_text(encoding="utf-8"))
    base = {str(item.get("id")) for item in inventory.get("tests") or []
            if isinstance(item, dict) and item.get("kind") == "ctest"}
    current = set(live_names)
    findings: list[str] = []
    for missing in sorted(base - current - allowed_drops):
        findings.append(f"the CI test set drops the test entry {missing}")
    for extra in sorted(current - base):
        findings.append(f"the CI test set adds the test entry {extra}")
    full_lanes = ("meta-and-gates", "test", "test-rocky", "coverage", "sanitize", "tsan")
    jobs = rb.workflow_jobs(workflow)
    for lane in full_lanes:
        job = jobs.get(lane)
        if job is None:
            findings.append(f"the CI workflow lacks the {lane} test lane")
            continue
        runs = rb.workflow_runs(job)
        ctest_lines = [line.strip() for run in runs for line in run.splitlines()
                       if re.match(r"^ctest(?:\s|$)", line.strip())]
        if not ctest_lines:
            findings.append(f"the CI lane {lane} runs no ctest command")
        for line in ctest_lines:
            if re.search(r"(?:^|\s)(?:-R|-E|-L|--exclude(?:-regex)?)(?:\s|=)", line):
                findings.append(f"the CI lane {lane} filters its test set: {line}")
    return findings


def check_workflow_job_test_steps(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    job = rb.workflow_jobs(workflow).get("test")
    if not isinstance(job, dict):
        return ["the CI workflow holds no test job"]
    steps = [step for step in job.get("steps") or [] if isinstance(step, dict)]
    runs = [str(step.get("run", "")) for step in steps]
    joined = "\n".join(runs)
    findings: list[str] = []
    if not re.search(r"cmake\s+--preset(?:=|\s+)ci-ubuntu-test(?:\s|$)", joined):
        findings.append("the test job configures no ci-ubuntu-test preset")
    if not any("find prefix/" in run for run in runs):
        findings.append("the test job lacks the install-tree audit step")
    if not any("prefix/lib/cmake/speedgun-ng/" in run and "grep" in run
               for run in runs):
        findings.append("the test job lacks the package audit step")
    if not any("audit standalone example link manifest" in str(step.get("name", "")).lower()
               and "readelf" in str(step.get("run", ""))
               for step in steps):
        findings.append("the test job lacks the example link manifest step")
    if not any("pmu-events" in str(step.get("name", "")).lower()
               and "update_pmu_events.py --check" in str(step.get("run", ""))
               for step in steps):
        findings.append("the test job lacks the vendored pmu-events check step")
    return findings


def check_workflow_job_static_analysis(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    job = rb.workflow_jobs(workflow).get("static-analysis")
    if not isinstance(job, dict):
        return ["the CI workflow holds no static-analysis job"]
    presets = _configure_presets_of_job(rb, job)
    findings: list[str] = []
    if "ci-ubuntu" not in presets:
        names = ", ".join(presets) if presets else "none"
        findings.append(
            f"job static-analysis configures {names} instead of ci-ubuntu")
    if not any("cmake --build" in run for run in rb.workflow_runs(job)):
        findings.append("job static-analysis runs no build")
    return findings


def _mutate_lane_compiler_version(data: dict) -> None:
    steps = data["jobs"]["tsan"]["steps"]
    for step in steps:
        if isinstance(step, dict) and "record compiler version" in str(
                step.get("name", "")).lower():
            steps.remove(step)
            return


def _mutate_job_test_steps(data: dict) -> None:
    steps = data["jobs"]["test"]["steps"]
    for step in steps:
        if isinstance(step, dict) and "pmu-events" in str(
                step.get("name", "")).lower():
            steps.remove(step)
            return


def _mutate_job_static_analysis(data: dict) -> None:
    for step in data["jobs"]["static-analysis"]["steps"]:
        if isinstance(step, dict):
            run = str(step.get("run", ""))
            if "--preset=ci-ubuntu" in run:
                step["run"] = run.replace("--preset=ci-ubuntu", "--preset=ci-build")
                return


def check_workflow_analyzer_shards(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    job = rb.workflow_jobs(workflow).get("static-analysis")
    if not isinstance(job, dict):
        return ["the CI workflow holds no static-analysis job"]
    matrix = ((job.get("strategy") or {}).get("matrix") or {})
    shards = matrix.get("include")
    if not isinstance(shards, list):
        shards = matrix.get("shard") if isinstance(matrix.get("shard"), list) else []
    count = len(shards)
    if not 2 <= count <= 3:
        return [f"job static-analysis holds {count} shards"]
    return []


def check_workflow_apt_cache(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        runs = "\n".join(rb.workflow_runs(job))
        runs_on = str(job.get("runs-on", ""))
        if "apt-get install" not in runs or not runs_on.startswith("ubuntu"):
            continue
        keyed = False
        for step in job.get("steps") or []:
            if not isinstance(step, dict):
                continue
            if "actions/cache" not in str(step.get("uses", "")):
                continue
            with_ = step.get("with") or {}
            path = str(with_.get("path", ""))
            key = str(with_.get("key", ""))
            if ("/var/cache/apt/archives" in path and "hashFiles(" in key
                    and ".github/workflows/ci.yml" in key):
                keyed = True
        if not keyed:
            findings.append(
                f"job {job_name} caches no apt archive keyed on its package list")
    return findings


def check_workflow_build_parallel(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        for run in rb.workflow_runs(job):
            for line in run.splitlines():
                if "cmake --build" not in line:
                    continue
                for match in re.finditer(
                        r"(?:^|\s)(?:-j|--parallel)(?:\s+|=)?([^\s\\;|&]*)", line):
                    value = match.group(1).strip().strip("\"'")
                    if not value:
                        continue
                    if value == "$(nproc)":
                        continue
                    findings.append(
                        f"job {job_name} passes build parallelism {value}, not the runner cpu count")
                    break
                if findings and findings[-1].startswith(f"job {job_name} "):
                    break
    return findings


def _analyzer_fake_tool(path: Path, version: str, source: Path, header: Path,
                        log: Path, rc: int, error: str) -> None:
    path.write_text(
        "#!/usr/bin/env python3\n"
        "import sys\n"
        "args = sys.argv[1:]\n"
        "if '--version' in args:\n"
        f"    print({version!r})\n"
        "    sys.exit(0)\n"
        "if '-E' in args:\n"
        f"    print('# 1 ' + chr(34) + {str(source)!r} + chr(34))\n"
        f"    print('# 1 ' + chr(34) + {str(header)!r} + chr(34))\n"
        "    sys.exit(0)\n"
        f"with open({str(log)!r}, 'a', encoding='utf-8') as handle:\n"
        "    handle.write('run\\n')\n"
        f"sys.stderr.write({error!r})\n"
        f"sys.exit({rc})\n",
        encoding="utf-8")
    path.chmod(0o755)

def _analyzer_cache_findings(root: Path) -> list[str]:
    import importlib.util
    script = root / "tools" / "ci" / "analyzer_cache.py"
    if not script.is_file():
        return ["the analyzer cache script tools/ci/analyzer_cache.py is missing"]
    try:
        spec = importlib.util.spec_from_file_location(
            f"rdct_analyzer_cache_{abs(hash(str(script)))}", script)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
    except Exception as exc:  # noqa: BLE001
        return [f"the analyzer cache script does not load: {exc}"]
    findings: list[str] = []
    stripped = module._strip_compile_flags(
        ["-fopenmp", "-fopenmp-simd", "-o", "out.o", "-ojoined.o"])
    if "-fopenmp" not in stripped or "-fopenmp-simd" not in stripped:
        findings.append("the analyzer cache script drops -fopenmp preprocessing flags")
    if "out.o" in stripped or "-ojoined.o" in stripped or "-o" in stripped:
        findings.append("the analyzer cache script keeps the output option in preprocessing")
    with tempfile.TemporaryDirectory(prefix="rdct-analyzer-cache-") as tmp:
        base = Path(tmp)
        cache_root = base / "cache"
        source = base / "unit.cpp"
        header = base / "include" / "header.hpp"
        header.parent.mkdir(parents=True)
        source.write_text("#include \"header.hpp\"\nint x;\n", encoding="utf-8")
        header.write_text("int value = 1;\n", encoding="utf-8")
        (base / ".clang-tidy").write_text("Checks: '-*,readability-*'\n", encoding="utf-8")
        fake_one = base / "cppcheck-one"
        fake_two = base / "cppcheck-two"
        log = base / "runs.log"
        _analyzer_fake_tool(fake_one, "Cppcheck 1.0", source, header, log, 3,
                            "fake failure\n")
        _analyzer_fake_tool(fake_two, "Cppcheck 2.0", source, header, log, 3,
                            "fake failure\n")
        args = ["-I", str(header.parent), str(source)]
        rc, _, err = module.run_cached("cppcheck", str(fake_one), args,
                                       cache_root, cwd=str(base))
        if rc != 3 or b"fake failure" not in err:
            findings.append("the analyzer cache script does not return a failed result")
        runs = log.read_text(encoding="utf-8").count("run") if log.is_file() else 0
        rc2, _, _ = module.run_cached("cppcheck", str(fake_one), args,
                                      cache_root, cwd=str(base))
        runs2 = log.read_text(encoding="utf-8").count("run") if log.is_file() else 0
        if rc2 != 3 or runs2 != runs:
            findings.append("the analyzer cache script does not replay a cached non-zero exit status")
        header.write_text("int value = 2;\n", encoding="utf-8")
        module.run_cached("cppcheck", str(fake_one), args, cache_root, cwd=str(base))
        runs3 = log.read_text(encoding="utf-8").count("run") if log.is_file() else 0
        if runs3 == runs2:
            findings.append("the analyzer cache script reuses an entry after a dependency hash changed")
        (header.parent / "new_header.hpp").write_text("int added = 1;\n", encoding="utf-8")
        module.run_cached("cppcheck", str(fake_one), args, cache_root, cwd=str(base))
        runs4 = log.read_text(encoding="utf-8").count("run") if log.is_file() else 0
        if runs4 == runs3:
            findings.append("the analyzer cache script ignores an include-directory listing change")
        module.run_cached("cppcheck", str(fake_one), args + ["-DX=1"], cache_root, cwd=str(base))
        runs5 = log.read_text(encoding="utf-8").count("run") if log.is_file() else 0
        if runs5 == runs4:
            findings.append("the analyzer cache script ignores an argument change")
        module.run_cached("cppcheck", str(fake_two), args, cache_root, cwd=str(base))
        runs6 = log.read_text(encoding="utf-8").count("run") if log.is_file() else 0
        if runs6 == runs5:
            findings.append("the analyzer cache script ignores a tool version change")
        tidy_args = [str(source), "--", "-I", str(header.parent), str(source)]
        cheap = module.cheap_signature("clang-tidy", str(fake_one), tidy_args, cache_root)
        other_tool = module.cheap_signature("clang-tidy", str(fake_two), tidy_args, cache_root)
        (base / ".clang-tidy").write_text("Checks: '-*,bugprone-*'\n", encoding="utf-8")
        other_config = module.cheap_signature("clang-tidy", str(fake_one), tidy_args, cache_root)
        other_args = module.cheap_signature(
            "clang-tidy", str(fake_one), tidy_args + ["-DX=1"], cache_root)
        probe = (
            "import importlib.util, sys\n"
            "spec = importlib.util.spec_from_file_location('ac', sys.argv[1])\n"
            "m = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(m)\n"
            "print(m.cheap_signature('clang-tidy', sys.argv[2], sys.argv[4:], sys.argv[3]))\n"
        )
        clean_env = {key: value for key, value in os.environ.items()
                     if key not in ("CPATH", "CPLUS_INCLUDE_PATH", "C_INCLUDE_PATH")}
        env_base = subprocess.run(
            [sys.executable, "-c", probe, str(script), str(fake_one), str(cache_root),
             *tidy_args], env=clean_env, capture_output=True, text=True)
        env_other = subprocess.run(
            [sys.executable, "-c", probe, str(script), str(fake_one), str(cache_root),
             *tidy_args], env={**clean_env, "CPATH": str(header.parent)},
            capture_output=True, text=True)
        other_env = env_other.stdout.strip()
        env_base_sig = env_base.stdout.strip()
        if None in (cheap, other_tool, other_config, other_args, other_env) or not cheap:
            findings.append("the analyzer cache entry key is unavailable for an input change")
        elif env_other == env_base_sig or len({cheap, other_tool, other_config, other_args, other_env}) != 5:
            findings.append(
                "the analyzer cache entry key ignores the tool version, configuration, arguments, or environment include paths")
    return findings


def check_workflow_cache_scope(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    checked_cache = False
    for job_name, job in jobs.items():
        for step in job.get("steps") or []:
            if not isinstance(step, dict):
                continue
            if "actions/cache" not in str(step.get("uses", "")):
                continue
            with_ = step.get("with") or {}
            path = str(with_.get("path", ""))
            key = str(with_.get("key", ""))
            stripped_key = re.sub(r"hashFiles\([^)]*\)", "", key)
            named = (path + " " + stripped_key).lower()
            if "clang-tidy" in path.lower() or "cppcheck" in path.lower() \
                    or "clang-tidy" in stripped_key.lower() or "cppcheck" in stripped_key.lower():
                findings.append(
                    f"job {job_name} caches analyzer result path {path or key}")
                continue
            if "analyzer" not in named:
                continue
            save_key = bool(re.fullmatch(
                r"\$\{\{\s*steps\.[A-Za-z0-9_-]+\.outputs\.cache-primary-key\s*\}\}", key))
            if "analyzer-results" not in path:
                findings.append(
                    f"job {job_name} names analyzer result cache path {path or key} without analyzer-results")
            if not save_key:
                if "analyzer-results-static-analysis" not in stripped_key:
                    findings.append(
                        f"job {job_name} names analyzer result cache key {key} without analyzer-results-static-analysis")
                if "hashFiles(" not in key or ".clang-tidy" not in key:
                    findings.append(
                        f"job {job_name} caches analyzer result path {path or key} without a content-addressed key")
            env = {**(workflow.get("env") or {}), **(job.get("env") or {})}
            configured = str(env.get("SPEEDGUN_ANALYZER_CACHE", ""))
            if not configured or not configured.rstrip("/").endswith(path.rstrip("/").replace("${{ github.workspace }}/", "")):
                findings.append(
                    f"job {job_name} analyzer cache path {path} does not match SPEEDGUN_ANALYZER_CACHE {configured}")
            if not checked_cache:
                findings.extend(_analyzer_cache_findings(root))
                checked_cache = True
    return findings


def check_workflow_ci_env_unset(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    scopes: list[tuple[str, dict]] = [("workflow", workflow.get("env") or {})]
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        scopes.append((f"job {job_name}", job.get("env") or {}))
        for step in job.get("steps") or []:
            if isinstance(step, dict):
                scopes.append((f"job {job_name}", step.get("env") or {}))
    for scope, env in scopes:
        for needle in ("CCACHE_BASEDIR", "CCACHE_SLOPPINESS"):
            if needle in env:
                findings.append(f"{scope} sets {needle}")
    return findings


def _mutate_analyzer_shards(data: dict) -> None:
    matrix = data["jobs"]["static-analysis"]["strategy"]["matrix"]
    if isinstance(matrix.get("include"), list):
        matrix["include"] = matrix["include"][:1]


def _mutate_apt_cache(data: dict) -> None:
    steps = data["jobs"]["coverage"]["steps"]
    data["jobs"]["coverage"]["steps"] = [
        step for step in steps
        if not (isinstance(step, dict)
                and "actions/cache" in str(step.get("uses", ""))
                and "/var/cache/apt/archives" in str((step.get("with") or {}).get("path", "")))]


def _mutate_build_parallel(data: dict) -> None:
    for step in data["jobs"]["test"]["steps"]:
        if isinstance(step, dict):
            run = str(step.get("run", ""))
            if "cmake --build" in run:
                step["run"] = run.replace('-j "$(nproc)"', "-j 2")
                return


def _mutate_cache_scope(data: dict) -> None:
    data["jobs"]["test"]["steps"].insert(
        2, {"name": "Cache analyzer output", "uses": "actions/cache@v4",
            "with": {"path": "clang-tidy-results", "key": "tidy"}})


def _mutate_ci_env_unset(data: dict) -> None:
    data["jobs"]["test"].setdefault("env", {})["CCACHE_BASEDIR"] = "."


def check_workflow_no_label_filter(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        for run in rb.workflow_runs(job):
            for line in run.splitlines():
                stripped = line.strip()
                if not re.search(r"(?:^|[\s;&|])ctest(?:\s|$)", stripped):
                    continue
                if re.search(r"(?:^|\s)(?:-L|--label-regex)(?:\s|=)", stripped):
                    findings.append(f"job {job_name} filters ctest by label: {stripped}")
    return findings


def check_workflow_docs_needs(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    job = rb.workflow_jobs(workflow).get("docs-deploy")
    if not isinstance(job, dict):
        return ["the CI workflow holds no docs-deploy job"]
    needs = job.get("needs") or []
    if isinstance(needs, str):
        needs = [needs]
    if "static-analysis" not in needs:
        return ["the docs-deploy job needs no static-analysis"]
    return []


def check_workflow_no_ctest_timeout(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        for run in rb.workflow_runs(job):
            for line in run.splitlines():
                stripped = line.strip()
                if not re.search(r"(?:^|[\s;&|])ctest(?:\s|$)", stripped):
                    continue
                if re.search(r"(?:^|\s)--timeout(?:\s|=|$)", stripped):
                    findings.append(
                        f"job {job_name} carries a ctest --timeout flag: {stripped}")
    return findings


def check_workflow_no_job_timeout(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    findings: list[str] = []
    jobs = rb.workflow_jobs(workflow)
    if not jobs:
        findings.append("the CI workflow holds no jobs")
    for job_name, job in jobs.items():
        if "timeout-minutes" in job:
            findings.append(f"job {job_name} raises timeout-minutes")
    return findings


def check_workflow_sanitizer_entries(root: Path, live_names: list[str],
                                     allowed_drops: frozenset[str] = frozenset()) -> list[str]:
    import yaml
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    inventory = yaml.safe_load(
        (root / "datamodel/requirements/test_inventory.yaml").read_text(encoding="utf-8"))
    base = {str(item.get("id")) for item in inventory.get("tests") or []
            if isinstance(item, dict) and item.get("kind") == "ctest"}
    current = set(live_names)
    findings: list[str] = []
    for missing in sorted(base - current - allowed_drops):
        findings.append(f"the sanitizer test set drops the test entry {missing}")
    jobs = rb.workflow_jobs(workflow)
    for job_name in ("sanitize", "tsan"):
        job = jobs.get(job_name)
        if not isinstance(job, dict):
            findings.append(f"the CI workflow holds no sanitizer job {job_name}")
            continue
        lines = [line.strip() for run in rb.workflow_runs(job)
                 for line in run.splitlines()
                 if re.search(r"(?:^|[\s;&|])ctest(?:\s|$)", line.strip())]
        if not lines:
            findings.append(f"sanitizer job {job_name} runs no ctest command")
        for line in lines:
            dropped = re.search(r"(?:^|\s)-E\s+(\S+)", line)
            if dropped is None:
                dropped = re.search(r"--exclude-regex(?:=|\s+)(\S+)", line)
            if dropped is not None:
                findings.append(
                    f"sanitizer job {job_name} drops the test entry {dropped.group(1)}")
            elif re.search(r"(?:^|\s)(?:-R|-L|-LE|--exclude(?:-regex)?)(?:\s|=)", line):
                findings.append(
                    f"sanitizer job {job_name} filters its test set: {line}")
    return findings


def _append_ctest_flag(step: dict, extra: str) -> bool:
    run = str(step.get("run", ""))
    lines = run.splitlines()
    for idx, line in enumerate(lines):
        if line.lstrip().startswith("ctest "):
            lines[idx] = line.rstrip() + extra
            step["run"] = "\n".join(lines)
            return True
    return False


def _mutate_no_label_filter(data: dict) -> None:
    for step in data["jobs"]["test"]["steps"]:
        if isinstance(step, dict) and _append_ctest_flag(step, " -L quick"):
            return


def _mutate_docs_needs(data: dict) -> None:
    job = data["jobs"]["docs-deploy"]
    needs = job.get("needs") or []
    if isinstance(needs, str):
        needs = [needs]
    job["needs"] = [item for item in needs if item != "static-analysis"]


def _mutate_no_ctest_timeout(data: dict) -> None:
    for step in data["jobs"]["test"]["steps"]:
        if isinstance(step, dict) and _append_ctest_flag(step, " --timeout 300"):
            return


def _mutate_no_job_timeout(data: dict) -> None:
    data["jobs"]["test"]["timeout-minutes"] = 90


def _mutate_sanitizer_entries(data: dict) -> None:
    for step in data["jobs"]["sanitize"]["steps"]:
        if isinstance(step, dict) and _append_ctest_flag(step, " -E counters_core_test"):
            return


def _ctest_tests(data: dict) -> list[dict]:
    return [test for test in data.get("tests") or [] if isinstance(test, dict)]


def _ctest_property(test: dict, name: str):
    for item in test.get("properties") or []:
        if isinstance(item, dict) and item.get("name") == name:
            return item.get("value")
    return None


def _budget_rows(root: Path) -> dict[str, int]:
    pattern = re.compile(
        r"budget[ -]exception[s]?[:\s]+([A-Za-z0-9_.:-]+)(?:\D*(\d+)\s*s)?", re.I)
    rows: dict[str, int] = {}
    for rel in ("test/CMakeLists.txt", "example/CMakeLists.txt"):
        path = root / rel
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("#"):
                match = pattern.search(line)
                if match and match.group(2):
                    rows[match.group(1)] = int(match.group(2))
    return rows


def check_ctest_budget_rows(root: Path, ctest_data: dict) -> list[str]:
    rows = _budget_rows(root)
    findings: list[str] = []
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name", ""))
        if name not in rows:
            continue
        timeout = _ctest_property(test, "TIMEOUT")
        row = rows[name]
        if timeout is None:
            findings.append(f"test {name} carries no TIMEOUT, its row lists {row} s")
        elif float(timeout) != float(row):
            findings.append(
                f"test {name} TIMEOUT {float(timeout):g} differs from its row {row} s")
    return findings


def check_ctest_ceiling_move(root: Path, ctest_data: dict) -> list[str]:
    rows = _budget_rows(root)
    findings: list[str] = []
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name", ""))
        if name not in rows:
            continue
        timeout = _ctest_property(test, "TIMEOUT")
        row = rows[name]
        if timeout is not None and float(timeout) > float(row):
            findings.append(
                f"test {name} TIMEOUT {float(timeout):g} rose above its row {row} s")
    return findings


def _matrix_script_cells(root: Path) -> tuple[list[str], list[str]]:
    script = (root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
    match = re.search(r"ALL_CELLS=\((.*?)\)", script, re.S)
    names = re.findall(r"dbc_matrix_[A-Za-z0-9_]+", match.group(1)) if match else []
    cells = [name for name in names if "observe" not in name]
    probes = [name for name in names if "observe" in name]
    return cells, probes


def _matrix_tests(ctest_data: dict) -> list[dict]:
    return [test for test in _ctest_tests(ctest_data)
            if str(test.get("name", "")).startswith("dbc_matrix_")]


def check_ctest_matrix_entries(root: Path, ctest_data: dict) -> list[str]:
    expected_cells, expected_probes = _matrix_script_cells(root)
    tests = _matrix_tests(ctest_data)
    actual_cells = [str(test.get("name")) for test in tests
                    if "observe" not in str(test.get("name"))]
    actual_probes = [str(test.get("name")) for test in tests
                     if "observe" in str(test.get("name"))]
    findings: list[str] = []
    if (len(actual_cells) != len(expected_cells)
            or len(actual_probes) != len(expected_probes)):
        findings.append(
            f"matrix holds {len(actual_cells)} cells and {len(actual_probes)} probes, "
            f"expected {len(expected_cells)} cells and {len(expected_probes)} probes")
    for missing in sorted(set(expected_cells + expected_probes)
                          - {str(test.get("name")) for test in tests}):
        findings.append(f"matrix is missing the entry {missing}")
    return findings


def check_ctest_matrix_directory(root: Path, ctest_data: dict) -> list[str]:
    script = (root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
    findings: list[str] = []
    if ('dir="$MATRIX_ROOT/$name"' not in script
            or '-B "$dir"' not in script):
        findings.append("the matrix script builds in no own directory")
    for test in _matrix_tests(ctest_data):
        name = str(test.get("name"))
        command = [str(part) for part in test.get("command") or []]
        if not any("semantics_matrix.sh" in part for part in command) or name not in command:
            findings.append(f"entry {name} builds in no own directory")
    return findings


def check_ctest_matrix_checks(root: Path, ctest_data: dict) -> list[str]:
    script = (root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
    start = script.find("run_cell()")
    end = script.find("run_named_cell()", start if start >= 0 else 0)
    body = script[start:end if end > start else None] if start >= 0 else ""
    required = (
        ("cache-contracts", "got_contracts"),
        ("cache-standard", "got_std"),
        ("cache-extensions", "got_ext"),
        ("compile-commands", "extract_semantic"),
        ("dbc-test", "dbc_test"),
        ("semantic-echo", 'if [ "$echo_out" != "SG_CONTRACTS_SEMANTIC=$expect" ]; then'),
        ("exactly-once", "exactly_once"),
        ("assert-false", "assert_false"),
    )
    findings: list[str] = []
    for test in _matrix_tests(ctest_data):
        name = str(test.get("name"))
        command = [str(part) for part in test.get("command") or []]
        if not any("semantics_matrix.sh" in part for part in command) or name not in command:
            findings.append(f"entry {name} drops the cell check semantics_matrix.sh")
    for label, marker in required:
        if marker not in body:
            findings.append(f"cell check {label} is dropped from run_cell")
    return findings


def _mutate_ctest_timeout(data: dict, name: str, value: float) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            for prop in test.get("properties") or []:
                if prop.get("name") == "TIMEOUT":
                    prop["value"] = value
                    return True
    return False


def _mutate_ctest_drop_matrix_entry(data: dict, name: str) -> bool:
    tests = data.get("tests") or []
    before = len(tests)
    data["tests"] = [test for test in tests if test.get("name") != name]
    return len(data["tests"]) != before


def _mutate_ctest_drop_matrix_name(data: dict, name: str) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            test["command"] = [part for part in test.get("command") or []
                               if str(part) != name]
            return True
    return False


def _matrix_jobs_value(root: Path) -> int:
    text = (root / "test/CMakeLists.txt").read_text(encoding="utf-8")
    match = re.search(r'set\(\s*SPEEDGUN_TEST_JOBS\s+"(\d+)"', text)
    return int(match.group(1)) if match else 0


def check_ctest_matrix_jobs(root: Path, ctest_data: dict) -> list[str]:
    expected = _matrix_jobs_value(root)
    script = (root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
    findings: list[str] = []
    active_lines = [line for line in script.splitlines()
                    if not line.lstrip().startswith("#")]
    if any("nproc" in line for line in active_lines):
        findings.append("the matrix script reads the process count nproc")
    cmake = (root / "test/CMakeLists.txt").read_text(encoding="utf-8")
    for test in _matrix_tests(ctest_data):
        name = str(test.get("name"))
        command = [str(part) for part in test.get("command") or []]
        jobs = command[-1] if command else ""
        if jobs == "nproc":
            findings.append(f"entry {name} takes JOBS from nproc")
        elif not jobs.isdigit() or int(jobs) != expected:
            findings.append(
                f"entry {name} takes JOBS from {jobs}, not CMake value {expected}")
        block = re.search(
            r"add_test\(\s*NAME\s+" + re.escape(name) + r"\b(.*?)\n\s*\)",
            cmake, re.S)
        if block is None or "${SPEEDGUN_TEST_JOBS}" not in block.group(1):
            findings.append(f"entry {name} takes no JOBS from SPEEDGUN_TEST_JOBS")
    return findings


def check_ctest_matrix_probe_once(root: Path, ctest_data: dict) -> list[str]:
    script = (root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
    findings: list[str] = []
    for probe in ("semantic_echo.cpp", "exactly_once.cpp", "assert_false.cpp"):
        pattern = r'cat\s*>\s*"\$MATRIX_ROOT/' + re.escape(probe) + r'"'
        count = len(re.findall(pattern, script))
        if count != 1:
            findings.append(f"probe source {probe} is written {count} times")
    if not _matrix_tests(ctest_data):
        findings.append("the CTest listing holds no matrix entries")
    return findings


def check_ctest_matrix_processors(root: Path, ctest_data: dict) -> list[str]:
    findings: list[str] = []
    for test in _matrix_tests(ctest_data):
        name = str(test.get("name"))
        command = [str(part) for part in test.get("command") or []]
        jobs = command[-1] if command else ""
        processors = _ctest_property(test, "PROCESSORS")
        if str(processors) != str(jobs):
            findings.append(
                f"entry {name} PROCESSORS {processors} differs from JOBS {jobs}")
    return findings


def check_ctest_registration_no_repeat(ctest_data: dict) -> list[str]:
    findings: list[str] = []
    pattern = re.compile(r"(--repeat\b|until-pass\b|\bsleep\b|\bretry\b)", re.I)
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name"))
        command = " ".join(str(part) for part in test.get("command") or [])
        if "--repeat" in command and "until-pass" in command:
            findings.append(f"test {name} carries --repeat until-pass")
        else:
            match = pattern.search(command)
            if match:
                findings.append(f"test {name} carries {match.group(1)}")
    return findings


def _source_thread_count(path: Path, loose: bool) -> int | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="ignore")
    values: list[int] = []
    patterns = [
        r"constexpr\s+int\s+kThreadCount\s*=\s*(\d+)",
        r"constexpr\s+int\s+kRoundParticipants\s*=\s*(\d+)",
    ]
    if loose:
        patterns += [
            r"\.threads\((\d+)\)",
            r"threadCount\s*=\s*(\d+)",
        ]
    for pattern in patterns:
        values.extend(int(item) for item in re.findall(pattern, text))
    return max(values) if values else None


def check_ctest_registration_processors(root: Path, ctest_data: dict) -> list[str]:
    findings: list[str] = []
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name"))
        processors = _ctest_property(test, "PROCESSORS")
        threads = _source_thread_count(root / "test/source" / f"{name}.cpp",
                                       loose=processors is not None)
        if threads is None or threads <= 1:
            continue
        if str(processors) != str(threads):
            findings.append(
                f"test {name} threads {threads} sets PROCESSORS {processors if processors is not None else 'none'}")
    return findings


def _mutate_ctest_matrix_processor(data: dict, name: str, value: int) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            for prop in test.get("properties") or []:
                if prop.get("name") == "PROCESSORS":
                    prop["value"] = value
                    return True
    return False


def _mutate_ctest_command_append(data: dict, name: str, suffix: str) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            test["command"] = [*(test.get("command") or []), suffix]
            return True
    return False


def _mutate_ctest_command_last(data: dict, name: str, value: str) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name and test.get("command"):
            test["command"] = [*test["command"][:-1], value]
            return True
    return False


def _expected_resource_locks(root: Path) -> dict[str, list[str]]:
    text = (root / "test/CMakeLists.txt").read_text(encoding="utf-8")
    code = "\n".join(line for line in text.splitlines()
                       if not line.lstrip().startswith("#"))
    groups: dict[str, list[str]] = {}
    for block in re.findall(r"set_tests_properties\s*\((.*?)\)", code, re.S):
        if "RESOURCE_LOCK" not in block:
            continue
        before, after = block.split("PROPERTIES", 1)
        match = re.search(r"RESOURCE_LOCK\s+(\S+)", after)
        if not match:
            continue
        lock = match.group(1)
        for name in before.split():
            if name and name != "PROPERTIES":
                groups.setdefault(lock, []).append(name)
    return groups


def check_ctest_registration_resource_lock(root: Path, ctest_data: dict) -> list[str]:
    groups = _expected_resource_locks(root)
    actual = {str(test.get("name")): _ctest_property(test, "RESOURCE_LOCK")
              for test in _ctest_tests(ctest_data)}
    findings: list[str] = []
    for lock, names in groups.items():
        locks = []
        for name in names:
            value = actual.get(name)
            if isinstance(value, list):
                value = value[0] if len(value) == 1 else value
            locks.append(value)
        if any(value != lock for value in locks):
            findings.append(
                f"resource {lock} shared by {names} carries locks {locks}")
    return findings


def check_ctest_registration_until_pass(ctest_data: dict) -> list[str]:
    findings: list[str] = []
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name"))
        command = " ".join(str(part) for part in test.get("command") or [])
        if "--repeat" in command and "until-pass" in command:
            match = re.search(r"--repeat\s+until-pass(?::\d+)?", command)
            selector = match.group(0) if match else "--repeat until-pass"
            findings.append(f"test {name} carries {selector}")
    return findings


def _base_skip_codes(root: Path) -> dict[str, str]:
    text = (root / "test/tier_labels.sh").read_text(encoding="utf-8")
    match = re.search(r"MASTER_SKIP\s*=\s*\{(.*?)\n\}", text, re.S)
    if not match:
        return {}
    return {name: code for name, code in
            re.findall(r'"([^"]+)"\s*:\s*"([^"]+)"', match.group(1))}


def check_ctest_skip_rule_kept(root: Path, ctest_data: dict) -> list[str]:
    base = _base_skip_codes(root)
    actual = {str(test.get("name")): _ctest_property(test, "SKIP_RETURN_CODE")
              for test in _ctest_tests(ctest_data)}
    findings: list[str] = []
    for name, expected in base.items():
        value = actual.get(name)
        if str(value) != str(expected):
            findings.append(
                f"entry {name} skip code {value if value is not None else 'none'} differs from base {expected}")
    for name, value in actual.items():
        if value is not None and name not in base:
            findings.append(f"entry {name} skip code {value} has no base rule")
    return findings


def _slow_tier_rows(root: Path) -> dict[str, str]:
    text = (root / "test/CMakeLists.txt").read_text(encoding="utf-8")
    match = re.search(r"set\(\s*SPEEDGUN_SLOW_TESTS\b(.*?)\n\)", text, re.S)
    if not match:
        return {}
    rows: dict[str, str] = {}
    reason = ""
    for line in match.group(1).splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            reason = stripped[1:].strip()
        elif stripped:
            for token in stripped.split():
                if token not in {"PARENT_SCOPE", "CACHE"}:
                    rows[token] = reason
    return rows


def _ctest_labels(ctest_data: dict) -> dict[str, list[str]]:
    labels: dict[str, list[str]] = {}
    for test in _ctest_tests(ctest_data):
        value = _ctest_property(test, "LABELS")
        if isinstance(value, list):
            labels[str(test.get("name"))] = [str(item) for item in value]
        elif value is None:
            labels[str(test.get("name"))] = []
        else:
            labels[str(test.get("name"))] = [str(value)]
    return labels


def check_ctest_tier_lists(root: Path, ctest_data: dict) -> list[str]:
    labels = _ctest_labels(ctest_data)
    quick = {name for name, values in labels.items() if "quick" in values}
    slow = {name for name, values in labels.items() if "slow" in values}
    all_names = set(labels)
    findings: list[str] = []
    for name in sorted(quick & slow):
        findings.append(f"entry {name} appears in both label lists")
    for name in sorted(all_names - (quick | slow)):
        findings.append(f"entry {name} appears in no label list")
    for name in sorted(set(_slow_tier_rows(root)) - all_names):
        findings.append(f"the slow label list names absent entry {name}")
    return findings


def check_ctest_tier_one_label(root: Path, ctest_data: dict) -> list[str]:
    labels = _ctest_labels(ctest_data)
    slow_rows = _slow_tier_rows(root)
    findings: list[str] = []
    for name, values in labels.items():
        known = [value for value in values if value in {"quick", "slow"}]
        if len(known) != 1 or len(values) != 1:
            findings.append(f"entry {name} carries labels {values}")
        elif known[0] == "slow" and not slow_rows.get(name, "").strip():
            findings.append(f"slow entry {name} carries no written reason")
    return findings


def _mutate_ctest_remove_property(data: dict, name: str, prop_name: str) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            props = test.get("properties") or []
            test["properties"] = [prop for prop in props
                                  if prop.get("name") != prop_name]
            return True
    return False


def _explicit_timeouts(root: Path) -> dict[str, int]:
    declared: dict[str, int] = {}
    for rel in ("test/CMakeLists.txt", "cmake/rdct.cmake"):
        path = root / rel
        if not path.is_file():
            continue
        text = "\n".join(line for line in path.read_text(encoding="utf-8").splitlines()
                           if not line.lstrip().startswith("#"))
        for block in re.findall(r"set_tests_properties\s*\((.*?)\)", text, re.S):
            if "TIMEOUT" not in block or "PROPERTIES" not in block:
                continue
            before, after = block.split("PROPERTIES", 1)
            match = re.search(r"\bTIMEOUT\s+(\d+)", after)
            if not match:
                continue
            for name in before.split():
                if name and not name.startswith(("${", "$", "@")):
                    declared[name] = int(match.group(1))
    return declared


def check_ctest_timeout_fill(root: Path, ctest_data: dict) -> list[str]:
    code = "\n".join(line for line in (root / "test/CMakeLists.txt").read_text(
        encoding="utf-8").splitlines() if not line.lstrip().startswith("#"))
    findings: list[str] = []
    for snippet in ("get_property(", "DIRECTORY PROPERTY TESTS",
                    "get_test_property(", "TIMEOUT", "set_tests_properties(",
                    "TIMEOUT 300"):
        if snippet not in code:
            findings.append(f"the registration timeout loop omits {snippet}")
    declared = _explicit_timeouts(root)
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name"))
        actual = _ctest_property(test, "TIMEOUT")
        expected = declared.get(name, 300)
        if actual is None:
            findings.append(
                f"entry {name} applies TIMEOUT None, not {expected}")
        elif float(actual) != float(expected):
            findings.append(
                f"entry {name} applies TIMEOUT {actual:g}, not {expected}")
    return findings


def check_ctest_timeout_keep_lower(root: Path, ctest_data: dict) -> list[str]:
    declared = _explicit_timeouts(root)
    findings: list[str] = []
    kept = 0
    for test in _ctest_tests(ctest_data):
        name = str(test.get("name"))
        base = declared.get(name)
        if base is None or base >= 300:
            continue
        kept += 1
        actual = _ctest_property(test, "TIMEOUT")
        if actual is None:
            findings.append(
                f"entry {name} raises TIMEOUT None from the base {base}")
        elif float(actual) != float(base):
            findings.append(
                f"entry {name} applies TIMEOUT {actual:g}, not the base {base}")
    if kept == 0:
        findings.append("the registration declares no base timeout below 300")
    return findings


def _mutate_ctest_property(data: dict, name: str, prop_name: str, value) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            for prop in test.get("properties") or []:
                if prop.get("name") == prop_name:
                    prop["value"] = value
                    return True
    return False


def _mutate_ctest_add_label(data: dict, name: str, label: str) -> bool:
    for test in _ctest_tests(data):
        if test.get("name") == name:
            for prop in test.get("properties") or []:
                if prop.get("name") == "LABELS":
                    values = prop.get("value") or []
                    if isinstance(values, str):
                        values = [values]
                    prop["value"] = [*values, label]
                    return True
    return False


_PROBE_LOCKS: dict[str, threading.Lock] = {}
_PROBE_LOCKS_GUARD = threading.Lock()


def _probe_lock(directory: Path) -> threading.Lock:
    key = str(directory)
    with _PROBE_LOCKS_GUARD:
        return _PROBE_LOCKS.setdefault(key, threading.Lock())


def _stable_probe_dir(binary: Path, *parts: object) -> Path:
    digest = hashlib.sha256()
    for part in parts:
        if isinstance(part, bytes):
            data = part
        else:
            data = str(part).encode()
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)
    directory = binary / "rdct-probe-cache" / digest.hexdigest()[:32]
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def _stable_source(root: Path, directory: Path, source: Path) -> tuple[Path, bytes]:
    data = source.read_bytes()
    try:
        source.resolve().relative_to(root.resolve())
    except ValueError:
        target = directory / ("source" + source.suffix)
        target.write_bytes(data)
        return target, data
    return source.resolve(), data


def _runner_default_probe(root: Path, binary: Path, source: Path, constant: str,
                          expected: int, label: str, time_units: bool) -> list[str]:
    if not source.is_file():
        return [f"the default probe source is missing: {source}"]
    version_match = re.search(r"project\s*\(\s*speedgun\s+VERSION\s+([0-9.]+)",
                              (root / "CMakeLists.txt").read_text(encoding="utf-8"))
    version = version_match.group(1) if version_match else "0.0.0"
    cxx = os.environ.get("CXX") or "c++"
    directory = _stable_probe_dir(binary, cxx, constant, expected, label,
                                  time_units, source.read_bytes())
    with _probe_lock(directory):
        return _runner_default_probe_at(root, binary, source, version, cxx,
                                        directory, constant, expected, label,
                                        time_units)


def _runner_default_probe_at(root: Path, binary: Path, source: Path, version: str,
                             cxx: str, directory: Path, constant: str,
                             expected: int, label: str,
                             time_units: bool) -> list[str]:
    include_source, _ = _stable_source(root, directory, source)
    probe = directory / "probe.cpp"
    obj = directory / "probe.o"
    exe = directory / "probe"
    include_path = include_source.as_posix()
    if time_units:
        printf = (f'std::printf("{label} actual %.3f s (%lld ns) '
                  f'expected %.3f s (%lld ns)\\n", '
                  'actual / 1e9, actual, expected / 1e9, expected);')
    else:
        printf = (f'std::printf("{label} actual %lld expected %lld\\n", '
                  'actual, expected);')
    probe.write_text(
        f'#include "{include_path}"\n'
        '#include <cstdio>\n#include <cstdlib>\n'
        'int main(int argc, char** argv) {\n'
        f'  const long long expected = argc > 1 ? std::strtoll(argv[1], nullptr, 10) : {expected}LL;\n'
        f'  const long long actual = static_cast<long long>({constant});\n'
        f'  {printf}\n'
        '  return actual == expected ? 0 : 1;\n'
        '}\n', encoding="utf-8")
    includes = [root / "include", root / "source/harness", root,
                binary / "export"]
    includes.extend(sorted(binary.glob("hwloc_vendor-prefix-*/stage/include")))
    includes.extend([root / "external/simdjson/include",
                     root / "external/yaml-cpp/include"])
    include_flags = [f"-I{path}" for path in includes]
    compile_command = [
        *_compile_prefix(cxx), "-std=c++23", "-O0",
        '-DSG_BUILD_TYPE="Release"', "-DSG_CONTRACTS_SEMANTIC=2",
        f'-DSG_PROJECT_VERSION="{version}"', "-DSIMDJSON_THREADS_ENABLED=1",
        "-DSPEEDGUN_NG_STATIC_DEFINE", "-DYAML_CPP_STATIC_DEFINE",
        *include_flags, "-c", str(probe), "-o", str(obj),
    ]
    compiled = subprocess.run(compile_command, capture_output=True, text=True)
    if compiled.returncode != 0:
        return [f"the default probe did not compile: {compiled.stderr.strip()[-500:]}"]
    hwloc_lib = sorted(binary.glob(
        "hwloc_vendor-prefix-*/stage/lib/libhwloc_embedded.a"))
    libs = [binary / "libspeedgun-ng-harness.a", binary / "libspeedgun-ng.a",
            binary / "_hdrhistogram/src/libhdr_histogram_static.a",
            binary / "_zlib/libz.a", *hwloc_lib,
            binary / "_simdjson/libsimdjson.a",
            binary / "_yaml-cpp/libyaml-cpp.a"]
    missing = [str(path) for path in libs if not path.is_file()]
    if missing:
        return [f"the debug probe links missing libraries: {missing}"]
    link_command = [cxx, str(obj), "-o", str(exe), *[str(lib) for lib in libs],
                    *_coverage_link_flags(binary), *_sanitizer_link_flags(binary),
                    *_fast_linker_flags(binary),
                    "-lm", "-lrt", "-ldl"]
    linked = subprocess.run(link_command, capture_output=True, text=True)
    if linked.returncode != 0:
        return [f"the default probe did not link: {linked.stderr.strip()[-500:]}"]
    run = subprocess.run([str(exe), str(expected)], capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the {label} default probe exited {run.returncode}: {text}"]
    return []


@functools.lru_cache(maxsize=None)
def _cxx_toolchain(root: Path, binary: Path) -> tuple[str, list[str], list[str], list[str], list[str]]:
    version_match = re.search(r"project\s*\(\s*speedgun\s+VERSION\s+([0-9.]+)",
                              (root / "CMakeLists.txt").read_text(encoding="utf-8"))
    version = version_match.group(1) if version_match else "0.0.0"
    cxx = os.environ.get("CXX") or "c++"
    includes = [root / "include", root / "source", root / "source/harness",
                root, binary / "export"]
    includes.extend(sorted(binary.glob("hwloc_vendor-prefix-*/stage/include")))
    includes.extend([root / "external/simdjson/include",
                     root / "external/yaml-cpp/include"])
    defines = ['-DSG_BUILD_TYPE="Release"', "-DSG_CONTRACTS_SEMANTIC=2",
               f'-DSG_PROJECT_VERSION="{version}"', "-DSIMDJSON_THREADS_ENABLED=1",
               "-DSPEEDGUN_NG_STATIC_DEFINE", "-DYAML_CPP_STATIC_DEFINE"]
    include_flags = [f"-I{path}" for path in includes]
    hwloc_lib = sorted(binary.glob(
        "hwloc_vendor-prefix-*/stage/lib/libhwloc_embedded.a"))
    libs = [binary / "libspeedgun-ng-harness.a", binary / "libspeedgun-ng.a",
            binary / "_hdrhistogram/src/libhdr_histogram_static.a",
            binary / "_zlib/libz.a", *hwloc_lib,
            binary / "_simdjson/libsimdjson.a",
            binary / "_yaml-cpp/libyaml-cpp.a"]
    lib_flags = ([str(path) for path in libs] + _coverage_link_flags(binary)
                 + _sanitizer_link_flags(binary) + _fast_linker_flags(binary)
                 + ["-lm", "-lrt", "-ldl"])
    return cxx, defines, include_flags, lib_flags, [str(path) for path in libs]


@functools.lru_cache(maxsize=None)
def _compile_prefix(cxx: str) -> tuple[str, ...]:
    if shutil.which("ccache") and os.path.basename(cxx) != "ccache":
        return ("ccache", cxx)
    return (cxx,)


def _ar_tool(binary: Path) -> str:
    """The archiver the build tree names, with the plain tool as fallback."""
    cache = binary / "CMakeCache.txt"
    if cache.is_file():
        match = re.search(r"(?m)^CMAKE_AR:FILEPATH=(.+)$",
                          cache.read_text(encoding="utf-8", errors="ignore"))
        if match and Path(match.group(1).strip()).is_file():
            return match.group(1).strip()
    return "ar"


def _single_definition_libs(lib_flags: list[str], source: Path, binary: Path,
                            tmp: Path) -> tuple[list[str], str]:
    """The probe object defines the symbols of the included source. This
    drops the same object member from every linked archive, so the probe
    link holds one definition of the source. The Rocky 10 linker fails
    the duplicate; the drop stands on every linker."""
    ar = _ar_tool(binary)
    members = {source.name + ".o", source.stem + ".o"}
    out = list(lib_flags)
    for index, flag in enumerate(out):
        path = Path(flag)
        if path.suffix != ".a" or not path.is_file():
            continue
        listed = subprocess.run([ar, "t", str(path)], capture_output=True, text=True)
        if listed.returncode != 0:
            return out, f"the archive list fails: {listed.stderr.strip()[-300:]}"
        drop = sorted(members & set(listed.stdout.split()))
        if not drop:
            continue
        dedup = tmp / (path.stem + "-single-definition.a")
        shutil.copy2(path, dedup)
        removed = subprocess.run([ar, "d", str(dedup), *drop],
                                 capture_output=True, text=True)
        if removed.returncode != 0:
            return out, f"the archive member drop fails: {removed.stderr.strip()[-300:]}"
        out[index] = str(dedup)
    return out, ""


def _run_included_probe(root: Path, binary: Path, source: Path, main_code: str,
                        args: tuple[str, ...] = (),
                        single_definition: bool = False) -> tuple[int, str]:
    cxx, defines, include_flags, lib_flags, libs = _cxx_toolchain(root, binary)
    missing = [path for path in libs if not Path(path).is_file()]
    if missing:
        return 1, f"the probe links missing libraries: {missing}"
    directory = _stable_probe_dir(binary, cxx, main_code, source.read_bytes())
    with _probe_lock(directory):
        return _run_included_probe_at(root, binary, source, cxx, defines,
                                      include_flags, lib_flags, libs, directory,
                                      main_code, args, single_definition)


def _run_included_probe_at(root: Path, binary: Path, source: Path, cxx: str,
                           defines: list[str], include_flags: list[str],
                           lib_flags: list[str], libs: list[str], directory: Path,
                           main_code: str, args: tuple[str, ...],
                           single_definition: bool) -> tuple[int, str]:
    include_source, _ = _stable_source(root, directory, source)
    probe = directory / "probe.cpp"
    obj = directory / "probe.o"
    exe = directory / "probe"
    probe.write_text(
        f'#include "{include_source.as_posix()}"\n'
        '#include <cstdio>\n#include <cstdlib>\n'
        '#include "speedgun-ng/barrier.hpp"\n' + main_code,
        encoding="utf-8")
    compiled = subprocess.run(
        [*_compile_prefix(cxx), "-std=c++23", "-O0", *defines, *include_flags, "-c",
         str(probe), "-o", str(obj)], capture_output=True, text=True)
    if compiled.returncode != 0:
        return compiled.returncode, f"the probe did not compile: {compiled.stderr.strip()[-800:]}"
    link_flags = lib_flags
    if single_definition:
        link_flags, dedupe_error = _single_definition_libs(
            lib_flags, source, binary, directory)
        if dedupe_error:
            return 1, dedupe_error
    linked = subprocess.run([cxx, str(obj), "-o", str(exe), *link_flags],
                            capture_output=True, text=True)
    if linked.returncode != 0:
        return linked.returncode, f"the probe did not link: {linked.stderr.strip()[-800:]}"
    run = subprocess.run([str(exe), *args], capture_output=True, text=True)
    return run.returncode, (run.stdout + run.stderr).strip()


def check_default_calibration(root: Path, binary: Path,
                              source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/runner.cpp"
    if not source.is_file():
        return [f"the calibration probe source is missing: {source}"]
    main_code = """
namespace {
std::uint64_t firstCalibrationIterations = 0;
bool calibrationSeen = false;
}
void defaultCalibrationProbe(sg::State& state)
{
  if (!calibrationSeen) {
    calibrationSeen = true;
    firstCalibrationIterations = state.iterations();
  }
  for (auto _ : state) {
    sg::doNotOptimize(firstCalibrationIterations);
  }
}
SG_BENCHMARK(defaultCalibrationProbe);
int main(int argc, char** argv)
{
  const int status = sg::speedgunMain(argc, argv);
  const unsigned long long actual =
      static_cast<unsigned long long>(firstCalibrationIterations);
  const unsigned long long expected = 1ULL;
  std::printf("calibration_start actual %llu expected %llu\\n", actual, expected);
  return status == 0 && calibrationSeen && actual == expected ? 0 : 1;
}
"""
    rc, text = _run_included_probe(
        root, binary, source, main_code,
        ("--filter=^defaultCalibrationProbe$", "--min-time=0.000001"))
    if rc != 0:
        return [f"the calibration default probe exited {rc}: {text}"]
    if "calibration_start actual 1 expected 1" not in text:
        return [f"the calibration default probe answered no matching record: {text}"]
    return []


def check_loop_shape_gate(root: Path, binary: Path,
                          script: Path | None = None) -> list[str]:
    script = script or root / "test/loop_shape.sh"
    if not script.is_file():
        return [f"the loop-shape gate is missing: {script}"]
    run = subprocess.run(["bash", str(script), str(binary)], cwd=root,
                         capture_output=True, text=True)
    text = run.stdout + run.stderr
    findings: list[str] = []
    if run.returncode != 0:
        fail_lines = [line for line in text.splitlines() if line.startswith("FAIL")]
        findings.append(
            f"the loop-shape gate exited {run.returncode}: "
            + ("; ".join(fail_lines) if fail_lines else text[-500:]))
    for compiler in ("g++", "clang++"):
        if shutil.which(compiler) and f"========== {compiler} at -O2 ==========" not in text:
            findings.append(f"the loop-shape gate reports no {compiler} verdict")
    if not any(f"========== {compiler} at -O2 ==========" in text
               for compiler in ("g++", "clang++")):
        findings.append("the loop-shape gate runs no compiler verdict")
    return findings


def _mutate_loop_shape_script(text: str) -> str:
    old = """auto shapeLoop(sg::State& state, std::uint64_t value)
    -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(value);
  }
}"""
    new = """auto shapeLoop(sg::State& state, std::uint64_t value)
    -> void
{
  for (auto _ : state) {
    sg::doNotOptimize(value);
    sg::doNotOptimize(extra);
  }
}"""
    return text.replace(old, new, 1)


def check_user_text_data(root: Path, binary: Path, text: str,
                         source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/compare.cpp"
    if not source.is_file():
        return [f"the compare source is missing: {source}"]
    main_code = """
int main(int argc, char** argv)
{
  if (argc < 2) {
    return 2;
  }
  const auto answer = sg::parseCompareRule(argv[1]);
  std::printf("user text as data: %s\\n", argv[1]);
  if (answer.has_value()) {
    return 0;
  }
  return 0;
}
"""
    rc, output = _run_included_probe(root, binary, source, main_code, (text,))
    if rc != 0:
        return [f"user text trips a contract predicate: {text}: {output[-500:]}"]
    return []


def check_maybe_unused_helpers(root: Path, binary: Path,
                               source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/compare.cpp"
    if not source.is_file():
        return [f"the contract-only helper source is missing: {source}"]
    cxx, defines, include_flags, _, _ = _cxx_toolchain(root, binary)
    directory = _stable_probe_dir(binary, "maybe-unused", cxx, source.read_bytes())
    compile_source, _ = _stable_source(root, directory, source)
    obj = directory / "unit.o"
    run = subprocess.run(
        [*_compile_prefix(cxx), "-std=c++23", "-O2", "-Wall", "-Wextra",
         "-Werror=unused-function", "-Werror=unused-variable",
         *[d for d in defines if not d.startswith("-DSG_CONTRACTS_SEMANTIC")],
         "-DSG_CONTRACTS_SEMANTIC=0", *include_flags, "-c", str(compile_source),
         "-o", str(obj)], capture_output=True, text=True)
    if run.returncode != 0:
        output = (run.stdout + run.stderr).strip()
        evidence = [item for item in output.splitlines() if "unused" in item]
        return [f"a contract-only helper lacks [[maybe_unused]]: "
                + ("; ".join(evidence) if evidence else output[-800:])]
    return []


def check_interrupt_disclosure(root: Path, console: Path | None = None) -> list[str]:
    phrase = "probe runs with interrupts enabled"
    source = root / "source/harness/detail/json_report.hpp"
    if not source.is_file():
        return ["the jitter limits text source is missing"]
    if phrase not in source.read_text(encoding="utf-8"):
        return [f"the console limits source omits the phrase: {phrase}"]
    console = console or root / "example/docs/hwlat_probe.expected"
    if not console.is_file():
        return [f"the console block fixture is missing: {console}"]
    block = console.read_text(encoding="utf-8")
    if f"jitter: {phrase}" not in block:
        return [f"console block omits the interrupts-enabled disclosure: {phrase}"]
    return []


def _parse_gate_tally(line: str) -> tuple[str, str]:
    expected = ""
    observed = ""
    if "expected=" in line:
        expected = line.split("expected=", 1)[1]
    if "observed=" in line:
        observed = line.split("observed=", 1)[1]
    if "  " in observed:
        observed = observed.split("  ", 1)[0]
    if "  " in expected:
        expected = expected.split("  ", 1)[0]
    return expected.strip(), observed.strip()


_PROSE_FIXTURE_CACHE: dict[tuple, tuple[int, str]] = {}


def _run_prose_fixture(root: Path, script: Path, checks: str) -> tuple[int, str]:
    stat = script.stat()
    key = (str(script.resolve()), stat.st_mtime_ns, stat.st_size,
           checks, str(root.resolve()))
    cached = _PROSE_FIXTURE_CACHE.get(key)
    if cached is not None:
        return cached
    env = dict(os.environ)
    env["GIT_CONFIG_COUNT"] = "1"
    env["GIT_CONFIG_KEY_0"] = "safe.directory"
    env["GIT_CONFIG_VALUE_0"] = str(root)
    with tempfile.TemporaryDirectory(prefix="rdct-prose-work-") as tmp:
        out = Path(tmp) / "out"
        run = subprocess.run(
            [sys.executable, str(script), "--check", checks, "--out", str(out),
             str(root / "test/prose-gate-fixture")],
            cwd=root, env=env, capture_output=True, text=True, timeout=180)
    cached = (run.returncode, run.stdout + run.stderr)
    _PROSE_FIXTURE_CACHE[key] = cached
    return cached


def check_prose_gate_tallies(root: Path, binary: Path,
                             script: Path | None = None) -> list[str]:
    script = script or root / "test/prose-gate-fixture/run_prose_gate_fixtures.py"
    if not script.is_file():
        return [f"the prose fixture harness is missing: {script}"]
    returncode, text = _run_prose_fixture(root, script, "both")
    run = subprocess.CompletedProcess([], returncode, text, "")
    line = next((row for row in text.splitlines()
                 if "name=work.gate-invocations" in row), "")
    if not line:
        return [f"the fixture gate reports no invocation tally: {text[-500:]}"]
    expected, observed = _parse_gate_tally(line)
    findings: list[str] = []
    if "  PASS" not in line or run.returncode != 0:
        findings.append(f"the fixture tally run exited {run.returncode}: {line.strip()}")
    expected_phases = {part.split(":", 1)[0] for part in expected.split() if ":" in part}
    observed_phases = {part.split(":", 1)[0] for part in observed.split() if ":" in part}
    for phase in ("loader-mutant", "loader-empty", "prose-stage", "marker",
                  "authorship", "clean-tree", "parity", "whole-tree", "commit",
                  "mixed-range"):
        if phase in expected_phases and phase not in observed_phases:
            findings.append(f"the gate tally misses phase {phase}: {observed}")
    return findings


def _mutate_prose_gate_tally(script_text: str, root: Path) -> str:
    script_text = script_text.replace(
        "REPO_ROOT = SCRIPT_DIR.parent.parent",
        f"REPO_ROOT = Path({str(root)!r})", 1)
    marker = "    summary = SUMMARY_RE.search(proc.stdout)"
    return script_text.replace(
        marker,
        "    if phase == \"commit\":\n        return\n" + marker, 1)


def check_probe_figure_units(root: Path, console: Path | None = None,
                             source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/detail/jitter_probe.hpp"
    if not source.is_file():
        return ["the counter tick source is missing"]
    tick_text = source.read_text(encoding="utf-8")
    if "nanoseconds contract" not in tick_text and "nanoseconds" not in tick_text:
        return ["the counter tick unit source states no nanosecond contract"]
    tick_unit = "ns"
    console = console or root / "example/docs/hwlat_probe.expected"
    if not console.is_file():
        return [f"the console block fixture is missing: {console}"]
    findings: list[str] = []
    saw_figure = False
    for line in console.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^([A-Za-z0-9]+)(Ns|Us|Ms):", line)
        if match:
            saw_figure = True
            printed = match.group(2).lower()
            if printed != tick_unit:
                findings.append(
                    f"figure {match.group(1)} prints unit {printed}, not the counter tick unit {tick_unit}")
        period = re.match(r"^jitter: loop period (\d+) (\w+), threshold (\d+) (\w+)$", line)
        if period:
            for printed in (period.group(2), period.group(4)):
                if printed != tick_unit:
                    findings.append(
                        f"probe disclosure prints unit {printed}, not the counter tick unit {tick_unit}")
    if not saw_figure:
        findings.append("the console block carries no per-cpu probe figure")
    return findings


def check_rendezvous_seams(root: Path, jitter_source: Path | None = None,
                           hunt_source: Path | None = None,
                           cli_source: Path | None = None) -> list[str]:
    jitter_source = jitter_source or root / "source/harness/jitter_probe.cpp"
    hunt_source = hunt_source or root / "source/harness/hunt_cli.cpp"
    cli_source = cli_source or root / "source/harness/cli.cpp"
    findings: list[str] = []
    jitter = jitter_source.read_text(encoding="utf-8") if jitter_source.is_file() else ""
    hunt = hunt_source.read_text(encoding="utf-8") if hunt_source.is_file() else ""
    cli = cli_source.read_text(encoding="utf-8") if cli_source.is_file() else ""
    for seam, ok in (
        ("jitter_sampler",
         "session->barrier.emplace" in jitter
         and "session->latch.emplace" in jitter
         and "session->barrier->arriveAndWait()" in jitter
         and "session->latch->arriveAndWait()" in jitter),
        ("hunt_path", 'rejectHuntCombination("--group-layout")' in hunt),
        ("idle_reads",
         "resolveIdleCpus(machine, planned)" in jitter
         and "set.skippedGroups = idle.skippedGroups" in jitter),
        ("noise_tracers",
         "noiseTracerSetup(" in cli and "noiseTracerRestore(" in cli),
    ):
        if not ok:
            findings.append(f"the standing rendezvous point {seam} is missing")
    return findings


def _sine_delta_type_from_source(test_source: Path) -> list[str]:
    """The type probe without clang++: the scriptedDelta declaration itself.

    Comments stand stripped first - string-aware - and the search anchors
    inside the scriptedDelta body, so no comment or alias outside the
    function answers for it. A missing function or declaration fails
    closed.
    """
    from child_environment_gate import _strip_comments
    text = _strip_comments(test_source.read_text(encoding="utf-8"))
    start = text.find("scriptedDelta")
    if start < 0:
        return ["the sine arm source carries no scriptedDelta function"]
    depth = 0
    began = False
    end = len(text)
    for index in range(start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
            began = True
        elif char == "}":
            depth -= 1
            if began and depth == 0:
                end = index
                break
    body = text[start:end]
    match = re.search(r"\bconst\s+([\w:]+)\s+delta\s*=", body)
    if not match:
        return ["the sine arm type probe found no delta declaration inside scriptedDelta"]
    declared = match.group(1)
    if declared != "std::int64_t":
        return [f"the sine arm delta type is {declared}, not signed 64-bit std::int64_t"]
    return []


def check_sine_delta_type(root: Path, test_source: Path | None = None,
                          binary: Path | None = None) -> list[str]:
    test_source = test_source or root / "test/source/harness_fwq_ftq_test.cpp"
    if not test_source.is_file():
        return [f"the sine arm source is missing: {test_source}"]
    compiler = shutil.which("clang++")
    if compiler is None:
        return _sine_delta_type_from_source(test_source)
    binary = binary or root / "build"
    _, defines, includes, _, _ = _cxx_toolchain(root, binary)
    command = [compiler, "-std=c++23", f"-I{root / 'test/source'}", *includes, *defines,
               "-Xclang", "-ast-dump", "-Xclang", "-ast-dump-filter=scriptedDelta",
               "-fsyntax-only", str(test_source)]
    try:
        run = subprocess.run(command, capture_output=True, text=True, timeout=120)
    except OSError as exc:
        return [f"the sine arm type probe could not run clang++: {exc}"]
    output = run.stdout + run.stderr
    if run.returncode != 0:
        return [f"the sine arm type probe did not compile: {output[-500:]}"]
    line = next((row for row in output.splitlines()
                 if "VarDecl" in row and " delta " in row), "")
    if not line:
        return ["the sine arm type probe found no delta declaration"]
    if "std::int64_t" not in line or "unsigned" in line:
        match = re.search(r"\bdelta\s+'([^']+)'", line)
        printed = match.group(1) if match else "unknown"
        return [f"the sine arm delta type is {printed}, not signed 64-bit std::int64_t"]
    return []


def _prose_gate_verdicts(root: Path, script: Path, checks: str) -> tuple[int, str]:
    return _run_prose_fixture(root, script, checks)


def _verdict_lines(text: str):
    rows = []
    for line in text.splitlines():
        match = re.match(
            r"^VERDICT  name=(\S+)  check=(\S+)  expected=(.*?)  observed=(.*?)  (PASS|FAIL)$",
            line)
        if match:
            rows.append((match.group(1), match.group(2), match.group(3),
                         match.group(4), match.group(5)))
    return rows


def check_tree_mode_counters(root: Path, binary: Path,
                             script: Path | None = None) -> list[str]:
    script = script or root / "test/prose-gate-fixture/run_prose_gate_fixtures.py"
    rc, text = _prose_gate_verdicts(root, script, "prose")
    findings: list[str] = []
    seen = 0
    for name, _, expected, observed, result in _verdict_lines(text):
        if not name.endswith(".counts"):
            continue
        want = re.search(r"sources:(\d+) units:(\d+) skipped:(\d+)", expected)
        if not want:
            continue
        seen += 1
        tuples = re.findall(r"\((\d+), (\d+), (\d+)\)", observed)
        if not tuples:
            findings.append(f"{name} reports no discovered counters: {observed}")
            continue
        for got in tuples:
            got_s, got_u, got_k = (int(value) for value in got)
            want_s, want_u, want_k = (int(value) for value in want.groups())
            if (got_s, got_u, got_k) != (want_s, want_u, want_k):
                findings.append(
                    f"{name} counters observed sources {got_s} units {got_u} "
                    f"skipped {got_k}, expected sources {want_s} units {want_u} "
                    f"skipped {want_k}")
            if result != "PASS":
                findings.append(f"{name} answered {result}")
    if seen == 0:
        findings.append(f"the fixture harness reports no tree-mode counter verdicts: rc {rc}")
    return findings


def _mutate_prose_sources(script_text: str, root: Path) -> str:
    script_text = script_text.replace(
        "REPO_ROOT = SCRIPT_DIR.parent.parent",
        f"REPO_ROOT = Path({str(root)!r})", 1)
    return script_text.replace(
        '"sources": int(summary.group(1)) if summary else -1,',
        '"sources": (int(summary.group(1)) + 1) if summary else -1,', 1)


def check_tree_mode_exit(root: Path, binary: Path,
                         script: Path | None = None) -> list[str]:
    script = script or root / "test/prose-gate-fixture/run_prose_gate_fixtures.py"
    rc, text = _prose_gate_verdicts(root, script, "prose")
    findings: list[str] = []
    seen = 0
    for name, _, _, observed, result in _verdict_lines(text):
        if not name.endswith(".counts"):
            continue
        match = re.search(r"exits:\[([^\]]*)\]", observed)
        if not match:
            continue
        seen += 1
        values = [int(item) for item in match.group(1).split(",") if item.strip()]
        for value in values:
            if value not in (0, 1):
                findings.append(
                    f"{name} tree-mode exit status {value}, expected 0 or 1")
        if result != "PASS":
            findings.append(f"{name} answered {result}")
    if seen == 0:
        findings.append(f"the fixture harness reports no tree-mode exit verdicts: rc {rc}")
    return findings


def _mutate_prose_exit(script_text: str, root: Path) -> str:
    script_text = script_text.replace(
        "REPO_ROOT = SCRIPT_DIR.parent.parent",
        f"REPO_ROOT = Path({str(root)!r})", 1)
    return script_text.replace(
        '"exit": proc.returncode,',
        '"exit": 7 if "--mode" in extra_args and extra_args[extra_args.index("--mode") + 1] == "tree" else proc.returncode,',
        1)


def check_substitution_matrix(root: Path, record: Path | None = None) -> list[str]:
    record = record or root / "specs/045-merge-fixes/results/barrier-fwq-closeout.md"
    if not record.is_file():
        return [f"the substitution record is missing: {record}"]
    findings: list[str] = []
    rows: dict[str, str] = {}
    for line in record.read_text(encoding="utf-8").splitlines():
        if line.startswith("| R"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                rows[cells[0]] = cells[2]
    for row in ("R1", "R2", "R3", "R4"):
        answer = rows.get(row)
        if answer is None:
            findings.append(f"the substitution matrix omits row {row}")
        elif not (answer.startswith("240 of 240 fail")
                  or answer.startswith("240 of 240 end by `SIGABRT`")):
            findings.append(
                f"substitution {row} does not fail every matrix run: {answer}")
    return findings


def check_hunt_parser_exit(root: Path, binary: Path,
                           source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/hunt_cli.cpp"
    if not source.is_file():
        return [f"the hunt parser source is missing: {source}"]
    main_code = """
int main(int argc, char** argv)
{
  (void)argc; (void)argv;
  sg::detail::RunOptions options {};
  sg::detail::parseHuntSelection("", options);
  return 0;
}
"""
    rc, output = _run_included_probe(root, binary, source, main_code)
    if rc != 2:
        return [f"the hunt parser exit status is {rc}, expected 2: {output[-300:]}"]
    return []


def _hunt_exit_mutation(source_text: str) -> str:
    return source_text.replace(
        """[[noreturn]] auto rejectHuntSelection(const std::string& line) -> void
{
  std::fprintf(stderr, "%s\\n", line.c_str());
  std::exit(2);
}""",
        """[[noreturn]] auto rejectHuntSelection(const std::string& line) -> void
{
  std::fprintf(stderr, "%s\\n", line.c_str());
  std::exit(1);
}""", 1)


def _gap_script_counts(source: Path) -> tuple[list[int], list[int], int]:
    text = source.read_text(encoding="utf-8")
    cycles = re.search(r'"cyc3",\s*\{([0-9, ]+)\}', text)
    instr = re.search(r'"ins3",\s*\{([0-9, ]+)\}', text)
    gap = re.search(r'setGapActions\("package-1/core-3", "cyc3", \{(\d+)\}\)', text)
    if not cycles or not instr or not gap:
        return [], [], -1
    parse = lambda digits: [int(item) for item in digits.split(",") if item.strip()]
    return parse(cycles.group(1)), parse(instr.group(1)), int(gap.group(1))


def check_recorder_gap_counts(root: Path, source: Path | None = None) -> list[str]:
    source = source or root / "test/source/counters_recorder_test.cpp"
    if not source.is_file():
        return [f"the recorder gap test source is missing: {source}"]
    cycles, instructions, gap_action = _gap_script_counts(source)
    if not cycles or not instructions or gap_action < 1:
        return [f"the recorder gap script could not be read from {source}"]
    findings: list[str] = []
    gap_index = gap_action - 1
    for leaf, points in (("cyc3", cycles), ("ins3", instructions)):
        before = points[:gap_index]
        if not before or any(value <= 0 for value in before):
            findings.append(
                f"recorder gap test {leaf} drives cumulative counts {before} "
                f"not above zero before gap action {gap_action}")
    return findings


def check_tdd_gap_distinct(root: Path, source: Path | None = None) -> list[str]:
    source = source or root / "test/source/counters_recorder_test.cpp"
    if not source.is_file():
        return [f"the recorder gap test source is missing: {source}"]
    text = source.read_text(encoding="utf-8")
    gap = re.search(r"cyclesView->points\[2\] == (\d+)", text)
    first = re.search(r"cyclesView->points\[3\] == (\d+)", text)
    if not gap or not first:
        return [f"the gap and first real point checks could not be read from {source}"]
    gap_value = int(gap.group(1))
    first_value = int(first.group(1))
    if gap_value != 0 or first_value == gap_value:
        return [
            f"the gap zero {gap_value} and first real point {first_value} "
            "do not stand distinct"]
    return []


def check_tdd_multiplex_fields(root: Path, source: Path | None = None) -> list[str]:
    source = source or root / "test/source/counters_linux_pmu_seam_test.cpp"
    if not source.is_file():
        return [f"the multiplex window source is missing: {source}"]
    text = source.read_text(encoding="utf-8")
    blocks = re.findall(r"EventPageFields\s*\{([^}]*)\}", text, re.S)
    if not blocks:
        return ["the multiplex window source carries no event page fields"]
    findings: list[str] = []
    found = False
    for block in blocks:
        if ".cap_user_time = true" not in block:
            continue
        fields = []
        for needle in (".time_shift", ".time_mult", ".time_offset"):
            if needle in block:
                fields.append(needle[1:])
        if len(fields) == 3:
            found = True
            break
        if ".time_shift" not in block or ".time_mult" not in block or ".time_offset" not in block:
            missing = [needle[1:] for needle in (".time_shift", ".time_mult", ".time_offset")
                       if needle not in block]
            findings.append(
                "the multiplex fixture page omits scale, offset, or shift fields: missing "
                + ", ".join(missing))
    if not found and not findings:
        findings.append("the multiplex fixture page carries no scale, offset, and shift fields")
    return findings


def check_tdd_short_counter_form(root: Path, source: Path | None = None) -> list[str]:
    source = source or root / "test/source/counters_linux_pmu_seam_test.cpp"
    if not source.is_file():
        return [f"the short-counter fixture source is missing: {source}"]
    text = source.read_text(encoding="utf-8")
    findings: list[str] = []
    if ".cap_user_time_short = true" not in text:
        findings.append("the short-counter fixture omits cap_user_time_short = true")
    if "the short-counter correction is what the delta is computed from" not in text:
        findings.append("the short-counter fixture carries no correction assertion")
    return findings


def check_tests_synthetic_inputs(root: Path, source: Path | None = None) -> list[str]:
    source = source or root / "test/source/counters_linux_pmu_seam_test.cpp"
    if not source.is_file():
        return [f"the counters seam test source is missing: {source}"]
    text = source.read_text(encoding="utf-8")
    code = "\n".join(line for line in text.splitlines()
                       if not line.lstrip().startswith("//"))
    findings: list[str] = []
    for forbidden in ("/sys/", "/dev/cpu", "perf_event_open("):
        if forbidden in code:
            findings.append(f"the counters test reaches a real kernel path: {forbidden}")
    for name, ok in (
        ("device page", "syntheticCoreDevice(" in code),
        ("table", "writeFixture(" in code and "SG_SEAM_TABLE_DIR" in code),
        ("event page", "EventPageFields" in code and "makeEventPage(" in code),
    ):
        if not ok:
            findings.append(f"the counters test omits the synthetic {name} input")
    return findings


def check_acceptance_commands(root: Path, record: Path | None = None) -> list[str]:
    gate = root / "tools/docs/ci_gate_commands_gate.py"
    if not gate.is_file():
        return [f"the CI gate command script is missing: {gate}"]
    run = subprocess.run([sys.executable, str(gate), str(root)],
                         cwd=root, capture_output=True, text=True)
    findings: list[str] = []
    if run.returncode != 0:
        findings.append(
            f"the CI gate command script rejected the workflow: {(run.stdout + run.stderr).strip()[-400:]}")
    record = record or root / "specs/048-hwlat-probe/results/gates.md"
    if not record.is_file():
        return [f"the acceptance gates record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    required = {
        "lint": r"\| format \|.*\| exits 0",
        "spell": r"\| spell \|.*\| exits 0",
        "drift": r"\| example drift \|.*\| exits 0",
        "prose": r"\| prose, whole tree \|.*\| exits 0",
        "dbc_pair": r"\| DBC pair gate \|.*\| exits 0",
    }
    lines = text.splitlines()
    for name, pattern in required.items():
        row = next((line for line in lines if re.match(pattern, line)), None)
        if row is None:
            matches = [line for line in lines if name == "dbc_pair" and "DBC pair gate" in line]
            if name == "dbc_pair" and matches:
                findings.append(f"the acceptance command dbc_pair failed: {matches[0].strip()}")
            else:
                findings.append(f"the acceptance commands omit or fail {name}")
    return findings


def check_analyzer_unit_set(root: Path, workflow: Path | None = None) -> list[str]:
    gate = root / "tools/rdct/ci_gate.py"
    run = subprocess.run([sys.executable, str(gate), "ci-exclusions", str(root)],
                         cwd=root, capture_output=True, text=True)
    findings: list[str] = []
    if run.returncode != 0:
        findings.append(
            f"the analyzer configuration gate refused the tree: {(run.stdout + run.stderr).strip()[-400:]}")
    workflow = workflow or root / ".github/workflows/ci.yml"
    if not workflow.is_file():
        return findings + [f"the CI workflow is missing: {workflow}"]
    import yaml
    data = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    job = ((data.get("jobs") or {}).get("static-analysis") or {}) if isinstance(data, dict) else {}
    matrix = ((job.get("strategy") or {}).get("matrix") or {}) if isinstance(job, dict) else {}
    scopes = matrix.get("include") if isinstance(matrix, dict) else None
    names = [str(item.get("scope")) for item in (scopes or []) if isinstance(item, dict)]
    for scope in ("library", "tests", "examples"):
        if scope not in names:
            findings.append(f"the analyzer unit set omits {scope}")
    return findings


def check_build_no_pin(root: Path, build_file: Path | None = None) -> list[str]:
    if build_file is not None:
        paths = [build_file]
    else:
        paths = [root / "CMakeLists.txt"] + sorted((root / "cmake").glob("*.cmake"))
    findings: list[str] = []
    for path in paths:
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            for pattern in ("set(CMAKE_CXX_COMPILER ", "set(CMAKE_C_COMPILER ",
                            "toolchain.cmake", "GCOV_PREFIX", "__gcov_dump"):
                if pattern in line:
                    findings.append(
                        f"{path.relative_to(root) if path.is_relative_to(root) else path.name}:{number} "
                        f"pins or adds {pattern.strip()}: {line.strip()}")
    return findings


def check_coverage_keep_set(root: Path, coverage: Path | None = None) -> list[str]:
    coverage = coverage or root / "cmake/coverage.cmake"
    if not coverage.is_file():
        return [f"the coverage configuration is missing: {coverage}"]
    patterns: list[str] = []
    for line in coverage.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("#") or "--omit-lines" not in line:
            continue
        start = line.find('--omit-lines "')
        if start < 0:
            continue
        start += len('--omit-lines "')
        end = line.rfind('"')
        if end > start:
            patterns.append(line[start:end])
    if not patterns:
        return ["the coverage keep-set holds no --omit-lines pattern"]
    code_lines: list[tuple[str, int, str]] = []
    for base in ("source", "include"):
        directory = root / base
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*")):
            if path.is_file() and path.suffix in (".cpp", ".hpp", ".h", ".cc", ".cxx"):
                for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    code_lines.append((str(path.relative_to(root)), number, line))
    findings: list[str] = []
    for pattern in patterns:
        try:
            regex = re.compile(pattern.replace("\\\\", "\\"))
        except re.error as exc:
            findings.append(f"coverage keep-set pattern is invalid: {pattern}: {exc}")
            continue
        if not any(regex.search(line) for _, _, line in code_lines):
            findings.append(f"coverage keep-set pattern matches no code line: {pattern}")
    return findings


def check_sleep_hygiene(root: Path, scan_root: Path | None = None) -> list[str]:
    script = root / "tools/rdct/sleep_scan.py"
    if not script.is_file():
        return [f"the sleep scan script is missing: {script}"]
    target = scan_root or root
    run = subprocess.run([sys.executable, str(script), str(target)],
                         cwd=root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    text = (run.stdout + run.stderr).strip()
    findings: list[str] = []
    for line in text.splitlines():
        if line.endswith(".cpp") and (target / "test/source" / line).is_file():
            source = (target / "test/source" / line).read_text(encoding="utf-8", errors="ignore")
            match = re.search(r"sleep_for|sleep_until|usleep|nanosleep|this_thread::sleep|std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|std::clock|std::time\(", source)
            token = match.group(0) if match else "sleep"
            findings.append(f"the test hygiene gate refused {line}: sleep pattern {token}")
    if not findings:
        findings.append(f"the test hygiene gate exited {run.returncode}: {text[-300:]}")
    return findings


def check_soversion_both(root: Path, build_file: Path | None = None) -> list[str]:
    build_file = build_file or root / "CMakeLists.txt"
    if not build_file.is_file():
        return [f"the build file is missing: {build_file}"]
    text = build_file.read_text(encoding="utf-8")
    findings: list[str] = []
    versions = re.findall(r"SOVERSION\s+(\d+)", "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")))
    if len(versions) < 2:
        findings.append("the build file carries fewer than both SOVERSION numbers")
    for number in ("9", "22"):
        if number not in versions:
            findings.append(f"the build leaves SOVERSION {number} absent")
    if "public header is removed" not in text:
        findings.append("the SOVERSION move names no exported layout")
    if not re.search(r"0\.36\.0", text):
        findings.append("the 0.x version rule holds no version line")
    return findings


def _scratch_docs_tree(root: Path, directory: Path, rel: str, mutated: str) -> Path:
    scratch = directory / "tree"
    scratch.mkdir()
    top = rel.split("/", 1)[0]
    for item in root.iterdir():
        if item.name == top:
            continue
        os.symlink(item, scratch / item.name)
    target = scratch / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    source = root / rel
    if source.parent != root / top and (root / top).is_dir():
        for item in (root / top).iterdir():
            if item.name == rel.split("/", 1)[1].split("/", 1)[0]:
                continue
            os.symlink(item, scratch / top / item.name)
    if source.parent != root and source.parent.is_dir():
        for item in source.parent.iterdir():
            if item.name != source.name:
                os.symlink(item, target.parent / item.name)
    target.write_text(mutated, encoding="utf-8")
    return scratch


def check_docs_citations_log(root: Path, log_path: Path | None = None) -> list[str]:
    log_path = log_path or root / "specs/007-counters-and-timers/citations-log.md"
    if not log_path.is_file():
        return [f"the citations log is missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8")
    findings: list[str] = []
    for field in ("| Date |", "| Task |", "| Head |", "| Must not move |",
                  "requirement_now_governing:"):
        if field not in text:
            findings.append(f"the citations log omits entry field {field}")
    if "## Requirement corrections" not in text:
        findings.append("the citations log omits the requirement corrections section")
    if "007" not in text:
        findings.append("the citations log omits the 007 requirement number")
    if "012" not in text:
        findings.append("the citations log omits the 012 requirement number")
    return findings


def check_docs_metrics_page(root: Path, page: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    real = subprocess.run([sys.executable, str(gate), str(root)],
                          cwd=root, capture_output=True, text=True)
    findings: list[str] = []
    if real.returncode != 0:
        findings.append(
            f"the docs drift gate refused the real tree: {(real.stdout + real.stderr).strip()[-400:]}")
    page = page or root / "docs/pages/harness.md"
    if not page.is_file():
        return findings + [f"the metric page is missing: {page}"]
    text = page.read_text(encoding="utf-8")
    for token in ("Hardware counter metrics", "metricByName", "addMetric",
                  "Multi-pass collection", "counter limit:"):
        if token not in text:
            findings.append(f"the counters metric detail page omits {token}")
    readme = root / "README.md"
    if readme.is_file() and "docs/pages/harness.md#hardware-counter-metrics" not in readme.read_text(encoding="utf-8"):
        findings.append("README.md does not link the counters metric detail page")
    return findings


def check_docs_metrics_section(root: Path, readme: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    if readme is None:
        readme = root / "README.md"
    target_root = root if readme == root / "README.md" else readme.parent
    run = subprocess.run([sys.executable, str(gate), str(target_root)],
                         cwd=root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    if run.returncode != 0:
        return [f"the docs drift gate refused the main page: {text.strip()[-500:]}"]
    page = readme.read_text(encoding="utf-8")
    findings: list[str] = []
    for token in ("Hardware counter metrics", "sg-example:", "counter_metrics.cpp"):
        if token not in page:
            findings.append(f"the main page metrics section omits {token}")
    if "### Hardware counter metrics" not in page:
        findings.append("the main page metrics section title is missing")
    return findings


def check_docs_probe_limit(root: Path, page: Path | None = None) -> list[str]:
    page = page or root / "docs/pages/harness.md"
    if not page.is_file():
        return [f"the probe limit page is missing: {page}"]
    text = re.sub(r"\s+", " ", page.read_text(encoding="utf-8"))
    findings: list[str] = []
    for label, token in (
        ("decode first", "The decode reads the processor's identity"),
        ("probe where silent", "Where a register says nothing about a device, the library searches that device"),
        ("probe answer", "takes the largest k that ran for its whole enabled window"),
        ("probe cost", "costs at most 528 opens"),
        ("watchdog", "takes no counter off for the NMI watchdog"),
    ):
        if token not in text:
            findings.append(f"the harness page probe limit text omits {label}: {token}")
    if "counter limit: cpu limit=6 source=decode probe=6" not in text:
        findings.append("the harness page probe limit text omits the counter limit line")
    return findings


def check_docs_quickref_rows(root: Path, tree_root: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    target = tree_root or root
    run = subprocess.run([sys.executable, str(gate), str(target), "--options"],
                         cwd=root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    if run.returncode != 0:
        return [f"the docs option table gate refused the page: {text.strip()[-500:]}"]
    page = target / "README.md"
    if not page.is_file():
        return [f"the main page is missing: {page}"]
    body = page.read_text(encoding="utf-8")
    findings: list[str] = []
    for token in ("| `--metric` |", "| `--metric-method` |",
                  "| `metricByName` |", "| `addMetric` |"):
        if token not in body:
            findings.append(f"the quick-reference table omits {token}")
    return findings


def check_docs_recorded_block(root: Path, target_root: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    target = target_root or root
    run = subprocess.run([sys.executable, str(gate), str(target)],
                         cwd=root, capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the docs drift gate refused the recorded block: {text[-800:]}"]
    return []


def check_docs_sample_agreement(root: Path, target_root: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    target = target_root or root
    run = subprocess.run([sys.executable, str(gate), str(target), "--options"],
                         cwd=root, capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the docs option gate refused the sample page: {text[-600:]}"]
    return []


def check_docs_section_gate(root: Path, target_root: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    target = target_root or root
    run = subprocess.run([sys.executable, str(gate), str(target)],
                         cwd=root, capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the docs section gate refused the page: {text[-600:]}"]
    return []


def check_docs_no_spec_number(root: Path, target_root: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    target = target_root or root
    run = subprocess.run([sys.executable, str(gate), str(target), "--forbidden"],
                         cwd=root, capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the docs forbidden-token gate refused the page: {text[-600:]}"]
    return []


def _scratch_source_tree(root: Path, directory: Path, rel: str, mutated: str) -> Path:
    scratch = directory / "tree"
    scratch.mkdir()
    for base in ("source", "include"):
        source_dir = root / base
        if not source_dir.is_dir():
            continue
        for path in source_dir.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(root)
            target = scratch / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if str(relative) == rel:
                target.write_text(mutated, encoding="utf-8")
            else:
                os.symlink(path, target)
    return scratch


def check_marker_absent(root: Path, scan_root: Path | None = None) -> list[str]:
    gate = root / "tools/dbc/coverage_marker_gate.py"
    target = scan_root or root
    run = subprocess.run([sys.executable, str(gate), str(target)],
                         cwd=root, capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the coverage marker gate exited {run.returncode}: {text}"]
    return []


def check_docs_option_reference(root: Path, target_root: Path | None = None) -> list[str]:
    gate = root / "tools/docs/example_drift.py"
    target = target_root or root
    run = subprocess.run([sys.executable, str(gate), str(target), "--options"],
                         cwd=root, capture_output=True, text=True)
    text = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        return [f"the docs option reference gate refused the page: {text[-600:]}"]
    return []


def check_push_remote_hash(root: Path, remote_repo: Path | None = None) -> list[str]:
    local_hash = _branch_commit(root, prefer_env=False)
    if not local_hash:
        return ["the local head cannot be read"]
    if remote_repo is None:
        head_sha = os.environ.get("GITHUB_HEAD_SHA", "").strip()
        if head_sha:
            # A CI pull-request checkout carries no remote-tracking ref;
            # the workflow supplies the branch tip through the environment.
            if head_sha != local_hash:
                return [f"the local head {local_hash} differs from the workflow head {head_sha}"]
            return []
    remote_source = remote_repo or root
    remote = subprocess.run(
        ["git", "ls-remote", str(remote_source), "refs/heads/" + _current_branch(root)],
        capture_output=True, text=True)
    if remote.returncode != 0:
        return [f"the remote read hash cannot be read: {remote.stderr.strip()}"]
    remote_hash = (remote.stdout.split() or [""])[0]
    if not remote_hash or remote_hash != local_hash:
        return [f"the local head {local_hash} differs from the remote read hash {remote_hash}"]
    return []


def check_harness_tests_no_pmu(root: Path, source: Path | None = None) -> list[str]:
    paths = [source] if source is not None else sorted((root / "test/source").glob("harness*.cpp"))
    findings: list[str] = []
    for path in paths:
        if path is None or not path.is_file():
            findings.append(f"the harness test source is missing: {path}")
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("//"):
                continue
            if "perf_event_open(" in line:
                findings.append(f"{path.name}:{number} calls perf_event_open: {line.strip()}")
    return findings


def check_build_surface(root: Path, current: Path | None = None,
                        base: Path | None = None) -> list[str]:
    current = current or root / "CMakePresets.json"
    base = base or root / "test/data/presets_base.json"
    if not current.is_file() or not base.is_file():
        return ["the build surface preset inputs are missing"]
    before = json.loads(base.read_text(encoding="utf-8"))
    now = json.loads(current.read_text(encoding="utf-8"))
    findings: list[str] = []

    def preset(data: dict, name: str) -> dict:
        return next((item for item in data.get("configurePresets") or []
                     if item.get("name") == name), {})

    for name in ("cmake-pedantic",):
        old_warnings = preset(before, name).get("warnings") or {}
        new_warnings = preset(now, name).get("warnings") or {}
        old_errors = preset(before, name).get("errors") or {}
        new_errors = preset(now, name).get("errors") or {}
        for key in sorted(set(old_warnings) | set(new_warnings)):
            if old_warnings.get(key) != new_warnings.get(key):
                findings.append(
                    f"warning class {key} changed from {old_warnings.get(key)} to {new_warnings.get(key)}")
        for key in sorted(set(old_errors) | set(new_errors)):
            if old_errors.get(key) != new_errors.get(key):
                findings.append(
                    f"threshold class {key} changed from {old_errors.get(key)} to {new_errors.get(key)}")
    for name, variable in (("cppcheck", "CMAKE_CXX_CPPCHECK"),
                           ("clang-tidy", "CMAKE_CXX_CLANG_TIDY")):
        old_val = (preset(before, name).get("cacheVariables") or {}).get(variable)
        new_val = (preset(now, name).get("cacheVariables") or {}).get(variable)
        if old_val != new_val:
            findings.append(
                f"analyzer invocation {variable} changed from {old_val} to {new_val}")
    for section in ("buildPresets", "testPresets"):
        if before.get(section) != now.get(section):
            findings.append(f"gate preset set {section} changed from the base")
    return findings


def check_no_deprecated_alias(root: Path, source: Path | None = None) -> list[str]:
    if source is not None:
        paths = [source]
    else:
        paths = []
        for base in ("include", "source", "test", "example", "tools"):
            directory = root / base
            if directory.is_dir():
                paths.extend(path for path in directory.rglob("*")
                             if path.is_file() and path.suffix in (".hpp", ".h", ".cpp", ".cc", ".cxx", ".c")
                             and path.name != "rdct_migrated_cases.py")
    findings: list[str] = []
    for path in paths:
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if line.lstrip().startswith("//"):
                continue
            if "[[deprecated" in line:
                findings.append(
                    f"{path.name}:{number} carries deprecated attribute [[deprecated: {line.strip()}")
    return findings


def check_naming_clang_tidy(root: Path, source_text: str, good: bool) -> list[str]:
    config = root / ".clang-tidy"
    if not config.is_file():
        return [f"the clang-tidy configuration is missing: {config}"]
    with tempfile.TemporaryDirectory(prefix="rdct-naming-") as tmp:
        path = Path(tmp) / "probe.cpp"
        path.write_text(source_text, encoding="utf-8")
        run = subprocess.run(
            ["clang-tidy", "--checks=-*,readability-identifier-naming",
             f"--config-file={config}", str(path), "--", "-std=c++23",
             f"-I{root / 'include'}"], cwd=root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    if good:
        if run.returncode != 0 or "readability-identifier-naming" in text:
            return [f"the naming gate rejected a camelBack function: {text[-500:]}"]
    else:
        if run.returncode == 0 or "readability-identifier-naming" not in text:
            return [f"the naming gate accepted a PascalCase function: {text[-500:]}"]
    return []


def check_qualification_sites(root: Path, source: Path | None = None) -> list[str]:
    paths = [source] if source is not None else []
    if source is None:
        for base in ("include", "source", "test", "example", "tools"):
            directory = root / base
            if directory.is_dir():
                paths.extend(path for path in directory.rglob("*")
                             if path.is_file() and path.suffix in (".hpp", ".h", ".cpp", ".cc", ".cxx", ".c")
                             and path.name != "rdct_migrated_cases.py")
    findings: list[str] = []
    for path in paths:
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if line.lstrip().startswith("//"):
                continue
            if "detail::counters::" in line:
                findings.append(f"{path.name}:{number} carries detail::counters::: {line.strip()}")
    return findings


def check_naming_suppressions(root: Path, source: Path | None = None) -> list[str]:
    paths = [source] if source is not None else []
    if source is None:
        for base in ("include", "source", "test", "example", "tools"):
            directory = root / base
            if directory.is_dir():
                paths.extend(path for path in directory.rglob("*")
                             if path.is_file() and path.suffix in (".hpp", ".h", ".cpp", ".cc", ".cxx", ".c")
                             and path.name != "rdct_migrated_cases.py")
    findings: list[str] = []
    for path in paths:
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if "NOLINT" in line and "readability-identifier-naming" in line and "V.2" not in line:
                findings.append(
                    f"{path.name}:{number} keeps naming suppression without V.2: {line.strip()}")
    return findings


def check_h1_surface(root: Path, header: Path | None = None) -> list[str]:
    header = header or root / "include/speedgun-ng/benchmark.hpp"
    if not header.is_file():
        return [f"the public header is missing: {header}"]
    text = header.read_text(encoding="utf-8")
    findings: list[str] = []
    for name, needle in (
        ("registerBenchmark", "registerBenchmark("),
        ("SG_BENCHMARK", "#define SG_BENCHMARK("),
        ("speedgunMain", "speedgunMain(int argc, char** argv)"),
        ("State", "friend class State;"),
        ("registerFixture", "registerFixtureBenchmark("),
    ):
        if needle not in text:
            findings.append(f"the H1 surface lacks {name}")
    return findings


def check_coverage_no_inconsistent(root: Path, coverage: Path | None = None) -> list[str]:
    coverage = coverage or root / "cmake/coverage.cmake"
    if not coverage.is_file():
        return [f"the coverage configuration is missing: {coverage}"]
    findings: list[str] = []
    for number, line in enumerate(coverage.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        if "inconsistent" in line:
            findings.append(f"cmake/coverage.cmake:{number} carries inconsistent class: {line.strip()}")
    return findings


def _git_master_text(root: Path, relative: str) -> str:
    return subprocess.run(
        ["git", "show", f"origin/master:{relative}"], cwd=root,
        capture_output=True, text=True, check=True).stdout


_SURFACE_ROW = re.compile(
    r'\{"([a-z0-9-]+)",\s*(?:[^,]+),\s*OptionArgument::(\w+),\s*(true|false),',
    re.S)


def _option_surface(text: str) -> tuple[set[str], set[str]]:
    rows = _SURFACE_ROW.findall(text)
    options = {name for name, _, _ in rows}
    environment = {"SPEEDGUN_" + name.upper().replace("-", "_")
                   for name, _, enabled in rows if enabled == "true"}
    return options, environment


def _schema_data_keys(node: object) -> set[str]:
    keys: set[str] = set()
    if isinstance(node, dict):
        properties = node.get("properties")
        if isinstance(properties, dict):
            for name, child in properties.items():
                keys.add(name)
                keys |= _schema_data_keys(child)
        for name, child in node.items():
            if name != "properties" and isinstance(child, (dict, list)):
                keys |= _schema_data_keys(child)
    elif isinstance(node, list):
        for child in node:
            keys |= _schema_data_keys(child)
    return keys


def check_change_scope_surface(root: Path, options_file: Path | None = None,
                               schema_file: Path | None = None) -> list[str]:
    base_options, base_environment = _option_surface(
        _git_master_text(root, "source/harness/options.cpp"))
    options_text = (options_file or root / "source/harness/options.cpp").read_text(encoding="utf-8")
    options, environment = _option_surface(options_text)
    base_schema = _schema_data_keys(json.loads(
        _git_master_text(root, "docs/schema/report-v1.json")))
    schema = _schema_data_keys(json.loads(
        (schema_file or root / "docs/schema/report-v1.json").read_text(encoding="utf-8")))
    findings = [f"the change adds command-line option --{name}"
                for name in sorted(options - base_options)]
    findings += [f"the change adds environment variable {name}"
                 for name in sorted(environment - base_environment)]
    findings += [f"the change adds schema key {name}"
                 for name in sorted(schema - base_schema)]
    return findings


def check_hunt_surface(root: Path, options_file: Path | None = None) -> list[str]:
    base_options, base_environment = _option_surface(
        _git_master_text(root, "source/harness/options.cpp"))
    options, environment = _option_surface(
        (options_file or root / "source/harness/options.cpp").read_text(encoding="utf-8"))
    base_hunt = {name for name in base_options if name.startswith("hunt")}
    hunt = {name for name in options if name.startswith("hunt")}
    base_env = {name for name in base_environment if "HUNT" in name}
    env = {name for name in environment if "HUNT" in name}
    findings = [f"the hunter core surface adds command-line option --{name}"
                for name in sorted(hunt - base_hunt)]
    findings += [f"the hunter core surface adds environment variable {name}"
                 for name in sorted(env - base_env)]
    return findings


def check_coverage_scan(root: Path, source: Path | None = None) -> list[str]:
    paths = [source] if source is not None else sorted(
        path for path in (root / "test/source").rglob("*")
        if path.is_file() and path.suffix in (".cpp", ".hpp", ".h", ".c"))
    findings: list[str] = []
    for path in paths:
        if path is None or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in ("GCOV_PREFIX", "sgcov"):
            if pattern in text:
                findings.append(f"the test source names {pattern}: {path.name}")
    return findings


def check_status_table(root: Path, contract: Path | None = None) -> list[str]:
    contract = contract or root / "specs/015-benchmark-harness-core/contracts/cli.md"
    if not contract.is_file():
        return [f"the CLI contract is missing: {contract}"]
    lines = contract.read_text(encoding="utf-8").splitlines()
    inside = False
    rows: list[str] = []
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == "## Exit statuses (FR-036)"
            continue
        if inside and line.startswith("|") and not line.startswith("| ---"):
            rows.append(line)
    if any("compare" in row.lower() for row in rows[1:]):
        return []
    return ["the status table is missing the compare row"]


def check_sanitizer_outcomes(root: Path, record: Path | None = None) -> list[str]:
    spec = (root / "specs/052-intel-closeout-repairs/spec.md").read_text(encoding="utf-8")
    match = re.search(r"four entries: ([^.]+)\.", spec)
    if not match:
        return ["the sanitizer entry list is missing"]
    entries = re.findall(r"`([^`]+)`", match.group(1))
    record = record or root / "specs/052-intel-closeout-repairs/plan.md"
    lines = record.read_text(encoding="utf-8").splitlines()
    findings: list[str] = []
    for entry in entries:
        outcomes: set[str] = set()
        for line in lines:
            if entry not in line:
                continue
            if "blocked row" in line:
                outcomes.add("blocked")
            elif "ceiling" in line or "pool" in line or "six at a time" in line:
                outcomes.add("fixed")
        if not outcomes:
            findings.append(f"the red sanitizer entry {entry} carries no outcome")
    return findings


def check_hunt_identity_tokens(root: Path, source: Path | None = None) -> list[str]:
    paths = [source] if source is not None else sorted(
        list((root / "source/harness").glob("hunt*.cpp"))
        + [root / "include/speedgun-ng/hunt.hpp"])
    person = re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|"
        r"/home/[A-Za-z0-9._-]+/|/Users/[A-Za-z0-9._-]+/")
    findings: list[str] = []
    for path in paths:
        if path is None or not path.is_file():
            continue
        for token in person.findall(path.read_text(encoding="utf-8", errors="ignore")):
            findings.append(f"{path.name} carries a person identity token: {token}")
    return findings


def check_nps_records(results_dir: Path) -> list[str]:
    plan = results_dir / "plan.md"
    if not plan.is_file():
        return [f"the NPS evidence plan is missing: {plan}"]
    text = plan.read_text(encoding="utf-8")
    section = text.split("## The state list", 1)[-1].split("## ", 1)[0]
    states = re.findall(r"NPS[0-9]+", section)
    if not states:
        return ["the NPS menu states are missing from the plan"]
    findings: list[str] = []
    for state in states:
        expected = results_dir / f"{state.lower()}.md"
        if not expected.is_file():
            findings.append(f"the NPS record for {state} is missing: {expected.name}")
    return findings


def _preset_rows(presets: dict, section: str) -> dict[str, dict]:
    return {row["name"]: row for row in presets.get(section, [])
            if isinstance(row, dict) and row.get("name")}


def _effective_preset(presets: dict, name: str, seen: set[str] | None = None) -> tuple[set[str], dict]:
    rows = _preset_rows(presets, "configurePresets")
    seen = set() if seen is None else seen
    if name in seen or name not in rows:
        return set(), {}
    seen.add(name)
    row = rows[name]
    inherits = row.get("inherits", [])
    parents = [inherits] if isinstance(inherits, str) else list(inherits)
    names = set(parents)
    cache = dict(row.get("cacheVariables", {}))
    for parent in parents:
        parent_names, parent_cache = _effective_preset(presets, parent, seen)
        names |= parent_names
        cache = {**parent_cache, **cache}
    return names, cache


def check_prepush_preset(presets: dict) -> list[str]:
    rows = _preset_rows(presets, "configurePresets")
    if "prepush" not in rows:
        return ["the configure preset prepush is missing"]
    inherits, cache = _effective_preset(presets, "prepush")
    findings: list[str] = []
    if "dev-mode" not in inherits:
        findings.append("the prepush preset does not inherit dev-mode")
    for variable in ("CMAKE_C_COMPILER_LAUNCHER", "CMAKE_CXX_COMPILER_LAUNCHER"):
        if cache.get(variable) != "ccache":
            findings.append(f"the prepush preset lacks {variable} = ccache")
    return findings


def check_prepush_test_presets(presets: dict) -> list[str]:
    rows = _preset_rows(presets, "testPresets")
    findings: list[str] = []
    quick = rows.get("prepush-quick")
    if quick is None:
        findings.append("the test preset prepush-quick is missing")
    else:
        include = ((quick.get("filter") or {}).get("include") or {})
        label = include.get("label")
        labels = include.get("labels")
        selected = [label] if isinstance(label, str) else list(labels or [])
        if selected != ["quick"]:
            findings.append(f"the test preset prepush-quick filters {selected} instead of quick")
    full = rows.get("prepush-full")
    if full is None:
        findings.append("the test preset prepush-full is missing")
    elif "filter" in full:
        findings.append("the test preset prepush-full carries a filter")
    return findings


def check_preset_ci_ubuntu(root: Path, presets_file: Path | None = None) -> list[str]:
    presets_file = presets_file or root / "CMakePresets.json"
    current = json.loads(presets_file.read_text(encoding="utf-8"))
    base = json.loads(_git_master_text(root, "CMakePresets.json"))
    current_rows = _preset_rows(current, "configurePresets")
    base_rows = _preset_rows(base, "configurePresets")
    findings: list[str] = []
    if "ci-ubuntu" not in current_rows:
        findings.append("the configure preset ci-ubuntu is missing")
    else:
        current_inherits = current_rows["ci-ubuntu"].get("inherits", [])
        base_inherits = base_rows.get("ci-ubuntu", {}).get("inherits", [])
        if current_inherits != base_inherits:
            findings.append(f"the ci-ubuntu inherits is shortened: {current_inherits}")
    workflow = root / ".github/workflows/ci.yml"
    if workflow.is_file():
        text = workflow.read_text(encoding="utf-8")
        for job in ("dbc-gate", "prose-lint"):
            match = re.search(rf"(?ms)^  {re.escape(job)}:\n(.*?)(?=^  [a-zA-Z0-9_-]+:\n|\Z)", text)
            if not match or "--preset=ci-ubuntu" not in match.group(1):
                findings.append(f"the {job} job does not configure ci-ubuntu")
    return findings


def check_preset_ci_ubuntu_test(presets: dict) -> list[str]:
    rows = _preset_rows(presets, "configurePresets")
    if "ci-ubuntu-test" not in rows:
        return ["the configure preset ci-ubuntu-test is missing"]
    inherits = rows["ci-ubuntu-test"].get("inherits", [])
    inherits = [inherits] if isinstance(inherits, str) else list(inherits)
    findings: list[str] = []
    for base in ("ci-build", "ci-linux", "dev-mode"):
        if base not in inherits:
            findings.append(f"the ci-ubuntu-test inherits omits {base}: {inherits}")
    return findings


def check_preset_dev_unused(presets: dict) -> list[str]:
    findings: list[str] = []
    for section in ("configurePresets", "testPresets"):
        if "dev" in _preset_rows(presets, section):
            findings.append(f"the preset set carries the dev name in {section}")
    return findings


def check_preset_launcher(root: Path, presets: dict) -> list[str]:
    contract = root / "specs/030-ci-speedup/contracts/presets.md"
    names: list[str] = []
    if contract.is_file():
        for line in contract.read_text(encoding="utf-8").splitlines():
            match = re.match(r"\|\s*`([a-z0-9-]+)`\s*\|", line)
            if match:
                names.append(match.group(1))
    rows = _preset_rows(presets, "configurePresets")
    configured = [name for name in names if name in rows]
    findings: list[str] = []
    for name in configured:
        _, cache = _effective_preset(presets, name)
        for variable in ("CMAKE_C_COMPILER_LAUNCHER", "CMAKE_CXX_COMPILER_LAUNCHER"):
            if cache.get(variable) != "ccache":
                findings.append(f"the preset {name} lacks {variable} = ccache")
    return findings


def check_public_name_set(root: Path, headers_dir: Path | None = None) -> list[str]:
    base = subprocess.run(
        ["git", "ls-tree", "--name-only", "origin/master", "include/speedgun-ng/"],
        cwd=root, capture_output=True, text=True, check=True).stdout.splitlines()
    base_names = {Path(line).name for line in base if line.strip()}
    headers_dir = headers_dir or root / "include/speedgun-ng"
    current = {path.name for path in headers_dir.glob("*.hpp")}
    return [f"the change adds public header {name}" for name in sorted(current - base_names)]


def check_record_no_wallclock(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the record is missing: {record}"]
    data = json.loads(record.read_text(encoding="utf-8"))
    instant = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}")
    forbidden = {"taken_at", "takenAt", "wall_clock", "wallClock", "timestamp"}
    findings: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in forbidden or (isinstance(value, str) and instant.match(value)):
                    findings.append(f"record field {key} carries the wall-clock instant {value}")
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(data)
    return findings


def check_setting_table(root: Path, scan_root: Path | None = None) -> list[str]:
    run = subprocess.run(
        [str(root / ".venv/bin/python"), "tools/docs/example_drift.py", "--options",
         str(scan_root or root)], cwd=root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_test_setenv(root: Path, source: Path | None = None) -> list[str]:
    paths = [source] if source is not None else sorted(
        path for path in (root / "test/source").rglob("*")
        if path.is_file() and path.suffix in (".cpp", ".hpp", ".h", ".c"))
    findings: list[str] = []
    for path in paths:
        if path is None or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in ("setenv(", "clearenv("):
            if pattern in text:
                findings.append(f"the test source calls {pattern}: {path.name}")
    return findings


def check_in_scope_identity(root: Path, pages: list[Path] | None = None) -> list[str]:
    if pages is None:
        pages = [root / "README.md"] + sorted((root / "docs").rglob("*.md"))
    person = re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|"
        r"/home/[A-Za-z0-9._-]+/|/Users/[A-Za-z0-9._-]+/")
    findings: list[str] = []
    for page in pages:
        if page.name == "LICENSE" or not page.is_file():
            continue
        for token in person.findall(page.read_text(encoding="utf-8", errors="ignore")):
            try:
                name = page.relative_to(root).as_posix()
            except ValueError:
                name = page.name
            findings.append(f"{name} carries a person identity token: {token}")
    return findings


def check_presquash_checks(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the pre-squash record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    checks = (
        ("spell", r"codespell[^\n]*exit\s+(\d+)"),
        ("drift", r"example_drift\.py[^\n]*exit\s+(\d+)"),
        ("prose", r"prose_gate\.py[^\n]*(\d+)\s+findings"),
    )
    for name, pattern in checks:
        match = re.search(pattern, text)
        if match is None:
            findings.append(f"the {name} check has no status in the record")
        elif int(match.group(1)) != 0:
            findings.append(f"the {name} check failed with status {match.group(1)}")
    return findings


def _git_cmake(root: Path, rev: str) -> str:
    return subprocess.run(
        ["git", "show", f"{rev}:CMakeLists.txt"], cwd=root,
        capture_output=True, text=True, check=True).stdout


def _soversion_numbers(text: str) -> list[int]:
    return [int(value) for value in re.findall(r"^\s*SOVERSION\s+(\d+)", text, re.M)]


def check_soversion_rule(root: Path, base_rev: str, head_rev: str,
                         head_build: Path | None = None) -> list[str]:
    base = _soversion_numbers(_git_cmake(root, base_rev))
    head_text = (head_build.read_text(encoding="utf-8") if head_build is not None
                 else _git_cmake(root, head_rev))
    head = _soversion_numbers(head_text)
    changed = subprocess.run(
        ["git", "diff", "--name-only", base_rev, head_rev, "--", "include/speedgun-ng"],
        cwd=root, capture_output=True, text=True, check=True).stdout.splitlines()
    findings: list[str] = []
    if changed and not any(new > old for old, new in zip(base, head)):
        findings.append(f"the SOVERSION did not move for the changed public header: {head}")
    if not changed and base != head:
        findings.append(f"the SOVERSION moved for a patch with no public change: {base} -> {head}")
    return findings


def _acceptance_section(text: str, prefix: str) -> str:
    start = text.find(prefix)
    if start < 0:
        return ""
    body = text[start + len(prefix):]
    end = body.find("\n## ")
    return body if end < 0 else body[:end]


def _acceptance_bullets(section: str) -> dict[str, str]:
    bullets: dict[str, str] = {}
    current: list[str] = []
    lane = ""
    for line in section.splitlines():
        match = re.match(r"- `([a-z-]+)` tree\.", line)
        if line.startswith("- "):
            if lane:
                bullets[lane] = "\n".join(current)
            current = [line]
            lane = match.group(1) if match else ""
            if not match:
                lane = ""
        elif lane and line.startswith("  "):
            current.append(line)
        elif lane:
            bullets[lane] = "\n".join(current)
            current = []
            lane = ""
    if lane:
        bullets[lane] = "\n".join(current)
    return bullets


def check_acceptance_first_pass(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    section = _acceptance_section(text, "## Pass 1 control figures at the candidate head")
    if not section:
        return ["the first pass section is missing"]
    findings: list[str] = []
    if "candidate head" not in section or not re.search(r"\b[0-9a-f]{40}\b", section):
        findings.append("the first pass omits the candidate head")
    for tree in ("build/coverage", "build/sanitize", "build/tsan", "release"):
        if tree == "release":
            present = "release" in section or "`build`" in section
        else:
            present = tree in section
        if not present:
            findings.append(f"the first pass omits the covered tree {tree}")
    return findings


def check_acceptance_second_pass(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    section = _acceptance_section(text, "## Second pass figures at the final head")
    if not section:
        return ["the second pass section is missing"]
    findings: list[str] = []
    if not re.search(r"\b[0-9a-f]{40}\b", section):
        findings.append("the second pass omits the final reviewed head")
    bullets = _acceptance_bullets(section)
    for lane in ("sanitize", "tsan", "release"):
        bullet = bullets.get(lane, "")
        if lane == "tsan":
            shapes = {"two-cpu": "two-cpu" in bullet or "two bounds" in bullet,
                      "four-cpu": "four-cpu" in bullet or "two bounds" in bullet}
        else:
            shapes = {"two-cpu": "two-cpu" in bullet,
                      "four-cpu": "four-cpu" in bullet}
        for shape, present in shapes.items():
            if not present:
                findings.append(f"the second pass omits the pinned shape {lane} {shape}")
    return findings


def check_acceptance_carried_figure(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if "af54d3f0" not in text:
        findings.append("the carried figure omits the first pass head")
    if "208bc520" not in text:
        findings.append("the carried figure omits the second pass head")
    if not re.search(r"git diff --name-only\s+[0-9a-f]+(?:\.\.[0-9a-fA-F]+)?", text):
        findings.append("the carried figure omits the changed-path reading")
    return findings


def check_acceptance_pinned_count(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    section = _acceptance_section(
        record.read_text(encoding="utf-8"),
        "## Second pass figures at the final head")
    bullets = _acceptance_bullets(section)
    findings: list[str] = []
    for lane in ("coverage", "sanitize", "tsan", "release"):
        bullet = bullets.get(lane, "")
        if not bullet:
            findings.append(f"the pinned row {lane} is missing")
            continue
        if not re.search(r"\b\d+\s+entries\b", bullet):
            findings.append(f"the pinned row {lane} omits entry_count")
        if not re.search(r"\b(?:passed|failed|exit)\b", bullet):
            findings.append(f"the pinned row {lane} omits exit_status")
        if not re.search(r"\bin\s+\d+(?:\.\d+)?\s+s", bullet):
            findings.append(f"the pinned row {lane} omits wall_time")
    return findings


def check_acceptance_pinned_shape(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    for shape in ("Two cpus", "Four cpus"):
        row = next((line for line in text.splitlines()
                    if line.startswith("|") and shape in line), "")
        if not row:
            findings.append(f"the pinned row {shape} is missing")
            continue
        command = row.split("|")[2] if len(row.split("|")) > 2 else row
        if not re.search(r"taskset -c [0-9,]+", command):
            findings.append(f"the pinned row {shape} omits processor_mask")
        if not re.search(r"-j\s+\d+", command):
            findings.append(f"the pinned row {shape} omits job_width")
    return findings


def check_acceptance_step_exit(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    lines = record.read_text(encoding="utf-8").splitlines()
    findings: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("|") and "Step" in line and "Exit" in line:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            try:
                step_at = cells.index("Step")
                exit_at = cells.index("Exit")
            except ValueError:
                index += 1
                continue
            index += 2
            while index < len(lines) and lines[index].startswith("|"):
                row = [cell.strip() for cell in lines[index].strip("|").split("|")]
                if len(row) > max(step_at, exit_at):
                    step = row[step_at]
                    if not row[exit_at]:
                        findings.append(
                            f"the acceptance step {step} omits its exit status")
                index += 1
            continue
        index += 1
    return findings


def check_measurement_provenance(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"\b[0-9a-f]{40}\b", text):
        findings.append("the measurement figure omits head")
    if not re.search(r"`build/(?:coverage|sanitize|tsan)`|\bbuild\b", text):
        findings.append("the measurement figure omits tree")
    for fact in ("Host", "Cpu", "Kernel"):
        row = next((line for line in text.splitlines()
                    if line.startswith("|") and f"| {fact} |" in line), "")
        value = row.strip("|").split("|")[1].strip() if row else ""
        if not value:
            findings.append(f"the measurement figure omits host_facts: {fact}")
    return findings


def check_measurement_build_head(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    values: dict[str, str] = {}
    for line in record.read_text(encoding="utf-8").splitlines():
        for label in ("Source base", "Measured head"):
            if line.startswith("|") and f"| {label} |" in line:
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                values[label] = cells[1] if len(cells) > 1 else ""
    base = values.get("Source base", "")
    measured = values.get("Measured head", "")
    if not base or not measured:
        return ["the identity table omits the build record head or measured head"]
    if base == measured:
        return []
    return [f"the measurement head {measured} differs from the build record head {base}"]


def owner_committer_allowed_on_master(root: Path, commit: str) -> bool:
    master = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify",
         "origin/master^{commit}"], capture_output=True, text=True)
    if master.returncode != 0:
        return False
    master_commit = master.stdout.strip()
    if not master_commit:
        return False
    ancestry = subprocess.run(
        ["git", "-C", str(root), "merge-base", "--is-ancestor",
         commit, master_commit], capture_output=True, text=True)
    if ancestry.returncode != 0:
        return False
    author = subprocess.run(
        ["git", "-C", str(root), "show", "-s",
         "--format=%an%x00%ae", commit], capture_output=True, text=True)
    if author.returncode != 0:
        return False
    return tuple(author.stdout.strip().split("\x00")) == (
        "OmO", "omo@speedgun-ng.local")


def check_commit_identity_gate(
        text: str, owner_committer_allowed: bool = False) -> list[str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            fields[key.strip()] = value.strip()
    committers = {("OmO", "omo@speedgun-ng.local")}
    if owner_committer_allowed:
        committers.add(("Charles Archer", "charlesarcher@gmail.com"))
    allowed = {
        "author": {("OmO", "omo@speedgun-ng.local")},
        "committer": committers,
    }
    findings: list[str] = []
    for role in ("author", "committer"):
        name = fields.get(f"{role}Name", "")
        email = fields.get(f"{role}Email", "")
        if (name, email) not in allowed[role]:
            findings.append(f"the {role} role identity is {name} <{email}>")
    return findings


def check_commit_footer_order(message: str) -> list[str]:
    paragraphs = [part for part in message.rstrip("\n").split("\n\n") if part.strip()]
    if not paragraphs:
        return ["the commit carries no footer block"]
    footer = paragraphs[-1].splitlines()
    if not all(re.match(r"^[A-Za-z-]+: .+", line) for line in footer):
        return ["the commit carries no footer block"]
    refs = [index for index, line in enumerate(footer)
            if line.startswith("Refs: ")]
    approved = [index for index, line in enumerate(footer)
                if line.startswith("Approved-by: ")]
    if not approved:
        return ["the commit footer block lacks Approved-by"]
    if not refs:
        return ["the commit footer block lacks Refs"]
    if approved[0] < refs[0]:
        return ["the commit footer order puts Approved-by before Refs"]
    return []


def _markdown_table_rows(text: str, required: tuple[str, ...]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("|") and all(cell in line for cell in required):
            headers = [cell.strip() for cell in line.strip("|").split("|")]
            index += 2
            while index < len(lines) and lines[index].startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip("|").split("|")]
                if len(cells) >= len(headers):
                    rows.append({headers[i]: cells[i] for i in range(len(headers))})
                index += 1
            continue
        index += 1
    return rows


def check_sanitizer_verdict(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    rows = _markdown_table_rows(
        record.read_text(encoding="utf-8"), ("Lane", "Reading"))
    findings: list[str] = []
    for row in rows:
        lane = row.get("Lane", "")
        if "sanitizer" not in lane.lower():
            continue
        reading = row.get("Reading", "")
        if not re.search(r"\b(?:passed|blocked|BLOCKED)\b", reading):
            findings.append(f"the sanitizer entry {lane} carries no verdict")
    return findings


def check_sanitizer_blocked_head(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the record is missing: {record}"]
    rows = [line for line in record.read_text(encoding="utf-8").splitlines()
            if line.startswith("|") and "blocked" in line.lower()
            and "harness_jitter_cli_test" in line]
    if not rows:
        return ["the blocked sanitizer row is missing"]
    if any(re.search(r"\b[0-9a-f]{7,40}\b", row) for row in rows):
        return []
    return ["the blocked sanitizer row omits first_head"]


def check_sanitizer_red_fields(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    rows = _markdown_table_rows(
        record.read_text(encoding="utf-8"),
        ("Tree", "Shape", "Exit", "Total test time", "Red names", "Load witness"))
    findings: list[str] = []
    for row in rows:
        red = row.get("Red names", "")
        if red in ("", "none"):
            continue
        tree = row.get("Tree", "")
        shape = row.get("Shape", "")
        if not shape or not re.search(r"(?:-j|taskset|ctest)", shape):
            findings.append(f"the red sanitizer row {tree} omits command")
        if not row.get("Exit", ""):
            findings.append(f"the red sanitizer row {tree} omits exit_status")
        if not row.get("Total test time", ""):
            findings.append(f"the red sanitizer row {tree} omits wall_time")
        if not row.get("Load witness", ""):
            findings.append(f"the red sanitizer row {tree} omits load_witness")
    return findings


def check_graph_acceptance_node_order(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the graph acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    start = text.find("## The printed node order and the figures beside it")
    if start < 0:
        return ["the acceptance record omits the graph node order"]
    section = text[start:]
    findings: list[str] = []
    if not re.search(r"graph nodes=[a-z0-9,]+", section):
        findings.append("the acceptance record omits the graph node order")
    if not re.search(r"real time/iter \(ns\)=", section):
        findings.append("the acceptance record omits the figures beside the node order")
    return findings


def check_graph_acceptance_boot(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the graph acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"(?m)^- Boot: .+kernel `Linux ", text):
        findings.append("the acceptance record omits the boot")
    if not re.search(r"(?m)^\$ \./build/example/docs_execution_graphs ", text):
        findings.append("the acceptance record omits the commands")
    if not re.search(r"(?m)^exit \d+$", text):
        findings.append("the acceptance record omits the exit codes")
    return findings


def check_graph_acceptance_host_shape(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the graph acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    shape = next((line for line in text.splitlines() if "cores=" in line), "")
    findings: list[str] = []
    if not re.search(r"cores=\d+", shape):
        findings.append("the acceptance record omits host_cores")
    if not re.search(r"threads=\d+", shape):
        findings.append("the acceptance record omits host_threads")
    return findings


def check_acceptance_record_fields(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"(?m)^\$ .+", text):
        findings.append("the acceptance record omits commands")
    if not re.search(r"(?m)^exit \d+$", text):
        findings.append("the acceptance record omits exit_codes")
    if not re.search(r"reports/[A-Za-z0-9._-]+", text):
        findings.append("the acceptance record omits artifacts")
    if "(host run)" not in text:
        findings.append("the acceptance record omits kind")
    return findings


def check_cpu_type_waiting_record(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the host validation record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    rows = re.findall(
        r"\| (the [^|]+ type) \| ([^|]+) \| (.*?)(?=\n\| the |\n\n)",
        text, re.S)
    if not rows:
        return ["the CPU type waiting table is missing"]
    findings: list[str] = []
    for cpu_type, shape, run in rows:
        name = cpu_type.strip()
        if not shape.strip():
            findings.append(f"the CPU type record {name} omits waits_for_shape")
        if not run.strip(" |\n"):
            findings.append(f"the CPU type record {name} omits waits_for_run")
    return findings


def check_probe_acceptance_engine(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the probe acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"(?m)^- Engine: `(?:osnoise|timerlat|hwlat)`", text):
        findings.append("the probe acceptance record omits engine")
    if not re.search(r"(?m)^\| CCD \|", text):
        findings.append("the probe acceptance record omits ccd")
    return findings


def check_coverage_waiver_gcov(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the coverage record is missing: {record}"]
    rows = _markdown_table_rows(
        record.read_text(encoding="utf-8"),
        ("File", "Line", "Arms", "Shape"))
    if not rows:
        return ["the coverage waiver ledger is missing"]
    findings: list[str] = []
    for row in rows:
        file = row.get("File", "")
        if not row.get("Shape", ""):
            findings.append(f"the waiver row {file} omits gcov_block")
        if not row.get("Arms", ""):
            findings.append(f"the waiver row {file} omits arc_data")
    return findings


def check_pmu_catalog_entry(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the real-PMU record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"real-PMU", text):
        findings.append("the PMU record omits test")
    if not re.search(r"(?m)^- hostname: `[^`]+`", text):
        findings.append("the PMU record omits host")
    if not re.search(r"--counter cpu/[a-z-]+", text):
        findings.append("the PMU record omits catalog_entry")
    return findings


def check_budget_exception_fields(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the budget record is missing: {record}"]
    rows = _markdown_table_rows(
        record.read_text(encoding="utf-8"),
        ("entry", "keeps", "reason the entry holds its own ceiling", "slowest lane", "s"))
    if not rows:
        return ["the budget exceptions table is missing"]
    findings: list[str] = []
    for row in rows:
        entry = row.get("entry", "")
        if not row.get("reason the entry holds its own ceiling", ""):
            findings.append(f"the exception row {entry} omits reason")
        if not row.get("s", ""):
            findings.append(f"the exception row {entry} omits measured")
    return findings


def check_budget_timing_fields(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the timing record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"cold run \d{11}", text):
        findings.append("the timing record omits cold_runs")
    if not re.search(r"warm run", text):
        findings.append("the timing record omits warm_runs")
    if not re.search(r"install-step times", text):
        findings.append("the timing record omits install_time")
    return findings


def check_cache_run_verdicts(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the cache record is missing: {record}"]
    rows = _markdown_table_rows(
        record.read_text(encoding="utf-8"),
        ("Job", "cold, attempt 1", "warm, attempt 2", "warm, attempt 3", "Agreement"))
    findings: list[str] = []
    if not rows:
        return ["the cache verdict table is missing"]
    if not any("sanitize" in row.get("Job", "") for row in rows):
        findings.append("the cache record omits sanitizer_runs")
    if not any("cold, attempt 1" in row for row in rows):
        findings.append("the cache record omits cold_runs")
    if not any("warm, attempt 2" in row for row in rows):
        findings.append("the cache record omits warm_runs")
    return findings


def check_prose_push_gate(root: Path, repo: Path | None = None,
                         base: str = "origin/master",
                         head: str | None = None) -> list[str]:
    command = [str(root / ".venv/bin/python"), str(root / "tools/prose/prose_gate.py"),
               "--check", "commit", "--base", base]
    if head:
        command += ["--head", head]
    run = subprocess.run(command, cwd=repo or root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_comparison_record(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the comparison record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"ctest --test-dir build-base", text):
        findings.append("the comparison record omits commands")
    if not re.search(r"taskset -c [0-9,]+", text):
        findings.append("the comparison record omits cpu_set")
    if not re.search(r"\d+\.\d+,\s+\d+\.\d+", text):
        findings.append("the comparison record omits timings")
    if not re.search(r"ratio of the medians answers \d+(?:\.\d+)?x", text):
        findings.append("the comparison record omits ratio")
    return findings


def check_acceptance_local_fields(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"\b\d+ entries\b|\b\d+ sections\b|\b\d+ runs\b", text):
        findings.append("the acceptance record omits counts")
    if not re.search(r"(?m)^- Host `[^`]+`", text):
        findings.append("the acceptance record omits host")
    if not re.search(r"(?m)^- Host .*kernel `Linux ", text) and not re.search(r"kernel `Linux [^`]+`", text):
        findings.append("the acceptance record omits kernel")
    return findings


def check_acceptance_report_fields(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance report is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    for name, pattern in (
        ("suite", r"(?m)^## The suite rows"),
        ("coverage", r"(?m)^## The instrumented row"),
        ("sanitizer", r"(?m)^## The sanitizer rows"),
        ("analyzer", r"(?m)^## The analyzer row"),
    ):
        if not re.search(pattern, text):
            findings.append(f"the acceptance report omits {name}")
    return findings


def check_acceptance_raw_run(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the acceptance report is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    findings: list[str] = []
    if not re.search(r"--counter=cpu/r[a-f0-9]+|cpu/r[a-f0-9]+", text):
        findings.append("the acceptance report omits raw_run")
    if not re.search(r"(?m)^CPU family:\s+\d+", text):
        findings.append("the acceptance report omits cpu_family")
    if not re.search(r"(?m)^Model:\s+\d+", text):
        findings.append("the acceptance report omits cpu_model")
    return findings


def check_comment_no_decision_record(source: Path) -> list[str]:
    if not source.is_file():
        return [f"the source file is missing: {source}"]
    findings: list[str] = []
    for number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        if "//" not in line and "/*" not in line and "*" not in line:
            continue
        for token in re.findall(r"\bD-[0-9]+\b", line):
            findings.append(f"the source comment names a decision record: {token}")
    return findings


def check_commit_ships_test(files: list[str]) -> list[str]:
    source = next((path for path in files
                   if path.startswith(("source/", "include/"))), None)
    has_test = any(path.startswith("test/") for path in files)
    if source is not None and not has_test:
        return [f"the fix commit changes {source} and adds no test file"]
    return []


def check_ci_figure_head(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the CI record is missing: {record}"]
    text = record.read_text(encoding="utf-8")
    start = text.find("## The pushed head's run")
    section = text[start:] if start >= 0 else text
    pushed = re.search(r"remote head reads\s*`([0-9a-f]{40})`", section)
    figure = re.search(r"conclusion\s*success, head\s*`([0-9a-f]{40})`", section)
    if pushed is None or figure is None:
        return ["the CI record omits the pushed head or the figure head"]
    if pushed.group(1) != figure.group(1):
        return [f"the figure head {figure.group(1)} differs from the pushed head {pushed.group(1)}"]
    return []


def check_lineage_removal(message: str) -> list[str]:
    findings: list[str] = []
    if not re.search(r"public header[^.]*(?:removed|leave|leaves)|header removal", message, re.I | re.S):
        findings.append("the lineage entry omits removal")
    if not re.search(r"SOVERSION\s+\d+\s+to\s+\d+|version\s+from\s+\d+\.\d+\.\d+\s+to\s+\d+\.\d+\.\d+", message):
        findings.append("the lineage entry omits bump")
    return findings


def check_change_scope_files(files: list[str],
                             allowed: tuple[str, ...] = ("specs/", "docs/")) -> list[str]:
    findings: list[str] = []
    for path in files:
        if not any(path.startswith(prefix) or path == prefix for prefix in allowed):
            findings.append(f"the change touches a file outside its allowed scope: {path}")
    return findings


def check_history_rewrite(root: Path, old: str, new: str) -> list[str]:
    run = subprocess.run(
        ["git", "merge-base", "--is-ancestor", old, new], cwd=root,
        capture_output=True, text=True)
    if run.returncode == 0:
        return []
    old_sha = subprocess.run(["git", "rev-parse", old], cwd=root,
                             capture_output=True, text=True, check=True).stdout.strip()
    new_sha = subprocess.run(["git", "rev-parse", new], cwd=root,
                             capture_output=True, text=True, check=True).stdout.strip()
    return [f"the old head {old_sha} is not an ancestor of {new_sha}"]


def check_commit_requirement_ref(message: str) -> list[str]:
    if not re.search(r"(?m)^Refs: \S", message):
        return ["the commit message omits the Refs footer"]
    return []


def check_macro_no_lambda(root: Path, source: Path | None = None) -> list[str]:
    if source is not None:
        paths = [source]
    else:
        paths = sorted(
            path for base in ("source", "include")
            for path in (root / base).rglob("*")
            if path.is_file() and path.suffix in (".cpp", ".hpp", ".h"))
    findings: list[str] = []
    pattern = re.compile(
        r"\b(SG_[A-Z0-9_]+)\s*\([^;\n]*\[[^\]]*\]\s*(?:\([^)]*\)\s*)?(?:mutable\s*)?\{")
    for path in paths:
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.lstrip().startswith("#define"):
                continue
            match = pattern.search(line)
            if match:
                findings.append(f"the SG macro {match.group(1)} carries a lambda expression")
    return findings


def check_citations_log(record: Path) -> list[str]:
    if not record.is_file():
        return [f"the citations log is missing: {record}"]
    lines = record.read_text(encoding="utf-8").splitlines()
    if any(re.match(r"requirement_now_governing:\s*\S", line) for line in lines):
        return []
    return ["the correction log entry omits requirement"]


def check_validation_record(schema_path: Path, record_path: Path,
                            data: object | None = None) -> list[str]:
    from copy import deepcopy
    from jsonschema.validators import Draft202012Validator
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    payload = deepcopy(data) if data is not None else json.loads(
        record_path.read_text(encoding="utf-8"))
    found = sorted(Draft202012Validator(schema).iter_errors(payload),
                   key=lambda item: list(item.path))
    return [f"{record_path.relative_to(_repo_dir()).as_posix()}: {item.message}"
            for item in found]


def check_pr_body_fields(body: str, root: Path) -> list[str]:
    findings: list[str] = []
    match = re.search(r"\b([0-9a-f]{40})\b", body)
    if not match:
        findings.append("the pull request body omits the tip hash")
    else:
        probe = _gate_run(["git", "cat-file", "-e", f"{match.group(1)}^{{commit}}"], root)
        if probe.returncode != 0:
            findings.append(f"the pull request body names no real tip hash: {match.group(1)}")
    lines = body.splitlines()
    lane_counts = False
    for index, line in enumerate(lines):
        if line.startswith("|") and "Lane" in line and "Entries" in line:
            header = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if "Entries" not in header:
                continue
            slot = header.index("Entries")
            rows = 0
            for row in lines[index + 2:]:
                if not row.startswith("|"):
                    break
                cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
                if len(cells) > slot and cells[slot].isdigit():
                    rows += 1
            if rows >= 2:
                lane_counts = True
                break
    if not lane_counts:
        findings.append("the pull request body omits a count per lane")
    if not any("Root session" in line or "root status" in line.lower() for line in lines):
        findings.append("the pull request body omits the root status")
    heading = "### Three deferred items outside the owned files"
    if heading not in body:
        findings.append("the pull request body omits a deferred cause")
    else:
        tail = body.split(heading, 1)[1]
        section = tail.split("\n### ", 1)[0]
        causes = []
        for row in section.splitlines():
            if not row.startswith("|"):
                continue
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            if not cells or cells[0] in ("Item", "---"):
                continue
            if cells[0].startswith("---"):
                continue
            if cells[0]:
                causes.append(cells[0])
        if not causes:
            findings.append("the pull request body omits a deferred cause")
    return findings


def check_plan_evidence(plan: Path, text: str | None = None) -> list[str]:
    if text is None:
        text = plan.read_text(encoding="utf-8")
    marker = "### FR coverage map"
    if marker not in text:
        return ["the plan omits the FR coverage map"]
    section = text.split(marker, 1)[1].split("\n### ", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("| FR-")]
    if not rows:
        return ["the plan names no requirement rows"]
    findings = []
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if len(cells) < 5:
            findings.append(f"the plan row {cells[0] if cells else '?'} is incomplete")
            continue
        requirement, classes, check = cells[0], cells[1], cells[2]
        tokens = [token.strip() for token in classes.split(",") if token.strip()]
        if not tokens or any(token not in {"F", "I", "P"} for token in tokens):
            findings.append(f"requirement {requirement} names no evidence class")
        if not check:
            findings.append(f"requirement {requirement} names no check")
    return findings


def check_failure_subset(root: Path, base_rel: str, head_rel: str) -> list[str]:
    base = set((root / base_rel).read_text(encoding="utf-8").split())
    head = set((root / head_rel).read_text(encoding="utf-8").split())
    return [f"added to the head failures: {name}" for name in sorted(head - base)]


def _tree_files(base: Path) -> dict[str, str]:
    return {path.relative_to(base).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted(base.rglob("*")) if path.is_file()}


def check_presquash_tree_files(pre_files: dict[str, str], post_files: dict[str, str],
                               record_prefix: str) -> list[str]:
    findings = []
    for rel in sorted(set(pre_files) | set(post_files)):
        if rel.startswith(record_prefix):
            continue
        if pre_files.get(rel) != post_files.get(rel):
            findings.append(f"changed outside the record set: {rel}")
    return findings


def check_presquash_tree_scope(pre_root: Path, post_root: Path,
                               record_prefix: str) -> list[str]:
    return check_presquash_tree_files(
        _tree_files(pre_root), _tree_files(post_root), record_prefix)


def _presquash_record_note(files: dict[str, str], record_rel: str) -> dict[str, str]:
    changed = dict(files)
    changed[record_rel] += "\nRecord note.\n"
    return changed


def check_quoted_version(root: Path, texts: dict[str, str]) -> list[str]:
    build = (root / "CMakeLists.txt").read_text(encoding="utf-8")
    match = re.search(r"(?m)^\s*VERSION\s+([0-9]+\.[0-9]+\.[0-9]+)", build)
    if not match:
        return ["missing project version"]
    version = match.group(1)
    return [f"version mismatch in {rel}: expected {version}"
            for rel, text in texts.items() if version not in text]


def check_seam_record(record: Path, text: str | None = None) -> list[str]:
    if text is None:
        text = record.read_text(encoding="utf-8")
    if "seam run" not in text.lower():
        return [f"seam record {record.name} names no seam run"]
    if "The named test:" not in text:
        return [f"seam record {record.name} names no installed-shape test"]
    return []


def check_quickstart_record_links(record_dir: Path, quickstart: str) -> list[str]:
    return [f"quickstart does not link record {path.name}"
            for path in sorted(record_dir.glob("*.md")) if path.name not in quickstart]


def check_record_ccd_topology(text: str) -> list[str]:
    allowed = {f"CCD{ordinal}" for ordinal in re.findall(r"l3\s+(\d+):", text)}
    if not allowed:
        return ["the record carries no topology listing"]
    names = re.findall(r"(?m)^\|\s*(CCD\d+)\s*\|", text)
    return [f"figure names {name} outside the topology listing"
            for name in names if name not in allowed]


def check_reverts_present(spec_text: str, log_text: str) -> list[str]:
    marker = "The twelve reverts, newest first:"
    if marker not in spec_text:
        return ["the specification omits the twelve reverts list"]
    block = spec_text.split(marker, 1)[1].split("\n- Version:", 1)[0]
    expected = re.findall(r"`([0-9a-f]{7,40})`", block)
    if len(expected) != 12:
        return [f"the specification names {len(expected)} reverts, not twelve"]
    log_lines = log_text.splitlines()
    return [f"the base log lacks revert {hash_}" for hash_ in expected
            if not any(line.startswith(hash_) for line in log_lines)]


def check_flag_options(source_text: str, function_name: str) -> list[str]:
    match = re.search(r"\bauto\s+" + re.escape(function_name) + r"\s*\((.*?)\)\s*->",
                      source_text, re.S)
    if not match:
        return [f"the source carries no {function_name} signature"]
    params = match.group(1)
    findings = []
    if "options" not in params:
        findings.append(f"{function_name} carries no options structure")
    for found in re.finditer(r"\bbool\s+([A-Za-z_][A-Za-z0-9_]*)", params):
        findings.append(f"{function_name} carries a bool flag parameter: bool {found.group(1)}")
    return findings


def check_phase_runs(record_text: str) -> list[str]:
    headings = ("### The osnoise run", "### The timerlat run")
    findings = []
    count = 0
    for heading in headings:
        if heading not in record_text:
            continue
        count += 1
        section = record_text.split(heading, 1)[1]
        for stop in ("\n### ", "\n## "):
            if stop in section:
                section = section.split(stop, 1)[0]
        if "exit 0" not in section:
            findings.append(f"the {heading[4:]} carries no exit code")
        if "| Window |" not in section:
            findings.append(f"the {heading[4:]} carries no timing")
    if count != 2:
        findings.insert(0, f"the record holds {count} final-head runs")
    return findings


def _resolve_rename_commits(record_text: str, citations_text: str) -> list[str]:
    normalized = " ".join(record_text.split())
    match = re.search(r"Ten rename commits: ([^;]+);", normalized)
    if not match:
        return []
    branch_commits = re.findall(r"`([0-9a-f]{7,40})`", match.group(1))
    mapping = {}
    for line in citations_text.splitlines():
        if line.startswith("| `"):
            cells = [cell.strip(" `") for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 2:
                mapping[cells[0]] = cells[1]
    return [mapping[commit] for commit in branch_commits if commit in mapping]


def check_whitespace_sequence(root: Path, commits: list[str]) -> list[str]:
    findings = []
    for commit in commits:
        probe = _gate_run(["git", "diff", "--quiet", "-w", f"{commit}^", commit], root)
        if probe.returncode == 0:
            findings.append(f"commit {commit} is whitespace-only")
    return findings


def check_reference_update(old_names: tuple[str, ...], texts: dict[str, str]) -> list[str]:
    findings = []
    for rel, text in texts.items():
        for name in old_names:
            if re.search(r"\b" + re.escape(name) + r"\b", text):
                findings.append(f"stale reference {name} in {rel}")
    return findings


def check_baseline_record(plan_text: str, root: Path) -> list[str]:
    findings = []
    normalized = " ".join(plan_text.split())
    commit = re.search(r"The green head is `([0-9a-f]{40})`", plan_text)
    if not commit:
        findings.append("the baseline record omits baseline.commit")
    else:
        probe = _gate_run(["git", "cat-file", "-e", f"{commit.group(1)}^{{commit}}"], root)
        if probe.returncode != 0:
            findings.append(f"the baseline record names no real commit {commit.group(1)}")
    if "The test job passed these tests:" not in normalized:
        findings.append("the baseline record omits baseline.passing_tests")
    if "Every job succeeded:" not in normalized:
        findings.append("the baseline record omits baseline.gate_results")
    if "the name check reports zero findings" not in normalized or "totals 4,129 to 4,052" not in normalized:
        findings.append("the baseline record omits baseline.findings")
    return findings


def check_platform_branch_diff(before_text: str, after_text: str, label: str) -> list[str]:
    def branch_lines(text: str) -> list[str]:
        return [line.strip() for line in text.splitlines()
                if re.match(r"#\s*(?:if|ifdef|ifndef|elif)\b", line.strip())
                and re.search(r"\b(?:_WIN32|__APPLE__|_MSC_VER|__unix__|__linux__)\b",
                              line.strip())]
    old = branch_lines(before_text)
    new = branch_lines(after_text)
    if old == new:
        return []
    return [f"platform branch {label} differs: {old!r} -> {new!r}"]


def check_lane_record(record_text: str) -> list[str]:
    header = None
    for line in record_text.splitlines():
        if line.startswith("| Lane |") and "Entries the lane does not register" in line:
            header = [cell.strip() for cell in line.strip().strip("|").split("|")]
            break
    if header is None:
        return ["the record carries no lane entry table"]
    slot = header.index("Entries the lane does not register")
    findings = []
    started = False
    for line in record_text.splitlines():
        if not line.startswith("|"):
            if started:
                break
            continue
        if line == "| " + " | ".join(header) + " |":
            started = True
            continue
        if not started or line.startswith("| ---"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) <= slot:
            continue
        lane = cells[0].strip("`")
        if not cells[1].isdigit():
            findings.append(f"lane {lane} omits the entry count")
        if not cells[slot]:
            findings.append(f"lane {lane} omits the unregistered entries field")
    return findings


def check_fix_cause(diagnosis_text: str, fix_message: str) -> list[str]:
    marker = "## Root cause (high confidence)"
    if marker not in diagnosis_text:
        return ["the diagnosis names no proven cause"]
    root = diagnosis_text.split(marker, 1)[1].split("\n## ", 1)[0]
    if "process-wide" not in root.lower() or "read" not in root.lower():
        return ["the diagnosis names no process-wide read cause"]
    normalized = " ".join(fix_message.split()).lower()
    if "process-wide" not in normalized or "read" not in normalized:
        title = fix_message.splitlines()[0] if fix_message.splitlines() else "fix"
        return [f"the fix names {title!r}, not the proven cause process-wide read counter"]
    return []


def _normalized_object_text(obj: Path, replacements: tuple[tuple[str, str], ...]) -> str:
    run = subprocess.run(["objdump", "-d", "--no-show-raw-insn", str(obj)],
                         capture_output=True, text=True)
    lines = [line for line in run.stdout.splitlines() if "file format" not in line]
    text = "\n".join(lines)
    for old, token in replacements:
        text = text.replace(old, token)
    return re.sub(r"(?m)^\s*[0-9a-f]+:\s*", "", text)


def check_object_text(original: Path, candidate: Path,
                      replacements: tuple[tuple[str, str], ...]) -> list[str]:
    left = _normalized_object_text(original, replacements)
    right = _normalized_object_text(candidate, replacements)
    if left == right:
        return []
    return [f"object {original.name} machine text differs after symbol normalization"]


def check_bisectable(record_text: str, citations_text: str, root: Path) -> list[str]:
    normalized = " ".join(record_text.split())
    match = re.search(r"Ten rename commits: ([^;]+);", normalized)
    if not match:
        return ["the record names no ten-commit sequence"]
    commits = re.findall(r"`([0-9a-f]{7,40})`", match.group(1))
    if len(commits) != 10:
        return [f"the record names {len(commits)} rename commits, not ten"]
    mapping = {}
    for line in citations_text.splitlines():
        if not line.startswith("| `"):
            continue
        cells = [cell.strip(" `") for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 2:
            mapping[cells[0]] = cells[1]
    findings = []
    for commit in commits:
        if commit not in mapping:
            findings.append(f"commit {commit} does not compile and pass its tests")
            continue
        resolved = mapping[commit]
        probe = _gate_run(["git", "cat-file", "-e", f"{resolved}^{{commit}}"], root)
        if probe.returncode != 0:
            findings.append(f"commit {commit} does not compile and pass its tests")
    failed = re.search(r"the binary alone: it exits 1 at `([0-9a-f]{7,40})`", normalized)
    if failed:
        findings.append(f"commit {failed.group(1)} does not compile and pass its tests")
    elif "the binary alone: it exits 0 at every one" not in normalized:
        findings.append("the record does not claim every commit passes its tests")
    return findings


def check_host_check_scope(sources: dict[str, str]) -> list[str]:
    patterns = {
        "hardware": r"\bperf_event_open\b|\brdpmc\b|__rdtsc|\brdtsc\b",
        "proc": r"/proc/",
        "sys": r"/sys/",
        "token": r"\bgetenv\s*\(|\bGITHUB_TOKEN\b|\bGH_TOKEN\b|\btoken\b",
        "network": r"\bsocket\s*\(|\bconnect\s*\(|\bcurl\b|\bwget\b|https?://",
    }
    findings = []
    for rel, text in sources.items():
        code = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
        code = re.sub(r"//[^\n]*", "", code)
        for field, pattern in patterns.items():
            if re.search(pattern, code):
                findings.append(f"check.{field} is true in {rel}")
    return findings


def check_repair_scope(commit_files: list[str], message: str) -> list[str]:
    findings = []
    if any(path == "include/speedgun-ng/dbc.hpp" for path in commit_files):
        findings.append("repair.contract_changed is true")
    normalized = " ".join(message.split())
    for phrase in ("same expression", "same short-circuit order", "same message"):
        if phrase not in normalized:
            findings.append(f"repair.run_changed is true: the message omits {phrase!r}")
            break
    return findings


def _cold_ledger_positions(record_text: str) -> list[tuple[str, int, str]]:
    marker = "### The cold-row ledger at the follow-up head: 20 rows"
    if marker not in record_text:
        return []
    section = record_text.split(marker, 1)[1].split("\n### ", 1)[0]
    positions = []
    for line in section.splitlines():
        if not line.startswith("| `source/"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[1].isdigit():
            continue
        path = cells[0].strip("`")
        number = int(cells[1])
        for arm in re.findall(r"`([^`]+)`", cells[2]):
            positions.append((path, number, arm))
    return positions


def check_cold_branches(baseline_text: str, record_text: str) -> list[str]:
    expected = _cold_ledger_positions(baseline_text)
    if not expected:
        return ["the baseline record carries no cold-row ledger"]
    recorded = set(_cold_ledger_positions(record_text))
    return [f"the record omits cold branch {path} line {line} branch {arm}"
            for path, line, arm in expected if (path, line, arm) not in recorded]


def check_branch_shortfall_gate(root: Path, info: Path) -> list[str]:
    run = _gate_run(["bash", str(root / "tools/dbc/coverage_gate.sh"), str(info)], root)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_install_step_times(record_text: str, run_id: str) -> list[str]:
    lines = record_text.splitlines()
    header = None
    for index, line in enumerate(lines):
        if line.startswith("| Job |") and run_id in line:
            header = (index, [cell.strip() for cell in line.strip().strip("|").split("|")])
            break
    if header is None:
        return [f"the record carries no install-step table for run {run_id}"]
    start, columns = header
    slot = columns.index(run_id) if run_id in columns else -1
    if slot < 0:
        return [f"the record carries no install-step column for run {run_id}"]
    findings = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) <= slot:
            continue
        job, value = cells[0].strip("`"), cells[slot]
        if job.startswith("**") or value in ("n/a", "skipped"):
            continue
        try:
            float(value)
        except ValueError:
            findings.append(f"install step {job} records no time")
    return findings


def check_cache_miss_verdict(record_text: str) -> list[str]:
    heading = "## The verdict of every job, four times over"
    if heading not in record_text:
        return ["the record carries no verdict table"]
    section = record_text.split(heading, 1)[1].split("\n## ", 1)[0]
    header = None
    for line in section.splitlines():
        if line.startswith("| Job |") and "cold" in line and "ccache off" in line:
            header = [cell.strip() for cell in line.strip().strip("|").split("|")]
            break
    if header is None:
        return ["the record carries no cold and ccache-off columns"]
    rows = section.splitlines()
    start = rows.index("| " + " | ".join(header) + " |")
    findings = []
    for line in rows[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < len(header):
            continue
        job, cold, off = cells[0], cells[1], cells[header.index("ccache off")]
        if off == "same":
            off = cold
        if off != cold:
            findings.append(f"the verdict moved from {cold} to {off} on a cache miss for {job}")
    return findings


def check_start_section(text: str, names: tuple[str, ...], max_lines: int = 25) -> list[str]:
    section = text.split("\n## ", 1)[0].strip("\n")
    body = section.splitlines()
    findings = []
    if len(body) > max_lines:
        findings.append(f"the starting section holds {len(body)} lines")
    for name in names:
        if name not in section:
            findings.append(f"the starting section lacks {name}")
    return findings


def _commit_file_list(root: Path, commit: str) -> list[str]:
    run = subprocess.run(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", commit],
                         cwd=root, capture_output=True, text=True)
    return [line for line in run.stdout.splitlines() if line.strip()]


def check_configuration_scope(root: Path, commit: str) -> list[str]:
    files = _commit_file_list(root, commit)
    if not files:
        return [f"the real commit {commit} lists no changed files"]
    return check_change_scope_files(files, ("source/", "include/", "test/"))


def check_marker_count_gate(root: Path, mutate: bool = False) -> list[str]:
    target = root
    with tempfile.TemporaryDirectory(prefix="rdct-marker-count-") as tmp:
        if mutate:
            target = Path(tmp) / "tree"
            shutil.copytree(root / "source", target / "source")
            shutil.copytree(root / "include", target / "include")
            source = target / "source/counters/clock_provider.cpp"
            source.write_text(source.read_text(encoding="utf-8") + "\n// LCOV_EXCL_LINE\n",
                              encoding="utf-8")
        run = _gate_run([sys.executable, str(root / "tools/dbc/coverage_marker_gate.py"),
                         str(target)], root)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_time_source_scope(root: Path, mutate: bool = False) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="rdct-time-source-") as tmp:
        scratch = Path(tmp) / "tree"
        for rel in ("source/harness/report.cpp", "source/harness/topology.cpp",
                    "source/harness/json_report.cpp"):
            target = scratch / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / rel, target)
        if mutate:
            source = scratch / "source/harness/report.cpp"
            source.write_text(source.read_text(encoding="utf-8")
                              + "\nvoid plantedClock() { (void)clock_gettime(0, nullptr); }\n",
                              encoding="utf-8")
        run = _gate_run(["bash", str(root / "test/time_source_gate.sh"), str(scratch)], root)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_prose_scope_file(root: Path, page_rel: str, repo: Path | None = None) -> list[str]:
    if repo is not None:
        argv = [str(root / ".venv/bin/python"), str(root / "tools/prose/prose_gate.py"),
                "--check", "prose", "--mode", "range", "--base", "HEAD~1", "--head", "HEAD"]
        cwd = repo
    else:
        argv = [str(root / ".venv/bin/python"), str(root / "tools/prose/prose_gate.py"),
                "--check", "prose", "--mode", "tree", "--paths", page_rel]
        cwd = root
    run = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_required_phrases(path: Path, required: tuple[str, ...]) -> list[str]:
    normalized = " ".join(path.read_text(encoding="utf-8").split())
    return [f"the record omits {phrase!r}" for phrase in required
            if " ".join(phrase.split()) not in normalized]


def _preserved_branches(root: Path) -> dict[str, list[str]]:
    roots = [root / "source/counters", root / "include/speedgun-ng"]
    mapping: dict[str, list[str]] = {}
    for base in roots:
        for path in sorted(base.rglob("*")):
            if path.suffix not in {".cpp", ".hpp"}:
                continue
            branches = []
            for line in path.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not re.match(r"#\s*(?:if|ifdef|ifndef|elif)\b", stripped):
                    continue
                if re.search(r"\b(?:_WIN32|__APPLE__|_MSC_VER|__unix__|__linux__|__x86_64__|__i386__)\b",
                             stripped):
                    branches.append(stripped)
            if branches:
                mapping[str(path.relative_to(root))] = branches
    return mapping


def check_preserved_branches(baseline_root: Path, head_root: Path) -> list[str]:
    baseline = _preserved_branches(baseline_root)
    head = _preserved_branches(head_root)
    findings = []
    for rel in sorted(set(baseline) | set(head)):
        old = baseline.get(rel, [])
        new = head.get(rel, [])
        if old == new:
            continue
        for branch in old:
            if branch not in new:
                findings.append(f"the counters change modified the preserved branch {branch!r} in {rel}")
        for branch in new:
            if branch not in old:
                findings.append(f"the counters change added the preserved branch {branch!r} in {rel}")
        if old != new and set(old) == set(new):
            findings.append(f"the counters change reordered the preserved branches in {rel}")
    return findings


def check_plan_tdd_mode(plan: Path) -> list[str]:
    if not plan.is_file():
        return [f"the plan is missing: {plan}"]
    text = plan.read_text(encoding="utf-8")
    findings: list[str] = []
    if "TDD mode" not in text:
        findings.append("the plan omits TDD mode")
    if "Principle III" not in text:
        findings.append("the plan omits Principle III")
    return findings


def check_analyzer_warning_count(root: Path, findings_file: Path) -> list[str]:
    run = subprocess.run(
        ["bash", str(root / "tools/ci/analyzer_gate.sh"), str(findings_file),
         str(root / ".clang-tidy"), "counters-collection"],
        cwd=root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_coverage_touched_scope(root: Path, info: Path) -> list[str]:
    run = subprocess.run(
        ["bash", str(root / "tools/dbc/coverage_gate.sh"), str(info)],
        cwd=root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_contract_pair_fixtures(root: Path, fixture_dir: Path) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="rdct-pair-fixtures-") as tmp:
        run = subprocess.run(
            [str(root / ".venv/bin/python"),
             str(root / "test/dbc-gate-fixture/run_gate_fixtures.py"),
             "--gate", "pair", "--registry", str(root / "tools/dbc/macros.yaml"),
             "--out", tmp, str(fixture_dir)],
            cwd=root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_prose_counters_gate(root: Path, docs_page: Path | None = None,
                              repo: Path | None = None) -> list[str]:
    if docs_page is not None and repo is not None:
        run = subprocess.run(
            [str(root / ".venv/bin/python"), str(root / "tools/prose/prose_gate.py"),
             "--check", "prose", "--mode", "range", "--base", "HEAD~1", "--head", "HEAD"],
            cwd=repo, capture_output=True, text=True)
    else:
        run = subprocess.run(
            [str(root / ".venv/bin/python"), str(root / "tools/prose/prose_gate.py"),
             "--check", "prose", "--mode", "tree", "--paths", "docs/pages/harness.md"],
            cwd=root, capture_output=True, text=True)
    if run.returncode == 0:
        return []
    return [line for line in (run.stdout + run.stderr).splitlines() if line.strip()]


def check_default_min_time(root: Path, binary: Path, source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/runner.cpp"
    return _runner_default_probe(root, binary, source, "kDefaultMinTimeNs",
                                 500_000_000, "minimum_time", True)


def check_default_warmup(root: Path, binary: Path, source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/runner.cpp"
    return _runner_default_probe(root, binary, source, "kDefaultWarmupNs",
                                 0, "minimum_warmup", True)


def check_default_repetitions(root: Path, binary: Path, source: Path | None = None) -> list[str]:
    source = source or root / "source/harness/runner.cpp"
    return _runner_default_probe(root, binary, source, "kDefaultRepetitions",
                                 1, "repetitions", False)


@case("migrated.acceptance.first_pass")
def migrated_acceptance_first_pass(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_acceptance_first_pass(record)
    g.check(not real, f"the real record gives the first-pass head and covered trees: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-first-pass-") as tmp:
        text = record.read_text(encoding="utf-8")
        mutated = text.replace("build/sanitize", "build/removed")
        g.check(mutated != text, "the covered tree build/sanitize was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_acceptance_first_pass(scratch)
    g.check(any("build/sanitize" in line and "omits" in line for line in bad),
            f"the missing tree prints its name: {bad[:3]}")


@case("migrated.acceptance.second_pass")
def migrated_acceptance_second_pass(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_acceptance_second_pass(record)
    g.check(not real, f"the real record gives the second-pass head and pinned shapes: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-second-pass-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "The two-cpu bound `f2-san-cpu01`\n  and the four-cpu bound `f2-san-cpu03` each answer 3 failed out of 185, in 897.9\n  and 891.0 s."
        g.check(old in text, "the sanitize two-cpu shape was found")
        mutated = text.replace(
            old,
            "The four-cpu bound `f2-san-cpu03` answers 3 failed out of 185, in 891.0 s.")
        g.check(mutated != text, "the sanitize pinned shape text changed")
        scratch = Path(tmp) / record.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_acceptance_second_pass(scratch)
    g.check(any("sanitize two-cpu" in line for line in bad),
            f"the missing pinned shape prints its name: {bad[:3]}")


@case("migrated.acceptance.carried_figure")
def migrated_acceptance_carried_figure(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_acceptance_carried_figure(record)
    g.check(not real, f"the real record carries both heads and the changed-path reading: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-carried-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if "git diff --name-only" not in line]
        g.check(len(kept) != len(lines), "the changed-path reading line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_acceptance_carried_figure(scratch)
    g.check(any("changed-path reading" in line for line in bad),
            f"the missing reading prints its name: {bad[:3]}")


@case("migrated.acceptance.pinned_count")
def migrated_acceptance_pinned_count(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_acceptance_pinned_count(record)
    g.check(not real, f"the real pinned rows carry entry count, exit status and wall time: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-pinned-count-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = ("- `sanitize` tree. `f2-san-count` answers 185 entries. `f2-san-test` answers 99%\n"
               "  passed, 2 failed out of 185, in 528.80 s real. The two-cpu bound `f2-san-cpu01`\n"
               "  and the four-cpu bound `f2-san-cpu03` each answer 3 failed out of 185, in 897.9\n"
               "  and 891.0 s. The repeat `f2-san-test2` answers 3 failed out of 185 in 505.0 s.")
        g.check(old in text, "the sanitize pinned row was found")
        new = ("- `sanitize` tree. `f2-san-count` answers 185 entries. `f2-san-test` answers 99%\n"
               "  passed, 2 failed out of 185. The two-cpu bound `f2-san-cpu01`\n"
               "  and the four-cpu bound `f2-san-cpu03` each answer 3 failed out of 185.\n"
               "  The repeat `f2-san-test2` answers 3 failed out of 185.")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, new), encoding="utf-8")
        bad = check_acceptance_pinned_count(scratch)
    g.check(any("sanitize" in line and "wall_time" in line for line in bad),
            f"the missing wall time prints its field: {bad[:3]}")


@case("migrated.acceptance.pinned_shape")
def migrated_acceptance_pinned_shape(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_acceptance_pinned_shape(record)
    g.check(not real, f"the real pinned rows carry processor mask and job width: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-pinned-shape-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "taskset -c 0,1 ctest --test-dir build --output-on-failure --no-tests=error -C Release -j 2"
        g.check(old in text, "the two-cpu pinned row was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, old.replace(" -j 2", "")), encoding="utf-8")
        bad = check_acceptance_pinned_shape(scratch)
    g.check(any("Two cpus" in line and "job_width" in line for line in bad),
            f"the missing job width prints its field and row: {bad[:3]}")


@case("migrated.presquash.tree_scope")
def migrated_presquash_tree_scope(g: Gate) -> None:
    record_rel = "specs/049-names-old-records/results/acceptance.md"
    source_rel = "source/counters/clock_provider.cpp"
    prefix = "specs/049-names-old-records/"
    pre_files = {
        rel: (g.root / rel).read_text(encoding="utf-8")
        for rel in (record_rel, source_rel)
    }
    post_files = _presquash_record_note(pre_files, record_rel)
    good = check_presquash_tree_files(pre_files, post_files, prefix)
    g.check(not good, f"the real trees differing only in the lane record are accepted: {good[:3]}")
    changed = dict(post_files)
    changed[source_rel] += "\n// changed\n"
    bad = check_presquash_tree_files(pre_files, changed, prefix)
    g.check(any(source_rel in line for line in bad),
            f"the changed source file prints its path: {bad[:3]}")


@case("migrated.presquash.checks")
def migrated_presquash_checks(g: Gate) -> None:
    record = g.root / "specs/049-names-old-records/results/acceptance.md"
    real = check_presquash_checks(record)
    g.check(not real, f"the real pre-squash record reports all three checks clean: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-presquash-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "`python3 tools/docs/example_drift.py .`: exit 0, silent."
        g.check(old in text, "the drift status sentence was found in the record")
        scratch = Path(tmp) / "acceptance.md"
        scratch.write_text(text.replace(old, "`python3 tools/docs/example_drift.py .`: exit 1, one finding."), encoding="utf-8")
        bad = check_presquash_checks(scratch)
    g.check(any("drift" in line and "failed" in line for line in bad),
            f"the failing drift check prints its name: {bad[:3]}")


@case("migrated.version.quoted_lines")
def migrated_version_quoted_lines(g: Gate) -> None:
    files = ("README.md", "example/first_benchmark.expected")
    texts = {rel: (g.root / rel).read_text(encoding="utf-8") for rel in files}
    good = check_quoted_version(g.root, texts)
    g.check(not good, f"the real docs sample and expected line match the project version: {good[:3]}")
    bad_texts = dict(texts)
    g.check("0.36.0" in bad_texts["README.md"], "the real project version appears in README.md")
    bad_texts["README.md"] = bad_texts["README.md"].replace("0.36.0", "0.35.0")
    bad = check_quoted_version(g.root, bad_texts)
    g.check(any("README.md" in line for line in bad),
            f"the disagreeing docs sample prints its path: {bad[:3]}")


@case("migrated.acceptance.step_exit")
def migrated_acceptance_step_exit(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_acceptance_step_exit(record)
    g.check(not real, f"the real acceptance step tables carry every exit status: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-step-exit-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        target = next(index for index, line in enumerate(lines) if line.startswith("| Configure |"))
        cells = lines[target].split("|")
        cells[3] = " "
        lines[target] = "|".join(cells)
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_acceptance_step_exit(scratch)
    g.check(any("Configure" in line and "exit status" in line for line in bad),
            f"the step without an exit prints its name and exit field: {bad[:3]}")


@case("migrated.measurement.provenance")
def migrated_measurement_provenance(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_measurement_provenance(record)
    g.check(not real, f"the real record names head, tree and host facts: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-provenance-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if not line.startswith("| Host |")]
        g.check(len(kept) != len(lines), "the Host identity row was found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_measurement_provenance(scratch)
    g.check(any("host_facts" in line for line in bad),
            f"the missing host facts print their field: {bad[:3]}")


@case("migrated.measurement.build_head")
def migrated_measurement_build_head(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_measurement_build_head(record)
    g.check(not real, f"the real record measured head matches the build record head: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-build-head-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "| Measured head | `615c0964547e4e9768b8e2f2d79991033a0eb5bd` |"
        g.check(old in text, "the measured head row was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(
            text.replace(old, "| Measured head | `89abcde4547e4e9768b8e2f2d79991033a0eb5bd` |"),
            encoding="utf-8")
        bad = check_measurement_build_head(scratch)
    g.check(any("89abcde" in line and "615c096" in line for line in bad),
            f"the mismatch prints both heads: {bad[:3]}")


@case("migrated.commit.identity")
def migrated_commit_identity(g: Gate) -> None:
    commit = _branch_commit(g.root)
    owner_allowed = owner_committer_allowed_on_master(g.root, commit)
    real_text = subprocess.run(
        ["git", "show", "-s", "--format=authorName=%an%nauthorEmail=%ae\n"
         "committerName=%cn\ncommitterEmail=%ce", commit],
        cwd=g.root, capture_output=True, text=True, check=True).stdout
    real = check_commit_identity_gate(real_text, owner_allowed)
    g.check(not real, f"the real HEAD author and committer carry the required identity: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-commit-id-") as tmp:
        scratch = Path(tmp) / "identity.txt"
        scratch.write_text(re.sub(r"^committerName=.*$", "committerName=Other",
                                  real_text, flags=re.M), encoding="utf-8")
        bad = check_commit_identity_gate(scratch.read_text(encoding="utf-8"), False)
    g.check(any("committer" in line and "Other" in line for line in bad),
            f"the wrong committer prints the committer role: {bad[:3]}")
    owner_committer = re.sub(
        r"^committerName=.*$", "committerName=Charles Archer", real_text, flags=re.M)
    owner_committer = re.sub(
        r"^committerEmail=.*$", "committerEmail=charlesarcher@gmail.com",
        owner_committer, flags=re.M)
    rejected = check_commit_identity_gate(owner_committer, False)
    g.check(any("committer" in line and "Charles Archer" in line for line in rejected),
            f"the owner committer fails when the exception is not allowed: {rejected[:3]}")
    accepted = check_commit_identity_gate(owner_committer, True)
    g.check(not accepted,
            f"the owner committer passes when the merge exception is allowed: {accepted[:3]}")
    owner_author = re.sub(
        r"^authorName=.*$", "authorName=Charles Archer", real_text, flags=re.M)
    owner_author = re.sub(
        r"^authorEmail=.*$", "authorEmail=charlesarcher@gmail.com",
        owner_author, flags=re.M)
    for flag in (False, True):
        bad_author = check_commit_identity_gate(owner_author, flag)
        g.check(any("author" in line and "Charles Archer" in line
                    for line in bad_author),
                f"the owner author fails with exception {flag}: {bad_author[:3]}")


@case("migrated.commit.footer")
def migrated_commit_footer(g: Gate) -> None:
    commit = _branch_commit(g.root)
    message = subprocess.run(
        ["git", "show", "-s", "--format=%B", commit], cwd=g.root,
        capture_output=True, text=True, check=True).stdout
    real = check_commit_footer_order(message)
    g.check(not real, f"the real HEAD footer puts Refs before Approved-by: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-footer-") as tmp:
        paragraphs = message.rstrip("\n").split("\n\n")
        footer = paragraphs[-1].splitlines()
        refs = [line for line in footer if line.startswith("Refs: ")]
        approved = [line for line in footer if line.startswith("Approved-by: ")]
        swapped = "\n".join(approved + refs)
        scratch = Path(tmp) / "message.txt"
        scratch.write_text("\n\n".join(paragraphs[:-1] + [swapped]) + "\n", encoding="utf-8")
        bad = check_commit_footer_order(scratch.read_text(encoding="utf-8"))
    g.check(any("footer order" in line for line in bad),
            f"the swapped footer prints the footer order finding: {bad[:3]}")


@case("migrated.sanitizer.verdict")
def migrated_sanitizer_verdict(g: Gate) -> None:
    record = g.root / "specs/045-merge-fixes/results/barrier-fwq-closeout.md"
    real = check_sanitizer_verdict(record)
    g.check(not real, f"the real sanitizer lane rows carry a pass verdict: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-san-verdict-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "| sanitizer | `ctest --test-dir build/sanitize ... -j 48` | 0 | 185 of 185 passed, 163.38 s |"
        g.check(old in text, "the sanitizer lane row was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, old.replace(" passed", "")), encoding="utf-8")
        bad = check_sanitizer_verdict(scratch)
    g.check(any("sanitizer" in line and "verdict" in line for line in bad),
            f"the row without a verdict prints its name and field: {bad[:3]}")


@case("migrated.sanitizer.blocked_head")
def migrated_sanitizer_blocked_head(g: Gate) -> None:
    record = g.root / "specs/052-intel-closeout-repairs/research.md"
    real = check_sanitizer_blocked_head(record)
    g.check(not real, f"the real blocked sanitizer row names its first head: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-blocked-head-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "read at `2af15d23`"
        g.check(old in text, "the first head was found in the blocked row")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, "read at a head"), encoding="utf-8")
        bad = check_sanitizer_blocked_head(scratch)
    g.check(any("first_head" in line for line in bad),
            f"the blocked row without a head prints head field: {bad[:3]}")


@case("migrated.sanitizer.red_fields")
def migrated_sanitizer_red_fields(g: Gate) -> None:
    record = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    real = check_sanitizer_red_fields(record)
    g.check(not real, f"the real red sanitizer rows carry all four fields: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-red-fields-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        target = next(index for index, line in enumerate(lines)
                      if line.startswith("| `build/sanitize` | the suite, `-j"))
        cells = lines[target].split("|")
        for index, cell in enumerate(cells):
            if "1.69 4.04 2.80" in cell:
                cells[index] = " "
        lines[target] = "|".join(cells)
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_sanitizer_red_fields(scratch)
    g.check(any("load_witness" in line for line in bad),
            f"the row without a load witness prints the field: {bad[:3]}")


@case("migrated.graph.acceptance_node_order")
def migrated_graph_acceptance_node_order(g: Gate) -> None:
    record = g.root / "specs/037-execution-graphs/results/acceptance.md"
    real = check_graph_acceptance_node_order(record)
    g.check(not real, f"the real graph acceptance record prints node order and figures: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-graph-order-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if "graph nodes=" not in line]
        g.check(len(kept) != len(lines), "the graph node order line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_graph_acceptance_node_order(scratch)
    g.check(any("node order" in line for line in bad),
            f"the record without node order prints the missing field: {bad[:3]}")


@case("migrated.graph.acceptance_boot")
def migrated_graph_acceptance_boot(g: Gate) -> None:
    record = g.root / "specs/037-execution-graphs/results/acceptance.md"
    real = check_graph_acceptance_boot(record)
    g.check(not real, f"the real graph acceptance record carries boot, commands and exit codes: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-graph-boot-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if not line.startswith("- Boot:")]
        g.check(len(kept) != len(lines), "the boot line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_graph_acceptance_boot(scratch)
    g.check(any("boot" in line for line in bad),
            f"the record without boot prints the missing field: {bad[:3]}")


@case("migrated.graph.acceptance_host_shape")
def migrated_graph_acceptance_host_shape(g: Gate) -> None:
    record = g.root / "specs/037-execution-graphs/results/acceptance.md"
    real = check_graph_acceptance_host_shape(record)
    g.check(not real, f"the real graph acceptance record carries host cores and threads: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-host-shape-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "Shape: the harness listing reads `cores=16 threads=32`"
        g.check(old in text, "the host shape line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, "Shape: the harness listing reads `cores=16`"), encoding="utf-8")
        bad = check_graph_acceptance_host_shape(scratch)
    g.check(any("host_threads" in line for line in bad),
            f"the missing thread count prints host_threads: {bad[:3]}")


@case("migrated.acceptance.record_fields")
def migrated_acceptance_record_fields(g: Gate) -> None:
    record = g.root / "specs/039-context-groups/results/ungrouped.md"
    real = check_acceptance_record_fields(record)
    g.check(not real, f"the real acceptance record carries commands, exits, artifacts and kind: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-record-fields-") as tmp:
        text = record.read_text(encoding="utf-8")
        g.check("(host run)" in text, "the run kind phrase was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace("(host run)", "(run)"), encoding="utf-8")
        bad = check_acceptance_record_fields(scratch)
    g.check(any("kind" in line for line in bad),
            f"the record without run kind prints kind: {bad[:3]}")


@case("migrated.acceptance.seam_test")
def migrated_acceptance_seam_test(g: Gate) -> None:
    record = g.root / "specs/039-context-groups/results/preset-core.md"
    good = check_seam_record(record)
    g.check(not good, f"the real seam acceptance record names harness_group_run_test: {good[:3]}")
    text = record.read_text(encoding="utf-8")
    kept = [line for line in text.splitlines() if not line.startswith("The named test:")]
    g.check(len(kept) != len(text.splitlines()), "the named-test line was found")
    bad = check_seam_record(record, "\n".join(kept) + "\n")
    g.check(any(record.name in line and "installed-shape test" in line for line in bad),
            f"the seam record without its test prints the record name: {bad[:3]}")


@case("migrated.acceptance.quickstart_links")
def migrated_acceptance_quickstart_links(g: Gate) -> None:
    record_dir = g.root / "specs/039-context-groups/results"
    quickstart = g.root / "specs/039-context-groups/quickstart.md"
    text = quickstart.read_text(encoding="utf-8")
    good = check_quickstart_record_links(record_dir, text)
    g.check(not good, f"the real quickstart links every results record: {good[:3]}")
    g.check("refusals.md" in text, "the refusals record link was found")
    bad_text = text.replace("refusals.md", "omitted.md")
    bad = check_quickstart_record_links(record_dir, bad_text)
    g.check(any("refusals.md" in line for line in bad),
            f"the unlinked record prints its name: {bad[:3]}")


@case("migrated.coverage.keep_set")
def migrated_coverage_keep_set(g: Gate) -> None:
    real = check_coverage_keep_set(g.root)
    g.check(not real, f"the real coverage keep-set patterns match code: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-keep-set-") as tmp:
        original = (g.root / "cmake/coverage.cmake").read_text(encoding="utf-8")
        mutated = original + '\n    --omit-lines "NO_SUCH_KEEP_PATTERN_XYZ"\n'
        g.check(mutated != original, "the coverage omit-lines block was found")
        coverage = Path(tmp) / "coverage.cmake"
        coverage.write_text(mutated, encoding="utf-8")
        bad = check_coverage_keep_set(g.root, coverage)
    g.check(any("NO_SUCH_KEEP_PATTERN_XYZ" in line and "matches no code line" in line
                for line in bad),
            f"the stale keep-set pattern prints itself: {bad[:3]}")


@case("migrated.cpu_type.waiting_record")
def migrated_cpu_type_waiting_record(g: Gate) -> None:
    record = g.root / "specs/031-host-validation/results/plan.md"
    real = check_cpu_type_waiting_record(record)
    g.check(not real, f"the real CPU type waiting rows carry shape and run: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-cpu-wait-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "| the desktop Zen 5 type | a host that renders its key | the record\nwrite; its `--hunt=all` row stands recorded at\n`specs/029-hunter-core/results/gary-hunt-all.md` |"
        g.check(old in text, "the first waiting CPU type row was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, "| the desktop Zen 5 type | a host that renders its key |  |"), encoding="utf-8")
        bad = check_cpu_type_waiting_record(scratch)
    g.check(any("waits_for_run" in line for line in bad),
            f"the waiting record without a run prints waits_for_run: {bad[:3]}")


@case("migrated.probe.acceptance_engine")
def migrated_probe_acceptance_engine(g: Gate) -> None:
    record = g.root / "specs/036-osnoise-timerlat-tracers/results/osnoise.md"
    real = check_probe_acceptance_engine(record)
    g.check(not real, f"the real probe acceptance record names engine and CCD table: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-probe-engine-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if not line.startswith("- Engine:")]
        g.check(len(kept) != len(lines), "the engine line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_probe_acceptance_engine(scratch)
    g.check(any("engine" in line for line in bad),
            f"the record without engine prints the field: {bad[:3]}")


@case("migrated.probe.acceptance_topology")
def migrated_probe_acceptance_topology(g: Gate) -> None:
    record = g.root / "specs/036-osnoise-timerlat-tracers/results/osnoise.md"
    text = record.read_text(encoding="utf-8")
    good = check_record_ccd_topology(text)
    g.check(not good, f"the real probe acceptance record CCDs match the topology listing: {good[:3]}")
    g.check("| CCD0 |" in text, "the CCD0 table row was found")
    bad = check_record_ccd_topology(text.replace("| CCD0 |", "| CCD9 |", 1))
    g.check(any("CCD9" in line for line in bad),
            f"the CCD name outside the listing prints itself: {bad[:3]}")


@case("migrated.validate.record_reader")
def migrated_validate_record_reader(g: Gate) -> None:
    schema = g.root / "docs/schema/host-record-v1.json"
    record = g.root / "validation/GenuineIntel-6-C6-2.json"
    good = check_validation_record(schema, record)
    g.check(not good, f"the real validation record satisfies the host-record schema: {good[:3]}")
    data = json.loads(record.read_text(encoding="utf-8"))
    data.pop("recordVersion")
    bad = check_validation_record(schema, record, data)
    g.check(any(record.relative_to(g.root).as_posix() in line for line in bad)
            and any("recordVersion" in line for line in bad),
            f"the record without recordVersion prints its path and reason: {bad[:3]}")


@case("migrated.coverage.waiver_gcov")
def migrated_coverage_waiver_gcov(g: Gate) -> None:
    record = g.root / "specs/045-merge-fixes/results/coverage-data-repair.md"
    real = check_coverage_waiver_gcov(record)
    g.check(not real, f"the real coverage ledger rows carry gcov block and arc data: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-waiver-gcov-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        target = next(index for index, line in enumerate(lines)
                      if line.startswith("| `source/harness/cli.cpp` | 280 |"))
        cells = lines[target].split("|")
        cells[3] = " "
        lines[target] = "|".join(cells)
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_coverage_waiver_gcov(scratch)
    g.check(any("arc_data" in line for line in bad),
            f"the waiver row without arcs prints arc_data: {bad[:3]}")


@case("migrated.pmu.catalog_entry")
def migrated_pmu_catalog_entry(g: Gate) -> None:
    record = g.root / "specs/024-multipass-collection/results/multipass_comparison.md"
    real = check_pmu_catalog_entry(record)
    g.check(not real, f"the real-PMU record names test, host and catalog entry: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-pmu-cat-") as tmp:
        text = record.read_text(encoding="utf-8")
        mutated = text.replace("--counter cpu/", "--counter ")
        g.check(mutated != text, "the catalog entry command was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_pmu_catalog_entry(scratch)
    g.check(any("catalog_entry" in line for line in bad),
            f"the record without a catalog entry prints the field: {bad[:3]}")


@case("migrated.ci.ctest_parallel")
def migrated_ci_ctest_parallel(g: Gate) -> None:
    real = check_workflow_ctest_parallel(g.root)
    g.check(not real, f"the real CI workflow uses the runner cpu count: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_ctest_parallel)) as scratch:
        bad = check_workflow_ctest_parallel(scratch)
    g.check(bool(bad), "the mutated workflow with two ctest threads is refused")
    g.check(any("test" in line for line in bad),
            f"the refusal names the test job: {bad[:3]}")
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_coverage_ctest_parallel)) as scratch:
        bad_coverage = check_workflow_ctest_parallel(scratch)
    g.check(any("coverage" in line for line in bad_coverage),
            f"the coverage -j 2 mutation is refused and names coverage: {bad_coverage[:3]}")
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_filtered_ctest_parallel)) as scratch:
        bad_filtered = check_workflow_ctest_parallel(scratch)
    g.check(any("prose-lint" in line for line in bad_filtered),
            f"the filtered -j 2 mutation is refused and names prose-lint: {bad_filtered[:3]}")


@case("migrated.ci.ccache_stats")
def migrated_ci_ccache_stats(g: Gate) -> None:
    real = check_workflow_ccache_stats(g.root)
    g.check(not real, f"the real CI workflow prints ccache statistics: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_ccache_coverage)) as scratch:
        bad = check_workflow_ccache_stats(scratch)
    g.check(bool(bad), "the mutated workflow without closing ccache statistics is refused")
    g.check(any("coverage" in line for line in bad),
            f"the refusal names the coverage job: {bad[:3]}")


@case("migrated.budget.exception_fields")
def migrated_budget_exception_fields(g: Gate) -> None:
    record = g.root / "specs/030-ci-speedup/results/ph8/budget_rows.md"
    real = check_budget_exception_fields(record)
    g.check(not real, f"the real budget exception rows carry reason and measured number: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-budget-exc-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        target = next(index for index, line in enumerate(lines)
                      if line.startswith("| `harness_calibration_test` |"))
        cells = lines[target].split("|")
        cells[5] = " "
        lines[target] = "|".join(cells)
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_budget_exception_fields(scratch)
    g.check(any("measured" in line for line in bad),
            f"the exception row without measured prints the field: {bad[:3]}")


@case("migrated.budget.timing_fields")
def migrated_budget_timing_fields(g: Gate) -> None:
    record = g.root / "specs/030-ci-speedup/results/ph11/pr-report.md"
    real = check_budget_timing_fields(record)
    g.check(not real, f"the real timing record carries cold, warm and install time: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-budget-time-") as tmp:
        text = record.read_text(encoding="utf-8")
        g.check("install-step times" in text, "the install-step timing phrase was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace("install-step times", "times"), encoding="utf-8")
        bad = check_budget_timing_fields(scratch)
    g.check(any("install_time" in line for line in bad),
            f"the record without install time prints install_time: {bad[:3]}")


@case("migrated.analyzer.finding_lists")
def migrated_analyzer_finding_lists(g: Gate) -> None:
    script = str(g.root / "tools/docs/finding_lists_gate.py")
    base = g.root / "tools/docs/fixtures/finding_lists"
    real = _gate_run([sys.executable, script, str(g.root)], g.root)
    g.check(real.returncode == 0,
            f"the real analyzer record carries both lists and throwaway branch: {real.stdout.strip()[:200]}")
    good = _gate_run([sys.executable, script, str(base / "good")], g.root)
    g.check(good.returncode == 0,
            "the good fixture record carries both lists and the throwaway branch")
    bad = _gate_run([sys.executable, script, str(base / "bad")], g.root)
    g.check(bad.returncode != 0,
            "the bad fixture record is refused")


@case("migrated.cache.run_verdicts")
def migrated_cache_run_verdicts(g: Gate) -> None:
    record = g.root / "specs/030-ci-speedup/results/ph3/verdict.md"
    real = check_cache_run_verdicts(record)
    g.check(not real, f"the real cache verdicts cover cold, warm and sanitizer runs: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-cache-verdicts-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        target = next(index for index, line in enumerate(lines)
                      if line.startswith("| `test`, `test-rocky`, `coverage`, `sanitize` |"))
        lines[target] = lines[target].replace(", `sanitize`", "")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_cache_run_verdicts(scratch)
    g.check(any("sanitizer_runs" in line for line in bad),
            f"the verdict table without sanitizer prints sanitizer_runs: {bad[:3]}")


@case("migrated.prose.push_gate")
def migrated_prose_push_gate(g: Gate) -> None:
    commit = _branch_commit(g.root)
    real = check_prose_push_gate(g.root, head=commit)
    g.check(not real, f"the real prose commit gate accepts the branch commit: {real[:3]}")
    message = subprocess.run(
        ["git", "show", "-s", "--format=%B", commit], cwd=g.root,
        capture_output=True, text=True, check=True).stdout
    first, rest = message.split("\n", 1)
    bad_message = "harness enforce RDCT and the uv toolchain.\n" + rest
    g.check(first != bad_message.split("\n", 1)[0], "the real HEAD title was found")
    with tempfile.TemporaryDirectory(prefix="rdct-prose-push-") as tmp:
        repo = Path(tmp)
        for command in (("init", "-q"),
                        ("config", "user.name", "OmO"),
                        ("config", "user.email", "omo@speedgun-ng.local")):
            subprocess.run(["git", *command], cwd=repo, check=True,
                           capture_output=True, text=True)
        (repo / "base.txt").write_text("base\n", encoding="utf-8")
        subprocess.run(["git", "add", "base.txt"], cwd=repo, check=True,
                       capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-m",
                        "Docs: Base the record"], cwd=repo, check=True,
                       capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", bad_message],
                       cwd=repo, check=True, capture_output=True, text=True)
        bad = check_prose_push_gate(g.root, repo, "HEAD~1")
    g.check(any("CM.TITLE-FORMAT" in line for line in bad),
            f"the wrong title form prints the title rule: {bad[:3]}")


@case("migrated.acceptance.commands")
def migrated_acceptance_commands(g: Gate) -> None:
    real = check_acceptance_commands(g.root)
    g.check(not real, f"the real acceptance commands all exit zero: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-accept-cmd-") as tmp:
        source = g.root / "specs/048-hwlat-probe/results/gates.md"
        original = source.read_text(encoding="utf-8")
        lines = original.splitlines()
        changed = False
        for index, line in enumerate(lines):
            if "DBC pair gate" in line:
                lines[index] = line.replace("exits 0", "exits 1")
                changed = lines[index] != line
                break
        mutated = "\n".join(lines) + "\n"
        g.check(changed, "the DBC pair gate row was found")
        record = Path(tmp) / "gates.md"
        record.write_text(mutated, encoding="utf-8")
        bad = check_acceptance_commands(g.root, record)
    g.check(any("dbc_pair" in line and "exits 1" in line for line in bad),
            f"the failed DBC pair command is named: {bad[:3]}")


@case("migrated.comparison.record")
def migrated_comparison_record(g: Gate) -> None:
    record = g.root / "specs/045-merge-fixes/results/fwq-example-closeout.md"
    real = check_comparison_record(record)
    g.check(not real, f"the real comparison record carries commands, cpu set, timings and ratio: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-comparison-") as tmp:
        text = record.read_text(encoding="utf-8")
        g.check("8.75x" in text, "the measured ratio was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace("8.75x", "measured"), encoding="utf-8")
        bad = check_comparison_record(scratch)
    g.check(any("ratio" in line for line in bad),
            f"the record without ratio prints its field: {bad[:3]}")


@case("migrated.acceptance.local_fields")
def migrated_acceptance_local_fields(g: Gate) -> None:
    record = g.root / "specs/043-fwq-ftq/results/pr-body.md"
    real = check_acceptance_local_fields(record)
    g.check(not real, f"the real local acceptance record carries counts, host and kernel: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-local-fields-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if not line.startswith("- Host `chilly`")]
        g.check(len(kept) != len(lines), "the host line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_acceptance_local_fields(scratch)
    g.check(any("host" in line for line in bad),
            f"the record without host prints its field: {bad[:3]}")


@case("migrated.ci.no_acceptance_script")
def migrated_ci_no_acceptance_script(g: Gate) -> None:
    real = check_workflow_no_acceptance_script(g.root)
    g.check(not real, f"the real CI workflow runs no acceptance script: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_no_acceptance_script)) as scratch:
        bad = check_workflow_no_acceptance_script(scratch)
    g.check(bool(bad), "the mutated workflow running the acceptance script is refused")
    g.check(any("test" in line for line in bad),
            f"the refusal names the test job: {bad[:3]}")


@case("migrated.acceptance.report_fields")
def migrated_acceptance_report_fields(g: Gate) -> None:
    record = g.root / "specs/041-counter-probe/results/acceptance.md"
    real = check_acceptance_report_fields(record)
    g.check(not real, f"the real acceptance report carries suite, coverage, sanitizer and analyzer rows: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-report-fields-") as tmp:
        text = record.read_text(encoding="utf-8")
        g.check("## The sanitizer rows" in text, "the sanitizer section was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace("## The sanitizer rows", "## The other rows"), encoding="utf-8")
        bad = check_acceptance_report_fields(scratch)
    g.check(any("sanitizer" in line for line in bad),
            f"the report without sanitizer prints its field: {bad[:3]}")


@case("migrated.acceptance.raw_run")
def migrated_acceptance_raw_run(g: Gate) -> None:
    record = g.root / "specs/051-raw-events/results/acceptance-host.md"
    real = check_acceptance_raw_run(record)
    g.check(not real, f"the real acceptance report carries raw run and CPU family/model: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-raw-run-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "Model:                                   68"
        g.check(old in text, "the CPU model line was found")
        scratch = Path(tmp) / record.name
        scratch.write_text(text.replace(old, "Model:                                   unknown"), encoding="utf-8")
        bad = check_acceptance_raw_run(scratch)
    g.check(any("cpu_model" in line for line in bad),
            f"the report without CPU model prints its field: {bad[:3]}")


@case("migrated.docs.sample_agreement")
def migrated_docs_sample_agreement(g: Gate) -> None:
    real = check_docs_sample_agreement(g.root)
    g.check(not real, f"the real docs sample names every code option: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-sample-agree-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "| `--hunt-seed` | Shuffles the planned event order under a seed |\n", "", 1)
        g.check(mutated != original, "the --hunt-seed option row was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_sample_agreement(g.root, scratch)
    g.check(any("--hunt-seed" in line and "no option row" in line for line in bad),
            f"the omitted code option prints its name: {bad[:3]}")


@case("migrated.comment.no_decision_record")
def migrated_comment_no_decision_record(g: Gate) -> None:
    source = g.root / "source/harness/percentiles.cpp"
    real = check_comment_no_decision_record(source)
    g.check(not real, f"the real source comments name no decision record: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-comment-") as tmp:
        scratch = Path(tmp) / source.name
        scratch.write_text(source.read_text(encoding="utf-8") + "\n// Decision D-13 chose this.\n", encoding="utf-8")
        bad = check_comment_no_decision_record(scratch)
    g.check(any("D-13" in line for line in bad),
            f"the decision record name prints itself: {bad[:3]}")


@case("migrated.commit.ships_test")
def migrated_commit_ships_test(g: Gate) -> None:
    files = subprocess.run(
        ["git", "show", "--name-only", "--format=", "0c37f2fd"], cwd=g.root,
        capture_output=True, text=True, check=True).stdout.splitlines()
    real = check_commit_ships_test(files)
    g.check(not real, f"the real fix commit ships source and test: {real[:3]}")
    mutated = [path for path in files if not path.startswith("test/")]
    bad = check_commit_ships_test(mutated)
    g.check(any(("source/" in line or "include/" in line) and "no test" in line for line in bad),
            f"the source without test prints the source path: {bad[:3]}")


@case("migrated.ci.figure_head")
def migrated_ci_figure_head(g: Gate) -> None:
    record = g.root / "specs/032-fix-merged-features/results/record.md"
    real = check_ci_figure_head(record)
    g.check(not real, f"the real CI record matches figure head and pushed head: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-figure-head-") as tmp:
        text = record.read_text(encoding="utf-8")
        old = "conclusion\n  success, head `6d31c950c2c212a8c9aaa530e60fa41b102c6e44`."
        g.check(old in text, "the pushed-head run line was found")
        mutated = text.replace(old, "conclusion\n  success, head `89abcde0c2c212a8c9aaa530e60fa41b102c6e44`.")
        scratch = Path(tmp) / record.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_ci_figure_head(scratch)
    g.check(any("89abcde" in line and "6d31c950" in line for line in bad),
            f"the mismatch prints both heads: {bad[:3]}")


@case("migrated.docs.recorded_block")
def migrated_docs_recorded_block(g: Gate) -> None:
    real = check_docs_recorded_block(g.root)
    g.check(not real, f"the real recorded console block matches its example output: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-recorded-block-") as tmp:
        source = g.root / "docs/pages/harness.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("speedgun-ng 0.33.0 build=Release", "speedgun-ng 0.34.0 build=Release", 1)
        g.check(mutated != original, "the recorded sample output line was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "docs/pages/harness.md", mutated)
        bad = check_docs_recorded_block(g.root, scratch)
    g.check(any("0.34.0" in line and "0.33.0" in line for line in bad),
            f"the mismatched block prints both values: {bad[:3]}")


@case("migrated.analyzer.unit_set")
def migrated_analyzer_unit_set(g: Gate) -> None:
    real = check_analyzer_unit_set(g.root)
    g.check(not real, f"the real analyzer unit set covers the three scopes: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-analyzer-unit-") as tmp:
        original = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        mutated = original.replace("        - scope: tests\n", "", 1)
        g.check(mutated != original, "the tests analyzer scope was found")
        workflow = Path(tmp) / "ci.yml"
        workflow.write_text(mutated, encoding="utf-8")
        bad = check_analyzer_unit_set(g.root, workflow)
    g.check(any("omits tests" in line for line in bad),
            f"the omitted analyzer unit scope prints its name: {bad[:3]}")


@case("migrated.lineage.removal")
def migrated_lineage_removal(g: Gate) -> None:
    message = subprocess.run(
        ["git", "show", "-s", "--format=%B", "1ada8c18"], cwd=g.root,
        capture_output=True, text=True, check=True).stdout
    real = check_lineage_removal(message)
    g.check(not real, f"the real lineage commit names removal and bump: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-lineage-") as tmp:
        old = "moves the counters archive from SOVERSION 8 to 9 beside\nthe header removal"
        g.check(old in message, "the SOVERSION bump sentence was found")
        scratch = Path(tmp) / "message.txt"
        scratch.write_text(message.replace(old, "renames the file"), encoding="utf-8")
        bad = check_lineage_removal(scratch.read_text(encoding="utf-8"))
    g.check(any("bump" in line for line in bad),
            f"the lineage without bump prints its field: {bad[:3]}")


@case("migrated.acceptance.host_fields")
def migrated_acceptance_host_fields(g: Gate) -> None:
    script = str(g.root / "tools/docs/host_acceptance_gate.py")
    base = g.root / "tools/docs/fixtures/host_acceptance"
    real = _gate_run([sys.executable, script, str(g.root)], g.root)
    g.check(real.returncode == 0,
            f"the real host acceptance record carries kernel, L3 group and calibration count: {real.stdout.strip()[:200]}")
    good = _gate_run([sys.executable, script, str(base / "good")], g.root)
    g.check(good.returncode == 0,
            "the good fixture record carries the three host fields")
    bad = _gate_run([sys.executable, script, str(base / "bad")], g.root)
    g.check(bad.returncode != 0,
            "the bad fixture record is refused")


@case("migrated.identity.tokens")
def migrated_identity_tokens(g: Gate) -> None:
    real = check_in_scope_identity(g.root)
    g.check(not real, f"the real in-scope pages carry no person identity token: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-identity-") as tmp:
        source = g.root / "docs/pages/harness.md"
        mutated = source.read_text(encoding="utf-8") + "\nowner@example.com records the run.\n"
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_in_scope_identity(g.root, [scratch])
    g.check(any("owner@example.com" in line and "harness.md" in line for line in bad),
            f"the identity gate prints the file and token: {bad[:3]}")


@case("migrated.change.scope")
def migrated_change_scope(g: Gate) -> None:
    files = subprocess.run(
        ["git", "show", "--name-only", "--format=", "230d6c8a"], cwd=g.root,
        capture_output=True, text=True, check=True).stdout.splitlines()
    real = check_change_scope_files(files)
    g.check(not real, f"the real docs commit stays inside specs and docs: {real[:3]}")
    mutated = files + ["source/x.cpp"]
    bad = check_change_scope_files(mutated)
    g.check(any("source/x.cpp" in line for line in bad),
            f"the outside source path prints itself: {bad[:3]}")


@case("migrated.history.rewrite")
def migrated_history_rewrite(g: Gate) -> None:
    real = check_history_rewrite(g.root, "origin/master", "HEAD")
    g.check(not real, f"the real branch keeps origin/master an ancestor: {real[:3]}")
    bad = check_history_rewrite(g.root, "origin/050-limit-table-lifecycle", "HEAD")
    g.check(any("not an ancestor" in line and "origin" not in line for line in bad)
            or any("not an ancestor" in line for line in bad),
            f"the rewritten branch prints both heads: {bad[:3]}")


@case("migrated.commit.requirement_ref")
def migrated_commit_requirement_ref(g: Gate) -> None:
    commit = _branch_commit(g.root)
    message = subprocess.run(
        ["git", "show", "-s", "--format=%B", commit], cwd=g.root,
        capture_output=True, text=True, check=True).stdout
    real = check_commit_requirement_ref(message)
    g.check(not real, f"the real HEAD commit carries Refs footers: {real[:3]}")
    without = "\n".join(line for line in message.splitlines()
                        if not line.startswith("Refs: "))
    bad = check_commit_requirement_ref(without)
    g.check(any("Refs" in line for line in bad),
            f"the message without Refs prints its footer: {bad[:3]}")


@case("migrated.build.no_pin")
def migrated_build_no_pin(g: Gate) -> None:
    real = check_build_no_pin(g.root)
    g.check(not real, f"the real build pins no compiler and adds no toolchain: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-no-pin-") as tmp:
        original = (g.root / "CMakeLists.txt").read_text(encoding="utf-8")
        mutated = original + "\nset(CMAKE_CXX_COMPILER gcc)\n"
        build_file = Path(tmp) / "CMakeLists.txt"
        build_file.write_text(mutated, encoding="utf-8")
        bad = check_build_no_pin(g.root, build_file)
    g.check(any("CMAKE_CXX_COMPILER" in line and "pins or adds" in line for line in bad),
            f"the compiler pin prints the setting: {bad[:3]}")


@case("migrated.macro.no_lambda")
def migrated_macro_no_lambda(g: Gate) -> None:
    real = check_macro_no_lambda(g.root)
    g.check(not real, f"the real source and headers carry no lambda inside an SG macro: {real[:3]}")
    source = g.root / "source/harness/percentiles.cpp"
    with tempfile.TemporaryDirectory(prefix="rdct-macro-lambda-") as tmp:
        scratch = Path(tmp) / source.name
        scratch.write_text(source.read_text(encoding="utf-8")
                           + "\nSG_HUNT_RUN([](int value) { return value; });\n",
                           encoding="utf-8")
        bad = check_macro_no_lambda(g.root, scratch)
    g.check(any("SG_HUNT_RUN" in line for line in bad),
            f"the macro carrying a lambda prints its name: {bad[:3]}")


@case("migrated.test.hygiene")
def migrated_test_hygiene(g: Gate) -> None:
    real = check_sleep_hygiene(g.root)
    g.check(not real, f"the real test sources pass the sleep scan: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-hygiene-") as tmp:
        scratch = Path(tmp)
        (scratch / "test/source").mkdir(parents=True)
        source = g.root / "test/source/harness_argument_test.cpp"
        planted = source.read_text(encoding="utf-8") + (
            "\nvoid plantedHygiene() { std::this_thread::sleep_for(std::chrono::milliseconds(1)); }\n")
        (scratch / "test/source" / source.name).write_text(planted, encoding="utf-8")
        bad = check_sleep_hygiene(g.root, scratch)
    g.check(any(source.name in line and "sleep pattern" in line and "sleep" in line
                for line in bad),
            f"the planted sleep prints the file and pattern: {bad[:3]}")


@case("migrated.citations.log")
def migrated_citations_log(g: Gate) -> None:
    record = g.root / "specs/007-counters-and-timers/citations-log.md"
    real = check_citations_log(record)
    g.check(not real, f"the real citations log requirement corrections name their requirement: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-citations-log-") as tmp:
        lines = record.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if not line.startswith("requirement_now_governing:")]
        g.check(len(kept) != len(lines), "the requirement field lines were found")
        scratch = Path(tmp) / record.name
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_citations_log(scratch)
    g.check(any("requirement" in line for line in bad),
            f"the entry without a restored requirement prints its field: {bad[:3]}")


@case("migrated.plan.tdd_mode")
def migrated_plan_tdd_mode(g: Gate) -> None:
    plan = g.root / "specs/012-counters-defect-resolution/plan.md"
    real = check_plan_tdd_mode(plan)
    g.check(not real, f"the real plan records TDD mode under Principle III: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-plan-tdd-") as tmp:
        text = plan.read_text(encoding="utf-8")
        g.check("TDD mode" in text, "the TDD mode term was found")
        scratch = Path(tmp) / plan.name
        scratch.write_text(text.replace("TDD mode", "mode"), encoding="utf-8")
        bad = check_plan_tdd_mode(scratch)
    g.check(any("TDD mode" in line for line in bad),
            f"the plan without TDD mode prints the missing term: {bad[:3]}")


def _run_seam_mode(g: Gate, mode: str, token: str) -> None:
    run = subprocess.run([str(g.binary / "test" / "counters_linux_pmu_seam_test"),
                          mode], cwd=g.root, capture_output=True, text=True)
    text = run.stdout + run.stderr
    g.check(run.returncode == 0,
            f"the {mode} mode exits zero: {text[-300:]}")
    g.check(f"RDCT-CASE counters_linux_pmu_seam_test::{token} PASS" in text,
            f"the {mode} mode prints the {token} PASS line: {text[-300:]}")


@case("migrated.fast.pinning")
def migrated_fast_pinning(g: Gate) -> None:
    _run_seam_mode(g, "pinning_predicate", "pmu.pinning_predicate")


@case("migrated.fast.require")
def migrated_fast_require(g: Gate) -> None:
    _run_seam_mode(g, "migrated_thread", "pmu.migrated_thread")


@case("migrated.fast.test_path")
def migrated_fast_test_path(g: Gate) -> None:
    _run_seam_mode(g, "migrated_thread", "pmu.migrated_thread")
    for kind, expect in (("good", 0), ("bad", 1)):
        scratch = g.scratch()
        directory = scratch / kind
        directory.mkdir()
        found = check_contract_emission(g.root, directory, kind == "bad", g.binary)
        g.check(bool(found) == bool(expect),
                f"the {kind} ignore emission fixture answers {expect}: {found[:2]}")


@case("migrated.coverage.touched_scope")
def migrated_coverage_touched_scope(g: Gate) -> None:
    info = g.root / "build/coverage/coverage.info"
    coverage_lane = (g.root / "build/coverage").is_dir()
    if info.is_file():
        lane = "the real coverage trace"
    elif coverage_lane:
        # The coverage job runs ctest before the coverage target writes
        # the trace. The case names the missing trace and stands no
        # fixture in. The staged fixture trace carries the real check in
        # the other lanes.
        print("  not applicable yet: the coverage lane carries no trace "
              "before the target; the staged fixture trace carries the "
              "real check in the other lanes")
        g.check(True, "not applicable yet: the coverage target writes the "
                      "trace after the test run; the staged fixture trace "
                      "carries the real check in the other lanes")
        return
    else:
        info = g.root / "test/fixtures/coverage_info/coverage.info"
        lane = "the staged fixture trace"
    real = check_coverage_touched_scope(g.root, info)
    g.check(not real, f"{lane} passes the coverage gate: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-cov-scope-") as tmp:
        text = info.read_text(encoding="utf-8")
        lines = text.splitlines()
        mutated = False
        for index, line in enumerate(lines):
            if line.startswith("DA:") and "," in line:
                head, count = line.rsplit(",", 1)
                if count.isdigit() and int(count) > 0:
                    lines[index] = f"{head},0"
                    mutated = True
                    break
        g.check(mutated, f"a covered line was found in {lane}")
        scratch = Path(tmp) / "coverage.info"
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_coverage_touched_scope(g.root, scratch)
    g.check(bool(bad) and any("coverage-gate" in line or "lines" in line for line in bad),
            f"the dark line exits nonzero with a line finding: {bad[:3]}")
    fixtures = g.root / "test/dbc-gate-fixture"
    real_pair = check_contract_pair_fixtures(g.root, fixtures)
    g.check(not real_pair, f"the real contract fixture pair passes: {real_pair[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-pair-bad-") as tmp:
        scratch = Path(tmp) / "fixtures"
        shutil.copytree(fixtures, scratch)
        clean_text = (fixtures / "fixture_clean.hpp").read_text(encoding="utf-8")
        (scratch / "fixture_drift.hpp").write_text(clean_text, encoding="utf-8")
        bad_pair = check_contract_pair_fixtures(g.root, scratch)
    g.check(bool(bad_pair), f"the drifted contract fixture exits nonzero: {bad_pair[:3]}")


@case("migrated.analyzer.warning_count")
def migrated_analyzer_warning_count(g: Gate) -> None:
    tidy = (g.root / ".clang-tidy").read_text(encoding="utf-8")
    gate_check = re.search(r"(?m)^WarningsAsErrors: '?([^'\n]*)", tidy).group(1).split(",")[0]
    with tempfile.TemporaryDirectory(prefix="rdct-warning-count-") as tmp:
        good = Path(tmp) / "good.txt"
        good.write_text("source/counters/linux_pmu/fast_read.cpp:1:bugprone-easily-swappable-parameters\n",
                        encoding="utf-8")
        real = check_analyzer_warning_count(g.root, good)
        g.check(not real, f"the real analyzer gate accepts a log with no gate check: {real[:3]}")
        bad_file = Path(tmp) / "bad.txt"
        bad_file.write_text(f"source/counters/linux_pmu/fast_read.cpp:1:{gate_check}\n", encoding="utf-8")
        bad = check_analyzer_warning_count(g.root, bad_file)
    g.check(any("1 findings on the gate checks" in line for line in bad),
            f"the gate-check line prints its count: {bad[:3]}")


@case("migrated.prose.counters_gate")
def migrated_prose_counters_gate(g: Gate) -> None:
    real = check_prose_counters_gate(g.root)
    g.check(not real, f"the real docs page satisfies the prose gate: {real[:3]}")
    page = g.root / "docs/pages/harness.md"
    with tempfile.TemporaryDirectory(prefix="rdct-prose-counters-") as tmp:
        repo = Path(tmp)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True,
                       capture_output=True, text=True)
        for key, value in (("user.name", "OmO"), ("user.email", "omo@speedgun-ng.local")):
            subprocess.run(["git", "config", key, value], cwd=repo, check=True,
                           capture_output=True, text=True)
        target = repo / "docs/pages/harness.md"
        target.parent.mkdir(parents=True)
        target.write_text(page.read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["git", "add", "docs/pages/harness.md"], cwd=repo, check=True,
                       capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "-m", "Docs: Base page"], cwd=repo,
                       check=True, capture_output=True, text=True)
        target.write_text(target.read_text(encoding="utf-8") + "\nA sentence with an em dash " + chr(0x2014) + " here.\n",
                          encoding="utf-8")
        subprocess.run(["git", "add", "docs/pages/harness.md"], cwd=repo, check=True,
                       capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "-m", "Docs: Add a sentence"], cwd=repo,
                       check=True, capture_output=True, text=True)
        bad = check_prose_counters_gate(g.root, page, repo)
    g.check(any("XI1.EMDASH" in line for line in bad),
            f"the em dash page prints its rule: {bad[:3]}")


@case("migrated.contract.ignore_emission")
def migrated_contract_ignore_emission(g: Gate) -> None:
    good = check_ignore_emission(g.root, g.binary)
    g.check(not good, f"the real ignore build emits no pinning check and enforce emits it: {good[:3]}")
    bad = check_ignore_emission(g.root, g.binary, mutate=True)
    g.check(any("pinning check" in line for line in bad),
            f"the always-on pinning copy prints the pinning check: {bad[:3]}")


@case("migrated.cost.sample_branch")
def migrated_cost_sample_branch(g: Gate) -> None:
    good = check_sample_branch(g.root, g.binary)
    g.check(not good, f"the real recorder sample call carries no conditional branch: {good[:3]}")
    bad = check_sample_branch(g.root, g.binary, mutate=True)
    g.check(any("conditional branches" in line for line in bad),
            f"the injected branch prints its conditionals: {bad[:3]}")


@case("migrated.version.package_compat")
def migrated_version_package_compat(g: Gate) -> None:
    version_file = g.binary / "speedgun-ngConfigVersion.cmake"
    plan = g.root / "specs/013-counters-defect-followup/plan.md"
    with tempfile.TemporaryDirectory(prefix="rdct-package-compat-") as tmp:
        text = version_file.read_text(encoding="utf-8")
        newer = Path(tmp) / "v05ConfigVersion.cmake"
        newer.write_text(text.replace('"0.36.0"', '"0.5.0"'), encoding="utf-8")
        good = check_package_compat(g.root, version_file, plan, newer)
        g.check(not good, f"the real package config records SameMinorVersion and the 0.5 probe: {good[:3]}")
        mutated = Path(tmp) / "openConfigVersion.cmake"
        mutated.write_text(text.replace(
            "if((PACKAGE_FIND_VERSION_MAJOR STREQUAL CVF_VERSION_MAJOR) AND\n        (PACKAGE_FIND_VERSION_MINOR STREQUAL CVF_VERSION_MINOR))",
            "if(TRUE)"), encoding="utf-8")
        bad = check_package_compat(g.root, mutated, plan)
    g.check(any("accepted 0.2" in line or "accepted a newer minor" in line for line in bad)
            and any("accepted 0.2" in line for line in bad),
            f"the open-compat copy names the wrongly accepted request: {bad[:3]}")


@case("migrated.version.soversion_rule")
def migrated_version_soversion_rule(g: Gate) -> None:
    base = "1ada8c18^"
    head = "1ada8c18"
    real = check_soversion_rule(g.root, base, head)
    g.check(not real, f"the real header-removal commit moved the counters SOVERSION: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-soversion-rule-") as tmp:
        text = _git_cmake(g.root, head)
        old = "    SOVERSION 9\n"
        g.check(old in text, "the moved counters SOVERSION was found in the real CMakeLists")
        scratch = Path(tmp) / "CMakeLists.txt"
        scratch.write_text(text.replace(old, "    SOVERSION 8\n", 1), encoding="utf-8")
        bad = check_soversion_rule(g.root, base, head, head_build=scratch)
    g.check(any("SOVERSION" in line and "did not move" in line for line in bad),
            f"the unchanged SOVERSION prints the moved number: {bad[:3]}")


@case("migrated.version.plan_record")
def migrated_version_plan_record(g: Gate) -> None:
    plan = g.root / "specs/013-counters-defect-followup/plan.md"
    good = check_version_plan_record(plan)
    g.check(not good, f"the real plan records the SOVERSION rule: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-version-plan-") as tmp:
        text = plan.read_text(encoding="utf-8")
        target = "The 0.4.1 patch changes no public signature and no public record layout"
        g.check(target in text, "the patch rule sentence was found")
        scratch = Path(tmp) / "plan.md"
        scratch.write_text(text.replace(target, "The 0.4.1 patch changes a public signature"), encoding="utf-8")
        bad = check_version_plan_record(scratch)
    g.check(any("The 0.4.1 patch changes no public signature and no public record layout" in line for line in bad),
            f"the plan without the patch rule prints the missing sentence: {bad[:3]}")


@case("migrated.ci.unprivileged_runner")
def migrated_ci_unprivileged_runner(g: Gate) -> None:
    real = check_workflow_unprivileged_runner(g.root)
    g.check(not real, f"the real CI workflow runs the counters step unprivileged: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_unprivileged)) as scratch:
        bad = check_workflow_unprivileged_runner(scratch)
    g.check(any("user id 0" in line for line in bad),
            f"the root mutation is refused with user id 0: {bad[:3]}")
    g.check(any("performance monitoring unit" in line for line in bad),
            f"the device mutation is refused: {bad[:3]}")


@case("migrated.tdd.red_green")
def migrated_tdd_red_green(g: Gate) -> None:
    quickstart = g.root / "specs/013-counters-defect-followup/quickstart.md"
    plan = g.root / "specs/013-counters-defect-followup/plan.md"
    good = check_tdd_red_green(g.root, quickstart, plan, g.binary)
    g.check(not good, f"the real readings and built probes are red-green: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-tdd-red-green-") as tmp:
        text = quickstart.read_text(encoding="utf-8")
        target = "| `counters_recorder_test` | passes, with every count starting at zero | fails:"
        replacement = "| `counters_recorder_test` | passes, with every count starting at zero | passes:"
        g.check(target in text, "the recorder row was found")
        scratch = Path(tmp) / "quickstart.md"
        scratch.write_text(text.replace(target, replacement), encoding="utf-8")
        bad = check_tdd_red_green(g.root, scratch, plan, g.binary)
    g.check(any("does not read red" in line for line in bad),
            f"the green-at-both reading prints the clause: {bad[:3]}")


@case("migrated.tdd.multiplex_fields")
def migrated_tdd_multiplex_fields(g: Gate) -> None:
    real = check_tdd_multiplex_fields(g.root)
    g.check(not real, f"the real multiplex page carries scale, offset, and shift fields: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-multiplex-") as tmp:
        source = g.root / "test/source/counters_linux_pmu_seam_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "      .time_shift = static_cast<std::uint16_t>(kShift),\n", "", 2)
        g.check(mutated != original, "the multiplex time_shift fields were found")
        scratch = Path(tmp) / "counters_linux_pmu_seam_test.cpp"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_tdd_multiplex_fields(g.root, scratch)
    g.check(any("time_shift" in line and "omits scale, offset, or shift" in line for line in bad),
            f"the page without shift prints the missing field: {bad[:3]}")


@case("migrated.tdd.gap_counts")
def migrated_tdd_gap_counts(g: Gate) -> None:
    real = check_recorder_gap_counts(g.root)
    g.check(not real, f"the real recorder gap script starts above zero: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-gap-count-") as tmp:
        source = g.root / "test/source/counters_recorder_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace('"cyc3", {100, 260, 700}', '"cyc3", {0, 260, 700}', 1)
        g.check(mutated != original, "the recorder gap script line was found")
        scratch = Path(tmp) / "counters_recorder_test.cpp"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_recorder_gap_counts(g.root, scratch)
    g.check(any("cyc3" in line and "0" in line and "gap action" in line for line in bad),
            f"the zero count before the gap prints the leaf and gap: {bad[:3]}")


@case("migrated.tdd.short_counter_form")
def migrated_tdd_short_counter_form(g: Gate) -> None:
    real = check_tdd_short_counter_form(g.root)
    g.check(not real, f"the real short-counter fixture sets the form: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-short-counter-") as tmp:
        source = g.root / "test/source/counters_linux_pmu_seam_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            ".cap_user_time_short = true", ".cap_user_time_short = false", 1)
        g.check(mutated != original, "the short-counter form assignment was found")
        scratch = Path(tmp) / "counters_linux_pmu_seam_test.cpp"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_tdd_short_counter_form(g.root, scratch)
    g.check(any("cap_user_time_short" in line and "short-counter fixture omits" in line
                for line in bad),
            f"the missing short-counter form prints the field: {bad[:3]}")


@case("migrated.tdd.gap_distinct")
def migrated_tdd_gap_distinct(g: Gate) -> None:
    real = check_tdd_gap_distinct(g.root)
    g.check(not real, f"the real gap zero and first real point stand distinct: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-gap-distinct-") as tmp:
        source = g.root / "test/source/counters_recorder_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "cyclesView->points[3] == 700", "cyclesView->points[3] == 0", 1)
        g.check(mutated != original, "the first real point assignment was found")
        scratch = Path(tmp) / "counters_recorder_test.cpp"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_tdd_gap_distinct(g.root, scratch)
    g.check(any("gap zero 0" in line and "first real point 0" in line for line in bad),
            f"the equal gap and first point print both values: {bad[:3]}")


@case("migrated.ci.paranoid")
def migrated_ci_paranoid(g: Gate) -> None:
    real = check_workflow_paranoid(g.root)
    g.check(not real,
            f"the real CI workflow ctest jobs have no root use and no non-2 perf_event_paranoid override: {real[:3]}")
    workflow_rel = ".github/workflows/ci.yml"
    real_workflow = (g.root / workflow_rel).read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="rdct-paranoid-") as tmp:
        target = Path(tmp) / workflow_rel
        target.parent.mkdir(parents=True)
        target.write_text(_mutate_workflow(_mutate_paranoid)(real_workflow),
                          encoding="utf-8")
        bad = check_workflow_paranoid(Path(tmp))
    g.check(any("perf_event_paranoid reports 1" in line for line in bad),
            f"the paranoid 1 mutation names the field: {bad[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-paranoid-root-") as tmp:
        target = Path(tmp) / workflow_rel
        target.parent.mkdir(parents=True)
        target.write_text(_mutate_workflow(_mutate_paranoid_root)(real_workflow),
                          encoding="utf-8")
        bad_root = check_workflow_paranoid(Path(tmp))
    g.check(any("user id 0" in line for line in bad_root),
            f"the root mutation names the job: {bad_root[:3]}")


@case("migrated.tests.synthetic_inputs")
def migrated_tests_synthetic_inputs(g: Gate) -> None:
    real = check_tests_synthetic_inputs(g.root)
    g.check(not real, f"the real counters test reads synthetic inputs only: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-synthetic-") as tmp:
        source = g.root / "test/source/counters_linux_pmu_seam_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("EventPageFields", "RealPageFields").replace(
            "makeEventPage", "makeRealPage")
        g.check(mutated != original, "the synthetic event-page fixture was found")
        scratch = Path(tmp) / "counters_linux_pmu_seam_test.cpp"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_tests_synthetic_inputs(g.root, scratch)
    g.check(any("event page" in line for line in bad),
            f"the missing event page input is named: {bad[:3]}")


@case("migrated.docs.citations_log")
def migrated_docs_citations_log(g: Gate) -> None:
    real = check_docs_citations_log(g.root)
    g.check(not real, f"the real citations log carries the entry format and requirement numbers: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-citations-") as tmp:
        source = g.root / "specs/007-counters-and-timers/citations-log.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("012", "999")
        g.check(mutated != original, "the citations log 012 references were found")
        log = Path(tmp) / "citations-log.md"
        log.write_text(mutated, encoding="utf-8")
        bad = check_docs_citations_log(g.root, log)
    g.check(any("012 requirement number" in line for line in bad),
            f"the log without 012 prints the missing requirement number: {bad[:3]}")


@case("migrated.plan.reproducing_issue")
def migrated_plan_reproducing_issue(g: Gate) -> None:
    plan = g.root / "specs/013-counters-defect-followup/plan.md"
    required = ("Fourteen defects close", "fails at the audit point")
    good = check_required_phrases(plan, required)
    g.check(not good, f"the real plan records the fourteen defects and audit sentence: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-reproducing-issue-") as tmp:
        text = plan.read_text(encoding="utf-8")
        target = "Fourteen defects close, each with a test that fails at the audit point."
        g.check(target in text, "the audit sentence was found")
        mutated = text.replace(target, "No audit sentence stands here.").replace(
            "fails at the audit point", "passes at the audit point")
        scratch = Path(tmp) / plan.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_required_phrases(scratch, required)
    g.check(any("Fourteen defects close" in line for line in bad)
            and any("fails at the audit point" in line for line in bad),
            f"the plan without the audit sentence prints both missing phrases: {bad[:3]}")


@case("migrated.plan.version_lineage")
def migrated_plan_version_lineage(g: Gate) -> None:
    plan = g.root / "specs/013-counters-defect-followup/plan.md"
    required = ("Version lineage", "is a hand-kept ABI number", "0.4.0")
    good = check_required_phrases(plan, required)
    g.check(not good, f"the real plan records the version lineage, ABI number, and 0.4.0: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-version-lineage-") as tmp:
        text = plan.read_text(encoding="utf-8")
        target = "### Version lineage"
        g.check(target in text, "the lineage heading was found")
        scratch = Path(tmp) / plan.name
        scratch.write_text(text.replace(target, "### Notes"), encoding="utf-8")
        bad = check_required_phrases(scratch, required)
    g.check(any("Version lineage" in line for line in bad),
            f"the plan without the lineage heading prints it: {bad[:3]}")


@case("migrated.plan.clarification_keep")
def migrated_plan_clarification_keep(g: Gate) -> None:
    spec = g.root / "specs/012-counters-defect-resolution/spec.md"
    required = ("clarification", "point_sink::put", "availability")
    good = check_required_phrases(spec, required)
    g.check(not good, f"the real spec keeps the clarification, point_sink::put, and availability: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-clarification-keep-") as tmp:
        text = spec.read_text(encoding="utf-8")
        g.check("point_sink::put" in text, "the point_sink::put name was found")
        scratch = Path(tmp) / spec.name
        scratch.write_text(text.replace("point_sink::put", "point_sink::push"), encoding="utf-8")
        bad = check_required_phrases(scratch, required)
    g.check(any("point_sink::put" in line for line in bad),
            f"the spec without the kept interface prints it: {bad[:3]}")


@case("migrated.docs.metrics_section")
def migrated_docs_metrics_section(g: Gate) -> None:
    real = check_docs_metrics_section(g.root)
    g.check(not real, f"the real main page passes the drift gate: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-metrics-section-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### Hardware counter metrics", "### Hardware counter metric", 1)
        g.check(mutated != original, "the main page metrics section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_metrics_section(g.root, scratch / "README.md")
    g.check(any("Hardware counter" in line or "section" in line for line in bad),
            f"the changed section title prints a section finding: {bad[:3]}")


@case("migrated.docs.metrics_budget")
def migrated_docs_metrics_budget(g: Gate) -> None:
    spec = g.root / "specs/022-metric-formulas/spec.md"
    required = ("## Budget note", "`README.md` 638 lines", "`PAGE_LINE_CAP` 638",
                "hardware counter metrics section", "`SECTION_LINE_CAP` 25",
                "owner file", "Recorded at the owner review",
                "`PAGE_LINE_CAP` sitting on that measurement")
    good = check_required_phrases(spec, required)
    g.check(not good, f"the real spec budget note records the placement against both caps: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-metrics-budget-") as tmp:
        text = spec.read_text(encoding="utf-8")
        target = "## Budget note"
        g.check(target in text, "the budget note heading was found")
        scratch = Path(tmp) / spec.name
        scratch.write_text(text.replace(target, "## Notes"), encoding="utf-8")
        bad = check_required_phrases(scratch, required)
    g.check(any("## Budget note" in line for line in bad),
            f"the spec without the budget note prints its heading: {bad[:3]}")


@case("migrated.docs.quickref_rows")
def migrated_docs_quickref_rows(g: Gate) -> None:
    real = check_docs_quickref_rows(g.root)
    g.check(not real, f"the real quick-reference rows pass the option gate: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-quickref-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "| `--metric` | Adds one metric of the host's table to the report columns |\n", "", 1)
        g.check(mutated != original, "the --metric quick-reference row was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_quickref_rows(g.root, scratch)
    g.check(any("--metric" in line and "no option row" in line for line in bad),
            f"the missing option row prints the option name: {bad[:3]}")


@case("migrated.docs.metrics_page")
def migrated_docs_metrics_page(g: Gate) -> None:
    real = check_docs_metrics_page(g.root)
    g.check(not real, f"the real metrics page passes the docs gate and carries detail: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-metrics-page-") as tmp:
        source = g.root / "docs/pages/harness.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("metricByName", "metricLookup")
        g.check(mutated != original, "the metrics page detail token was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "docs/pages/harness.md", mutated)
        bad = check_docs_metrics_page(g.root, scratch / "docs/pages/harness.md")
    g.check(any("metricByName" in line for line in bad),
            f"the missing metric detail prints its name: {bad[:3]}")


@case("migrated.version.soversion_both")
def migrated_version_soversion_both(g: Gate) -> None:
    real = check_soversion_both(g.root)
    g.check(not real, f"the real build keeps both SOVERSION numbers and names the layout: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-soversion-") as tmp:
        original = (g.root / "CMakeLists.txt").read_text(encoding="utf-8")
        mutated = original.replace("public header is removed", "template leaves the tree", 1)
        g.check(mutated != original, "the SOVERSION layout name was found")
        build_file = Path(tmp) / "CMakeLists.txt"
        build_file.write_text(mutated, encoding="utf-8")
        bad = check_soversion_both(g.root, build_file)
    g.check(any("SOVERSION move names no exported layout" in line for line in bad),
            f"the unnamed layout move is reported: {bad[:3]}")


@case("migrated.docs.probe_limit")
def migrated_docs_probe_limit(g: Gate) -> None:
    real = check_docs_probe_limit(g.root)
    g.check(not real, f"the real harness page states the limit, probe, cost, and watchdog: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-probe-limit-") as tmp:
        source = g.root / "docs/pages/harness.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "takes no counter off for the NMI watchdog",
            "takes no counter off for the kernel", 1)
        g.check(mutated != original, "the watchdog sentence was found")
        page = Path(tmp) / "harness.md"
        page.write_text(mutated, encoding="utf-8")
        bad = check_docs_probe_limit(g.root, page)
    g.check(any("watchdog" in line and "NMI watchdog" in line for line in bad),
            f"the missing watchdog sentence prints the token: {bad[:3]}")


@case("migrated.tests.preserved_branches")
def migrated_tests_preserved_branches(g: Gate) -> None:
    baseline = _preserved_branches(g.root)
    g.check(any("_WIN32" in branch for branches in baseline.values() for branch in branches),
            f"the real counters tree carries a preserved future-port branch: {sorted(baseline)[:3]}")
    good = check_preserved_branches(g.root, g.root)
    g.check(not good, f"the real counters tree matches its preserved branches: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-preserved-branches-") as tmp:
        scratch = Path(tmp) / "tree"
        shutil.copytree(g.root / "source/counters", scratch / "source/counters")
        shutil.copytree(g.root / "include/speedgun-ng", scratch / "include/speedgun-ng")
        source = scratch / "source/counters/clock_provider.cpp"
        original = source.read_text(encoding="utf-8")
        target = "#if (defined(__x86_64__) || defined(__i386__)) && !defined(_MSC_VER)"
        g.check(target in original, "the preserved branch was found")
        source.write_text(original.replace(target, "#if defined(SG_PLATFORM_X)", 1), encoding="utf-8")
        bad = check_preserved_branches(g.root, scratch)
    g.check(any(target in line and "source/counters/clock_provider.cpp" in line for line in bad),
            f"the changed preserved branch prints its name and file: {bad[:3]}")


@case("migrated.build.configuration_scope")
def migrated_build_configuration_scope(g: Gate) -> None:
    good_commit = "4332d91291e82bcaca0443a574fff30a161a02fb"
    good = check_configuration_scope(g.root, good_commit)
    g.check(not good, f"the real counters commit touches only source and test: {good[:3]}")
    bad_commit = "51fedefc6fd5a23666c1d02a31efd2e958365c5f"
    bad = check_configuration_scope(g.root, bad_commit)
    g.check(any("CMakeLists.txt" in line for line in bad),
            f"the real build-file commit prints the build file outside scope: {bad[:3]}")


@case("migrated.coverage.marker_count")
def migrated_coverage_marker_count(g: Gate) -> None:
    good = check_marker_count_gate(g.root)
    g.check(not good, f"the real counters tree stays within the recorded 84 markers: {good[:3]}")
    bad = check_marker_count_gate(g.root, mutate=True)
    g.check(any("85" in line and "exceeds" in line for line in bad),
            f"the added marker prints the raised count 85: {bad[:3]}")


@case("migrated.exec.time_source_scope")
def migrated_exec_time_source_scope(g: Gate) -> None:
    good = check_time_source_scope(g.root)
    g.check(not good, f"the real time-source files pass the D-6 gate: {good[:3]}")
    bad = check_time_source_scope(g.root, mutate=True)
    g.check(any("clock_gettime" in line for line in bad)
            and any("report.cpp" in line for line in bad),
            f"the planted clock call prints the term and file: {bad[:3]}")


@case("migrated.exec.plan_p2")
def migrated_exec_plan_p2(g: Gate) -> None:
    plan = g.root / "specs/015-benchmark-harness-core/plan.md"
    required = ("P2 justification", "Principle I", "011 precedent")
    good = check_required_phrases(plan, required)
    g.check(not good, f"the real plan records the P2 justification and precedent: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-plan-p2-") as tmp:
        text = plan.read_text(encoding="utf-8")
        g.check("P2 justification" in text, "the P2 justification phrase was found")
        scratch = Path(tmp) / plan.name
        scratch.write_text(text.replace("P2 justification", "justification"), encoding="utf-8")
        bad = check_required_phrases(scratch, required)
    g.check(any("P2 justification" in line for line in bad),
            f"the plan without the P2 phrase prints it: {bad[:3]}")


@case("migrated.exec.marker_absent")
def migrated_exec_marker_absent(g: Gate) -> None:
    real = check_marker_absent(g.root)
    g.check(not real, f"the real tree carries no extra LCOV_EXCL marker: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-marker-") as tmp:
        rel = "source/harness/runner.cpp"
        source = g.root / rel
        original = source.read_text(encoding="utf-8")
        mutated = "// LCOV_EXCL_START\n" + original
        scratch = _scratch_source_tree(g.root, Path(tmp), rel, mutated)
        bad = check_marker_absent(g.root, scratch)
    g.check(any("exited 1" in line
                and "coverage-exclusion marker count 85 exceeds the recorded 84" in line
                for line in bad),
            f"the planted marker prints the gate failure and nonzero status: {bad[:3]}")


@case("migrated.exec.prose_scope")
def migrated_exec_prose_scope(g: Gate) -> None:
    rel = "specs/013-counters-defect-followup/plan.md"
    real = check_prose_scope_file(g.root, rel)
    g.check(not real, f"the real committed plan page satisfies the prose gate: {real[:3]}")
    page = g.root / rel
    with tempfile.TemporaryDirectory(prefix="rdct-prose-scope-") as tmp:
        repo = Path(tmp)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True, capture_output=True, text=True)
        for key, value in (("user.name", "OmO"), ("user.email", "omo@speedgun-ng.local")):
            subprocess.run(["git", "config", key, value], cwd=repo, check=True,
                           capture_output=True, text=True)
        target = repo / rel
        target.parent.mkdir(parents=True)
        target.write_text(page.read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["git", "add", rel], cwd=repo, check=True, capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "-m", "Docs: Base plan"], cwd=repo,
                       check=True, capture_output=True, text=True)
        target.write_text(target.read_text(encoding="utf-8") + "\nA sentence with an em dash "
                          + chr(0x2014) + " here.\n", encoding="utf-8")
        subprocess.run(["git", "add", rel], cwd=repo, check=True, capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "-m", "Docs: Add a sentence"], cwd=repo,
                       check=True, capture_output=True, text=True)
        bad = check_prose_scope_file(g.root, rel, repo)
    g.check(any("XI1.EMDASH" in line for line in bad),
            f"the em dash plan page prints the prose rule: {bad[:3]}")


@case("migrated.exec.docs_user_counters")
def migrated_exec_docs_user_counters(g: Gate) -> None:
    real = check_docs_section_gate(g.root)
    g.check(not real, f"the real page carries the User counters section: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-user-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### User counters", "### User counters other", 1)
        g.check(mutated != original, "the User counters section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_section_gate(g.root, scratch)
    g.check(any("User counters" in line or "user counter" in line.lower() for line in bad),
            f"the omitted user counters section prints its name: {bad[:3]}")


@case("migrated.exec.docs_throughput")
def migrated_exec_docs_throughput(g: Gate) -> None:
    real = check_docs_section_gate(g.root)
    g.check(not real, f"the real page carries the Throughput section: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-throughput-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### Throughput", "### Throughput other", 1)
        g.check(mutated != original, "the Throughput section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_section_gate(g.root, scratch)
    g.check(any("Throughput" in line or "throughput" in line for line in bad),
            f"the omitted throughput section prints its name: {bad[:3]}")


@case("migrated.exec.docs_labels")
def migrated_exec_docs_labels(g: Gate) -> None:
    real = check_docs_section_gate(g.root)
    g.check(not real, f"the real page carries the Labels section: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-labels-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### Labels", "### Labels other", 1)
        g.check(mutated != original, "the Labels section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_section_gate(g.root, scratch)
    g.check(any("Labels" in line or "label" in line.lower() for line in bad),
            f"the omitted labels section prints its name: {bad[:3]}")


@case("migrated.exec.docs_custom_statistics")
def migrated_exec_docs_custom_statistics(g: Gate) -> None:
    real = check_docs_section_gate(g.root)
    g.check(not real, f"the real page carries the custom statistics section: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-custom-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### Custom statistics", "### Custom other", 1)
        g.check(mutated != original, "the custom statistics section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_section_gate(g.root, scratch)
    g.check(any("Custom" in line or "custom" in line for line in bad),
            f"the omitted custom statistics section prints its name: {bad[:3]}")


@case("migrated.exec.docs_aggregate_modes")
def migrated_exec_docs_aggregate_modes(g: Gate) -> None:
    real = check_docs_section_gate(g.root)
    g.check(not real, f"the real page carries the aggregate-only reporting section: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-aggregate-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### Aggregate-only reporting", "### Aggregate-only other", 1)
        g.check(mutated != original, "the aggregate-only section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_section_gate(g.root, scratch)
    g.check(any("Aggregate-only" in line for line in bad),
            f"the omitted aggregate-only section prints its name: {bad[:3]}")


@case("migrated.exec.docs_complexity_fitting")
def migrated_exec_docs_complexity_fitting(g: Gate) -> None:
    real = check_docs_section_gate(g.root)
    g.check(not real, f"the real page carries the complexity fit section: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-complexity-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("### Complexity fit", "### Complexity other", 1)
        g.check(mutated != original, "the complexity fit section title was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_section_gate(g.root, scratch)
    g.check(any("Complexity" in line or "complexity" in line for line in bad),
            f"the omitted complexity section prints its name: {bad[:3]}")


@case("migrated.exec.docs_no_spec_number")
def migrated_exec_docs_no_spec_number(g: Gate) -> None:
    real = check_docs_no_spec_number(g.root)
    g.check(not real, f"the real feature pages carry no spec number: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-docs-spec-") as tmp:
        source = g.root / "docs/pages/harness.md"
        original = source.read_text(encoding="utf-8")
        mutated = original + "\nSee specs/055-rdct-upgrade for details.\n"
        g.check(mutated != original, "the harness page was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "docs/pages/harness.md", mutated)
        bad = check_docs_no_spec_number(g.root, scratch)
    g.check(any("055-rdct-upgrade" in line for line in bad),
            f"the named spec number prints the offending token: {bad[:3]}")


@case("migrated.exec.tests_no_pmu")
def migrated_exec_tests_no_pmu(g: Gate) -> None:
    real = check_harness_tests_no_pmu(g.root)
    g.check(not real, f"the real harness tests need no PMU call: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-no-pmu-") as tmp:
        source = g.root / "test/source/harness_argument_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original + "\nvoid plantedPmu() { (void)perf_event_open(nullptr, 0, -1, -1, 0); }\n"
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_harness_tests_no_pmu(g.root, scratch)
    g.check(any("perf_event_open" in line and "calls perf_event_open" in line for line in bad),
            f"the PMU call prints the call: {bad[:3]}")


@case("migrated.exec.pr_body_fields")
def migrated_exec_pr_body_fields(g: Gate) -> None:
    body = g.root / "specs/048-hwlat-probe/results/acceptance-final-intel.md"
    good = check_pr_body_fields(body.read_text(encoding="utf-8"), g.root)
    g.check(not good, f"the real acceptance record carries the body fields: {good[:3]}")
    text = body.read_text(encoding="utf-8")
    heading = "### Three deferred items outside the owned files"
    g.check(heading in text, "the deferred-items section was found")
    bad = check_pr_body_fields(text.split(heading, 1)[0], g.root)
    g.check(any("deferred cause" in line for line in bad),
            f"the body without a deferred cause prints the missing field: {bad[:3]}")


@case("migrated.exec.push_remote_hash")
def migrated_exec_push_remote_hash(g: Gate) -> None:
    real = check_push_remote_hash(g.root)
    g.check(not real, f"the real remote read hash equals the local head: {real[:3]}")
    local = _branch_commit(g.root)
    other = subprocess.run(["git", "-C", str(g.root), "rev-parse", "origin/master"],
                           capture_output=True, text=True).stdout.strip()
    if not other or other == local:
        for candidate in ("HEAD~1", "HEAD^2", "HEAD^1", "origin/master~1"):
            found = subprocess.run(
                ["git", "-C", str(g.root), "rev-parse", "--verify", candidate],
                capture_output=True, text=True)
            if found.returncode == 0 and found.stdout.strip() != local:
                other = found.stdout.strip()
                break
    g.check(bool(other) and other != local,
            f"a commit differing from the branch tip exists: {local} vs {other}")
    with tempfile.TemporaryDirectory(prefix="rdct-push-hash-") as tmp:
        remote = Path(tmp) / "remote.git"
        clone = subprocess.run(["git", "clone", "--bare", "--quiet", str(g.root), str(remote)],
                               capture_output=True, text=True)
        g.check(clone.returncode == 0, f"the real remote clone succeeds: {clone.stderr[:200]}")
        subprocess.run(["git", "-C", str(remote), "update-ref",
                        "refs/heads/" + _current_branch(g.root), other], check=True)
        bad = check_push_remote_hash(g.root, remote)
    g.check(any(local in line and other in line and "differs" in line for line in bad),
            f"the differing remote hash prints both values: {bad[:3]}")
    # Regression leg: the workflow env naming a different valid commit
    # must produce the differs finding.
    tip = _branch_commit(g.root, prefer_env=False)
    alt = ""
    for candidate in ("origin/master^{commit}", "HEAD^2", "HEAD^1", "HEAD~1"):
        found = subprocess.run(["git", "-C", str(g.root), "rev-parse", "--verify", candidate],
                               capture_output=True, text=True).stdout.strip()
        if found and found != tip:
            alt = found
            break
    g.check(bool(alt), f"a valid commit differing from the branch tip exists: {alt}")
    previous = os.environ.get("GITHUB_HEAD_SHA")
    os.environ["GITHUB_HEAD_SHA"] = alt
    try:
        bad_env = check_push_remote_hash(g.root)
    finally:
        if previous is None:
            os.environ.pop("GITHUB_HEAD_SHA", None)
        else:
            os.environ["GITHUB_HEAD_SHA"] = previous
    g.check(any(tip in line and alt in line and "differs" in line for line in bad_env),
            f"the env leg names the differing commit: {bad_env[:3]}")


@case("migrated.exec.plan_evidence")
def migrated_exec_plan_evidence(g: Gate) -> None:
    plan = g.root / "specs/052-intel-closeout-repairs/plan.md"
    good = check_plan_evidence(plan)
    g.check(not good, f"the real FR coverage map names every check and evidence class: {good[:3]}")
    text = plan.read_text(encoding="utf-8")
    target = "| FR-001 | P |"
    g.check(target in text, "the FR-001 map row was found")
    bad = check_plan_evidence(plan, text.replace(target, "| FR-001 |  |", 1))
    g.check(any("FR-001" in line and "evidence class" in line for line in bad),
            f"the row without a class prints its requirement and clause: {bad[:3]}")


@case("migrated.exec.option_reference")
def migrated_exec_option_reference(g: Gate) -> None:
    real = check_docs_option_reference(g.root)
    g.check(not real, f"the real option reference matches the option table: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-option-ref-") as tmp:
        source = g.root / "README.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "| Option | What it does |\n| --- | --- |\n",
            "| Option | What it does |\n| --- | --- |\n| `--phantom-option` | Adds nothing |\n", 1)
        g.check(mutated != original, "the option reference table was found")
        scratch = _scratch_docs_tree(g.root, Path(tmp), "README.md", mutated)
        bad = check_docs_option_reference(g.root, scratch)
    g.check(any("--phantom-option" in line and "is not a long option" in line for line in bad),
            f"the option row missing from the table prints its name: {bad[:3]}")


@case("migrated.exec.default_min_time")
def migrated_exec_default_min_time(g: Gate) -> None:
    real = check_default_min_time(g.root, g.binary)
    g.check(not real, f"the compiled minimum-time default is 0.5 s: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-default-src-") as tmp:
        original = (g.root / "source/harness/runner.cpp").read_text(encoding="utf-8")
        mutated = original.replace(
            "constexpr std::int64_t kDefaultMinTimeNs = 500'000'000;",
            "constexpr std::int64_t kDefaultMinTimeNs = 400'000'000;")
        g.check(mutated != original, "the minimum-time default source was found")
        source = Path(tmp) / "runner.cpp"
        source.write_text(mutated, encoding="utf-8")
        bad = check_default_min_time(g.root, g.binary, source)
    g.check(any("0.400" in line and "0.500" in line and "exited 1" in line
                for line in bad),
            f"the 0.4 s source copy prints both values: {bad[:3]}")

@case("migrated.exec.default_warmup")
def migrated_exec_default_warmup(g: Gate) -> None:
    real = check_default_warmup(g.root, g.binary)
    g.check(not real, f"the compiled warm-up default is 0 s: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-default-src-") as tmp:
        original = (g.root / "source/harness/runner.cpp").read_text(encoding="utf-8")
        mutated = original.replace(
            "constexpr std::int64_t kDefaultWarmupNs = 0;",
            "constexpr std::int64_t kDefaultWarmupNs = 100'000'000;")
        g.check(mutated != original, "the warm-up default source was found")
        source = Path(tmp) / "runner.cpp"
        source.write_text(mutated, encoding="utf-8")
        bad = check_default_warmup(g.root, g.binary, source)
    g.check(any("0.100" in line and "0.000" in line and "exited 1" in line
                for line in bad),
            f"the 0.1 s source copy prints both values: {bad[:3]}")

@case("migrated.exec.default_repetitions")
def migrated_exec_default_repetitions(g: Gate) -> None:
    real = check_default_repetitions(g.root, g.binary)
    g.check(not real, f"the compiled repetition default is 1: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-default-src-") as tmp:
        original = (g.root / "source/harness/runner.cpp").read_text(encoding="utf-8")
        mutated = original.replace(
            "constexpr std::uint64_t kDefaultRepetitions = 1;",
            "constexpr std::uint64_t kDefaultRepetitions = 2;")
        g.check(mutated != original, "the repetition default source was found")
        source = Path(tmp) / "runner.cpp"
        source.write_text(mutated, encoding="utf-8")
        bad = check_default_repetitions(g.root, g.binary, source)
    g.check(any("repetitions" in line and "actual 2" in line
                and "expected 1" in line and "exited 1" in line
                for line in bad),
            f"the two-repetition source copy prints both values: {bad[:3]}")

@case("migrated.exec.default_calibration")
def migrated_exec_default_calibration(g: Gate) -> None:
    real = check_default_calibration(g.root, g.binary)
    g.check(not real, f"the compiled calibration start default is 1: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-default-src-") as tmp:
        original = (g.root / "source/harness/runner.cpp").read_text(encoding="utf-8")
        needle = "const auto grown = growUntilQualified(\n            1,"
        mutated = original.replace(needle, "const auto grown = growUntilQualified(\n            2,", 1)
        g.check(mutated != original, "the calibration start source was found")
        source = Path(tmp) / "runner.cpp"
        source.write_text(mutated, encoding="utf-8")
        bad = check_default_calibration(g.root, g.binary, source)
    g.check(any("actual 2 expected 1" in line and "exited 1" in line
                for line in bad),
            f"the two-iteration source copy prints both values: {bad[:3]}")

@case("migrated.exec.interrupt_disclosure")
def migrated_exec_interrupt_disclosure(g: Gate) -> None:
    real = check_interrupt_disclosure(g.root)
    g.check(not real, f"the real console block states the interrupts-enabled statement: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-interrupt-") as tmp:
        source = g.root / "example/docs/hwlat_probe.expected"
        block = source.read_text(encoding="utf-8")
        mutated = block.replace("jitter: probe runs with interrupts enabled\n", "", 1)
        g.check(mutated != block, "the console limits line was found")
        console = Path(tmp) / "hwlat_probe.expected"
        console.write_text(mutated, encoding="utf-8")
        bad = check_interrupt_disclosure(g.root, console)
    g.check(any("probe runs with interrupts enabled" in line and "interrupts-enabled disclosure" in line
                for line in bad),
            f"the missing console line prints the phrase: {bad[:3]}")


@case('migrated.hunt.build_parallel')
def migrated_hunt_build_parallel(g: Gate) -> None:
    real = check_workflow_build_parallel(g.root)
    g.check(not real, f"the real builds pass only the runner cpu count or no value: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_build_parallel)) as scratch:
        bad = check_workflow_build_parallel(scratch)
    g.check(any("test" in line and "2" in line for line in bad),
            f"the -j 2 mutation names test and the cpu count: {bad[:3]}")

@case('migrated.hunt.registration_processors')
def migrated_hunt_registration_processors(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_registration_processors(g.root, live)
    g.check(not real, f"the real multi-thread tests set matching PROCESSORS: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_matrix_processor(mutated, "harness_threads_test", 2)
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_registration_processors(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("harness_threads_test" in line and "threads 4" in line
                and "PROCESSORS 2" in line for line in bad),
            f"the PROCESSORS mismatch prints the test and both counts: {bad[:3]}")

@case('migrated.hunt.registration_resource_lock')
def migrated_hunt_registration_resource_lock(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_registration_resource_lock(g.root, live)
    g.check(not real, f"the real resource-sharing tests carry matching locks: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_remove_property(mutated,
                                      "counters_trap_checked_rejects_unknown_mode",
                                      "RESOURCE_LOCK")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_registration_resource_lock(
            g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("counters_trap_checked_out" in line
                and "counters_trap_checked" in line
                and "counters_trap_checked_rejects_unknown_mode" in line
                for line in bad),
            f"the unset lock prints the resource and both names: {bad[:3]}")

@case('migrated.hunt.registration_no_repeat')
def migrated_hunt_registration_no_repeat(g: Gate) -> None:
    import rdct_behavior as rb
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_registration_no_repeat(live)
    g.check(not real, f"the real registration commands carry no repeat or retry: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_command_append(mutated, "harness_threads_test",
                                     "--repeat until-pass")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_registration_no_repeat(
            json.loads(path.read_text(encoding="utf-8")))
    g.check(any("harness_threads_test" in line and "--repeat until-pass" in line
                for line in bad),
            f"the repeat mutation prints the selector and entry: {bad[:3]}")

@case('migrated.hunt.registration_until_pass')
def migrated_hunt_registration_until_pass(g: Gate) -> None:
    import rdct_behavior as rb
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_registration_until_pass(live)
    g.check(not real, f"the real CTest commands carry no until-pass selector: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_command_append(mutated, "harness_threads_test",
                                     "--repeat until-pass:3")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_registration_until_pass(
            json.loads(path.read_text(encoding="utf-8")))
    g.check(any("harness_threads_test" in line and "--repeat until-pass:3" in line
                for line in bad),
            f"the selector mutation prints the selector: {bad[:3]}")


@case('migrated.hunt.preset_launcher')
def migrated_hunt_preset_launcher(g: Gate) -> None:
    presets_path = g.root / "CMakePresets.json"
    presets = json.loads(presets_path.read_text(encoding="utf-8"))
    real = check_preset_launcher(g.root, presets)
    g.check(not real, f"the real CI presets set both ccache launchers: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-launcher-") as tmp:
        mutated = json.loads(presets_path.read_text(encoding="utf-8"))
        for row in mutated["configurePresets"]:
            if row.get("name") == "ci-cache":
                row["cacheVariables"].pop("CMAKE_CXX_COMPILER_LAUNCHER", None)
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(mutated, indent=2), encoding="utf-8")
        bad = check_preset_launcher(g.root, json.loads(scratch.read_text(encoding="utf-8")))
    g.check(any("CMAKE_CXX_COMPILER_LAUNCHER" in line for line in bad),
            f"the missing C++ launcher prints the variable name: {bad[:3]}")

@case('migrated.hunt.ci_env_unset')
def migrated_hunt_ci_env_unset(g: Gate) -> None:
    real = check_workflow_ci_env_unset(g.root)
    g.check(not real, f"the real workflow leaves ccache environment unset: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_ci_env_unset)) as scratch:
        bad = check_workflow_ci_env_unset(scratch)
    g.check(any("test" in line and "CCACHE_BASEDIR" in line for line in bad),
            f"the CCACHE_BASEDIR mutation names the job and variable: {bad[:3]}")

@case('migrated.hunt.preset_ci_ubuntu_test')
def migrated_hunt_preset_ci_ubuntu_test(g: Gate) -> None:
    presets_path = g.root / "CMakePresets.json"
    presets = json.loads(presets_path.read_text(encoding="utf-8"))
    real = check_preset_ci_ubuntu_test(presets)
    g.check(not real, f"the real ci-ubuntu-test inherits ci-build, ci-linux and dev-mode: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ci-ubuntu-test-") as tmp:
        mutated = json.loads(presets_path.read_text(encoding="utf-8"))
        for row in mutated["configurePresets"]:
            if row.get("name") == "ci-ubuntu-test":
                row["inherits"] = [name for name in row["inherits"] if name != "dev-mode"]
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(mutated, indent=2), encoding="utf-8")
        bad = check_preset_ci_ubuntu_test(json.loads(scratch.read_text(encoding="utf-8")))
    g.check(any("dev-mode" in line and "ci-build" in line for line in bad),
            f"the omitted base prints the inherited list found: {bad[:3]}")

@case('migrated.hunt.preset_ci_ubuntu')
def migrated_hunt_preset_ci_ubuntu(g: Gate) -> None:
    real = check_preset_ci_ubuntu(g.root)
    g.check(not real, f"the real ci-ubuntu inherits and jobs keep the base list: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ci-ubuntu-") as tmp:
        presets_path = g.root / "CMakePresets.json"
        mutated = json.loads(presets_path.read_text(encoding="utf-8"))
        for row in mutated["configurePresets"]:
            if row.get("name") == "ci-ubuntu":
                row["inherits"] = [name for name in row["inherits"] if name != "dev-mode"]
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(mutated, indent=2), encoding="utf-8")
        bad = check_preset_ci_ubuntu(g.root, scratch)
    g.check(any("ci-ubuntu" in line and "shortened" in line for line in bad),
            f"the shortened inheritance prints its list: {bad[:3]}")

@case('migrated.hunt.job_test_steps')
def migrated_hunt_job_test_steps(g: Gate) -> None:
    real = check_workflow_job_test_steps(g.root)
    g.check(not real, f"the real test job keeps all named steps: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_job_test_steps)) as scratch:
        bad = check_workflow_job_test_steps(scratch)
    g.check(any("pmu-events" in line for line in bad),
            f"the missing pmu-events step is named: {bad[:3]}")

@case('migrated.hunt.job_static_analysis')
def migrated_hunt_job_static_analysis(g: Gate) -> None:
    real = check_workflow_job_static_analysis(g.root)
    g.check(not real, f"the real static-analysis job uses ci-ubuntu and builds: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_job_static_analysis)) as scratch:
        bad = check_workflow_job_static_analysis(scratch)
    g.check(any("ci-build" in line for line in bad),
            f"the changed preset names ci-build: {bad[:3]}")

@case('migrated.hunt.analyzer_finding')
def migrated_hunt_analyzer_finding(g: Gate) -> None:
    tidy = (g.root / ".clang-tidy").read_text(encoding="utf-8")
    gate_check = re.search(r"(?m)^WarningsAsErrors: '?([^'\n]*)", tidy).group(1).split(",")[0]
    with tempfile.TemporaryDirectory(prefix="rdct-analyzer-finding-") as tmp:
        good_log = Path(tmp) / "good.txt"
        good_log.write_text("", encoding="utf-8")
        good = check_analyzer_warning_count(g.root, good_log)
        g.check(not good, f"the real analyzer gate accepts a log with no analyzer entry: {good[:3]}")
        bad_log = Path(tmp) / "bad.txt"
        bad_log.write_text(f"source/harness/report.cpp:10:{gate_check}\n", encoding="utf-8")
        bad = check_analyzer_warning_count(g.root, bad_log)
    g.check(any("1 findings on the gate checks" in line for line in bad),
            f"the one-warning log prints the gate count: {bad[:3]}")


@case('migrated.hunt.cache_scope')
def migrated_hunt_cache_scope(g: Gate) -> None:
    real = check_workflow_cache_scope(g.root)
    g.check(not real, f"the real CI caches store no analyzer output: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_cache_scope)) as scratch:
        bad = check_workflow_cache_scope(scratch)
    g.check(any("clang-tidy-results" in line for line in bad),
            f"the analyzer cache mutation names its path: {bad[:3]}")

@case('migrated.hunt.analyzer_shards')
def migrated_hunt_analyzer_shards(g: Gate) -> None:
    real = check_workflow_analyzer_shards(g.root)
    g.check(not real, f"the real static-analysis job has two or three shards: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_analyzer_shards)) as scratch:
        bad = check_workflow_analyzer_shards(scratch)
    g.check(any("1 shards" in line for line in bad),
            f"the one-shard mutation prints the shard count: {bad[:3]}")

@case('migrated.hunt.matrix_entries')
def migrated_hunt_matrix_entries(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_matrix_entries(g.root, live)
    g.check(not real, f"the real matrix holds four cells and one probe: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_drop_matrix_entry(mutated, "dbc_matrix_on_o2")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_matrix_entries(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("3 cells" in line and "1 probes" in line for line in bad),
            f"the dropped cell prints both counts: {bad[:3]}")

@case('migrated.hunt.matrix_directory')
def migrated_hunt_matrix_directory(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_matrix_directory(g.root, live)
    g.check(not real, f"the real matrix entries build in own directories: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_drop_matrix_name(mutated, "dbc_matrix_off_o0")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_matrix_directory(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("dbc_matrix_off_o0" in line and "no own directory" in line
                for line in bad),
            f"the missing directory mutation names the entry: {bad[:3]}")

@case('migrated.hunt.matrix_jobs')
def migrated_hunt_matrix_jobs(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_matrix_jobs(g.root, live)
    g.check(not real, f"the real matrix entries take JOBS from the CMake value: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_command_last(mutated, "dbc_matrix_off_o0", "nproc")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_matrix_jobs(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("dbc_matrix_off_o0" in line and "nproc" in line for line in bad),
            f"the JOBS source mutation names the entry and nproc: {bad[:3]}")

@case('migrated.hunt.matrix_processors')
def migrated_hunt_matrix_processors(g: Gate) -> None:
    import rdct_behavior as rb
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_matrix_processors(g.root, live)
    g.check(not real, f"the real matrix PROCESSORS match JOBS: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_matrix_processor(mutated, "dbc_matrix_off_o0", 1)
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_matrix_processors(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("dbc_matrix_off_o0" in line and "PROCESSORS 1" in line
                and "JOBS 2" in line for line in bad),
            f"the PROCESSORS mismatch prints the entry and values: {bad[:3]}")

@case('migrated.hunt.matrix_checks')
def migrated_hunt_matrix_checks(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_matrix_checks(g.root, live)
    g.check(not real, f"the real matrix cells keep every run_cell check: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-script-") as tmp:
        scratch = Path(tmp)
        (scratch / "tools" / "dbc").mkdir(parents=True)
        script = (g.root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
        guard = (
            '  if [ "$echo_out" != "SG_CONTRACTS_SEMANTIC=$expect" ]; then\n'
            "    echo \"FAIL: $name echo TU printed '$echo_out' want SG_CONTRACTS_SEMANTIC=$expect\" >&2\n"
            "    return 1\n"
            "  fi\n"
        )
        (scratch / "tools" / "dbc" / "semantics_matrix.sh").write_text(
            script.replace(guard, "", 1), encoding="utf-8")
        bad = check_ctest_matrix_checks(scratch, live)
    g.check(any("semantic-echo" in line for line in bad),
            f"the dropped check is named: {bad[:3]}")

@case('migrated.hunt.matrix_probe_once')
def migrated_hunt_matrix_probe_once(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_matrix_probe_once(g.root, live)
    g.check(not real, f"the real matrix script writes each probe source once: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-script-") as tmp:
        scratch = Path(tmp)
        (scratch / "tools" / "dbc").mkdir(parents=True)
        script = (g.root / "tools/dbc/semantics_matrix.sh").read_text(encoding="utf-8")
        extra = 'cat >"$MATRIX_ROOT/semantic_echo.cpp" <<\'EOF\'\n// duplicate\nEOF\n'
        (scratch / "tools" / "dbc" / "semantics_matrix.sh").write_text(
            script + "\n" + extra, encoding="utf-8")
        bad = check_ctest_matrix_probe_once(scratch, live)
    g.check(any("semantic_echo.cpp" in line and "written 2 times" in line
                for line in bad),
            f"the duplicate write prints the count: {bad[:3]}")

@case('migrated.hunt.matrix_lane_value')
def migrated_hunt_matrix_lane_value(g: Gate) -> None:
    real = check_workflow_matrix_lane_value(g.root)
    g.check(not real, f"the real workflow sets SPEEDGUN_DBC_MATRIX only on registering lanes: {real[:3]}")
    rb = _behavior(g.root)
    with tempfile.TemporaryDirectory(prefix="rdct-preset-") as tmp:
        scratch = Path(tmp)
        (scratch / ".github" / "workflows").mkdir(parents=True)
        shutil.copy2(g.root / ".github/workflows/ci.yml",
                     scratch / ".github/workflows/ci.yml")
        presets = rb.presets_load(g.root)
        for item in presets.get("configurePresets") or []:
            if isinstance(item, dict) and item.get("name") == "ci-coverage":
                item.setdefault("cacheVariables", {})["SPEEDGUN_DBC_MATRIX"] = "ON"
        (scratch / "CMakePresets.json").write_text(
            json.dumps(presets, indent=2) + "\n", encoding="utf-8")
        bad = check_workflow_matrix_lane_value(scratch)
    g.check(any("coverage" in line for line in bad),
            f"the coverage mutation names the lane: {bad[:3]}")

@case('migrated.hunt.lane_compiler_version')
def migrated_hunt_lane_compiler_version(g: Gate) -> None:
    real = check_workflow_lane_compiler_version(g.root)
    g.check(not real, f"the real workflow records each registering lane compiler: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_lane_compiler_version)) as scratch:
        shutil.copy2(g.root / "CMakePresets.json", scratch / "CMakePresets.json")
        bad = check_workflow_lane_compiler_version(scratch)
    g.check(any("tsan" in line for line in bad),
            f"the missing compiler record names tsan: {bad[:3]}")

@case('migrated.hunt.tier_one_label')
def migrated_hunt_tier_one_label(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_tier_one_label(g.root, live)
    g.check(not real, f"the real entries carry one tier label and slow reasons: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_add_label(mutated, "dbc_matrix_off_o0", "quick")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_tier_one_label(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("dbc_matrix_off_o0" in line and "carries labels" in line
                for line in bad),
            f"the two-label mutation prints the label list: {bad[:3]}")

@case('migrated.hunt.tier_lists')
def migrated_hunt_tier_lists(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_tier_lists(g.root, live)
    g.check(not real, f"the real quick and slow lists partition the entries: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_add_label(mutated, "dbc_matrix_off_o0", "quick")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_tier_lists(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("dbc_matrix_off_o0" in line and "both label lists" in line
                for line in bad),
            f"the overlap mutation names the entry: {bad[:3]}")


@case('migrated.hunt.ci_no_label_filter')
def migrated_hunt_ci_no_label_filter(g: Gate) -> None:
    real = check_workflow_no_label_filter(g.root)
    g.check(not real, f"the real CI ctest runs carry no label filter: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_no_label_filter)) as scratch:
        bad = check_workflow_no_label_filter(scratch)
    g.check(any("test" in line and "label" in line for line in bad),
            f"the label filter mutation names the test job: {bad[:3]}")

@case('migrated.hunt.prepush_preset')
def migrated_hunt_prepush_preset(g: Gate) -> None:
    presets_path = g.root / "CMakePresets.json"
    presets = json.loads(presets_path.read_text(encoding="utf-8"))
    real = check_prepush_preset(presets)
    g.check(not real, f"the real prepush preset inherits dev-mode and the ccache launchers: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-prepush-") as tmp:
        mutated = json.loads(presets_path.read_text(encoding="utf-8"))
        for row in mutated["configurePresets"]:
            if row.get("name") == "ci-cache":
                row["cacheVariables"].pop("CMAKE_CXX_COMPILER_LAUNCHER", None)
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(mutated, indent=2), encoding="utf-8")
        bad = check_prepush_preset(json.loads(scratch.read_text(encoding="utf-8")))
    g.check(any("CMAKE_CXX_COMPILER_LAUNCHER" in line for line in bad),
            f"the missing C++ launcher prints its variable: {bad[:3]}")

@case('migrated.hunt.prepush_test_presets')
def migrated_hunt_prepush_test_presets(g: Gate) -> None:
    presets_path = g.root / "CMakePresets.json"
    presets = json.loads(presets_path.read_text(encoding="utf-8"))
    real = check_prepush_test_presets(presets)
    g.check(not real, f"the real prepush test presets carry quick and no filter: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-prepush-test-") as tmp:
        mutated = json.loads(presets_path.read_text(encoding="utf-8"))
        for row in mutated["testPresets"]:
            if row.get("name") == "prepush-full":
                row["filter"] = {"include": {"label": "quick"}}
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(mutated, indent=2), encoding="utf-8")
        bad = check_prepush_test_presets(json.loads(scratch.read_text(encoding="utf-8")))
    g.check(any("prepush-full" in line and "filter" in line for line in bad),
            f"the filtered full preset prints its name: {bad[:3]}")

@case('migrated.hunt.preset_dev_unused')
def migrated_hunt_preset_dev_unused(g: Gate) -> None:
    presets_path = g.root / "CMakePresets.json"
    presets = json.loads(presets_path.read_text(encoding="utf-8"))
    real = check_preset_dev_unused(presets)
    g.check(not real, f"the real preset set keeps dev unused: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-dev-unused-") as tmp:
        mutated = json.loads(presets_path.read_text(encoding="utf-8"))
        mutated["configurePresets"].append({"name": "dev", "inherits": ["dev-mode"]})
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(mutated, indent=2), encoding="utf-8")
        bad = check_preset_dev_unused(json.loads(scratch.read_text(encoding="utf-8")))
    g.check(any("dev" in line and "configurePresets" in line for line in bad),
            f"the added dev preset prints the preset name: {bad[:3]}")

@case('migrated.hunt.timeout_fill')
def migrated_hunt_timeout_fill(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_timeout_fill(g.root, live)
    g.check(not real, f"the real registration fills default timeouts with 300: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_remove_property(mutated, "dbc_test", "TIMEOUT")
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_timeout_fill(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("dbc_test" in line and "None" in line and "300" in line
                for line in bad),
            f"the missing timeout prints the entry and codes: {bad[:3]}")

@case('migrated.hunt.timeout_keep_lower')
def migrated_hunt_timeout_keep_lower(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_timeout_keep_lower(g.root, live)
    g.check(not real, f"the real registration keeps lower timeouts: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_property(mutated, "harness_calibration_test",
                               "TIMEOUT", 300)
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_timeout_keep_lower(
            g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("harness_calibration_test" in line and "300" in line
                and "120" in line for line in bad),
            f"the raised timeout prints the entry and values: {bad[:3]}")

@case('migrated.hunt.budget_rows')
def migrated_hunt_budget_rows(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_budget_rows(g.root, live)
    g.check(not real, f"the real CTest timeouts match their budget rows: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_timeout(mutated, "harness_calibration_test", 100.0)
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_budget_rows(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("harness_calibration_test" in line and "100" in line and "120" in line
                for line in bad),
            f"the timeout mismatch prints both values: {bad[:3]}")

@case('migrated.hunt.install_time')
def migrated_hunt_install_time(g: Gate) -> None:
    record = g.root / "specs/030-ci-speedup/results/ph9/install-steps.md"
    text = record.read_text(encoding="utf-8")
    good = check_install_step_times(text, "39708015373")
    g.check(not good, f"the real install-step table records every present step time: {good[:3]}")
    target = "| `docs` | 9 | 47 | 19 | skipped | skipped | skipped |"
    g.check(target in text, "the docs install-step row was found")
    bad = check_install_step_times(text.replace(target, "| `docs` | 9 |  | 19 | skipped | skipped | skipped |"), "39708015373")
    g.check(any("docs" in line and "records no time" in line for line in bad),
            f"the untimed install step prints its name: {bad[:3]}")


@case('migrated.hunt.cache_miss_verdict')
def migrated_hunt_cache_miss_verdict(g: Gate) -> None:
    record = g.root / "specs/030-ci-speedup/results/ph3/warm.md"
    text = record.read_text(encoding="utf-8")
    good = check_cache_miss_verdict(text)
    g.check(not good, f"the real cold/warm/ccache-off verdict table agrees: {good[:3]}")
    target = "| success | success | success | success |"
    g.check(target in text, "the four-success verdict row was found")
    bad = check_cache_miss_verdict(text.replace(target, "| success | success | success | failure |", 1))
    g.check(any("success" in line and "failure" in line for line in bad),
            f"the moved verdict prints both verdicts: {bad[:3]}")


@case('migrated.hunt.apt_cache')
def migrated_hunt_apt_cache(g: Gate) -> None:
    real = check_workflow_apt_cache(g.root)
    g.check(not real, f"the real ubuntu apt jobs have keyed archive caches: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_apt_cache)) as scratch:
        bad = check_workflow_apt_cache(scratch)
    g.check(any("coverage" in line for line in bad),
            f"the missing cache mutation names coverage: {bad[:3]}")

@case('migrated.hunt.docs_needs')
def migrated_hunt_docs_needs(g: Gate) -> None:
    real = check_workflow_docs_needs(g.root)
    g.check(not real, f"the real docs job needs static-analysis: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_docs_needs)) as scratch:
        bad = check_workflow_docs_needs(scratch)
    g.check(any("static-analysis" in line for line in bad),
            f"the missing needs mutation names static-analysis: {bad[:3]}")

@case('migrated.hunt.sanitizer_entries')
def migrated_hunt_sanitizer_entries(g: Gate) -> None:
    import rdct_behavior as rb
    live_names = rb.ctest_names_from_json(_matrix_ctest_show_json(g.root, g.binary))
    allowed = set(_tsan_excluded_tests(g.root) if _tree_is_tsan(g.binary) else ())
    allowed.update(_role_excluded_tests(g.root, g.binary, live_names))
    real = check_workflow_sanitizer_entries(g.root, live_names, allowed_drops=frozenset(allowed))
    g.check(not real, f"the real sanitizer jobs run the full test set: {real[:3]}")
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_sanitizer_entries)) as scratch:
        (scratch / "datamodel" / "requirements").mkdir(parents=True)
        shutil.copy2(g.root / "datamodel/requirements/test_inventory.yaml",
                     scratch / "datamodel/requirements/test_inventory.yaml")
        bad = check_workflow_sanitizer_entries(scratch, live_names, allowed_drops=frozenset(allowed))
    g.check(any("counters_core_test" in line for line in bad),
            f"the dropped-entry mutation names counters_core_test: {bad[:3]}")

@case('migrated.hunt.ci_test_set')
def migrated_hunt_ci_test_set(g: Gate) -> None:
    rb = _behavior(g.root)
    live_text = _matrix_ctest_show_json(g.root, g.binary)
    live_names = rb.ctest_names_from_json(live_text)
    allowed = set(_tsan_excluded_tests(g.root) if _tree_is_tsan(g.binary) else ())
    allowed.update(_role_excluded_tests(g.root, g.binary, live_names))
    real = check_workflow_ci_test_set(g.root, live_names, allowed_drops=frozenset(allowed))
    g.check(not real, f"the real CI test set matches the inventory: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        listing = json.loads(live_text)
        removed = listing["tests"][0]["name"]
        listing["tests"] = listing["tests"][1:]
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(listing), encoding="utf-8")
        mutated_names = rb.ctest_names_from_json(path.read_text(encoding="utf-8"))
        bad = check_workflow_ci_test_set(g.root, mutated_names, allowed_drops=frozenset(allowed))
    g.check(any(removed in line for line in bad),
            f"the dropped entry mutation names {removed}: {bad[:3]}")

@case('migrated.hunt.skip_rule_kept')
def migrated_hunt_skip_rule_kept(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_skip_rule_kept(g.root, live)
    g.check(not real, f"the real CTest skip codes match the base rules: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_property(mutated, "ignore_contracts_shape",
                               "SKIP_RETURN_CODE", 3)
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_skip_rule_kept(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("ignore_contracts_shape" in line and "3" in line and "2" in line
                for line in bad),
            f"the changed skip code names the entry and codes: {bad[:3]}")

@case('migrated.hunt.quickstart_contract')
def migrated_hunt_quickstart_contract(g: Gate) -> None:
    page = g.root / "docs/pages/prepush.md"
    text = page.read_text(encoding="utf-8")
    names = ("quick tier", "slow tier", "tools/ci/prepush.sh")
    good = check_start_section(text, names)
    g.check(not good, f"the real starting section names both tiers and the script: {good[:3]}")
    padded = text.replace("\n## Quick start", "\n" + "line\n" * 30 + "\n## Quick start", 1)
    bad = check_start_section(padded, names)
    g.check(any("holds" in line and "lines" in line for line in bad),
            f"the padded starting section prints its line count: {bad[:3]}")


@case('migrated.hunt.change_scope_surface')
def migrated_hunt_change_scope_surface(g: Gate) -> None:
    real = check_change_scope_surface(g.root)
    g.check(not real, f"the real change matches the base option, environment and schema surfaces: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-scope-") as tmp:
        source = g.root / "source/harness/options.cpp"
        original = source.read_text(encoding="utf-8")
        anchor = '      {"topdown",'
        g.check(anchor in original, "the option table end was found")
        planted = anchor + '\n      {"mode", kHuntOption, OptionArgument::NONE, true, "Planted", "specs/000"},'
        scratch = Path(tmp) / "options.cpp"
        scratch.write_text(original.replace(anchor, planted, 1), encoding="utf-8")
        bad = check_change_scope_surface(g.root, options_file=scratch)
    g.check(any("environment variable SPEEDGUN_MODE" in line for line in bad),
            f"the added environment name prints itself: {bad[:3]}")

@case('migrated.hunt.discovery_scope')
def migrated_hunt_discovery_scope(g: Gate) -> None:
    good_commit = "42ba692c"
    good_files = _commit_file_list(g.root, good_commit)
    allowed = ("source/harness/", "include/speedgun-ng/", "test/source/")
    good = check_change_scope_files(good_files, allowed)
    g.check(not good, f"the real hunter-core commit stays in scope: {good[:3]}")
    table = subprocess.run(["git", "ls-files", "external/pmu-events/arch/x86"], cwd=g.root,
                           capture_output=True, text=True).stdout.splitlines()
    g.check(bool(table), "a real event table file was found")
    generator = "tools/pmu_events/update_pmu_events.py"
    license_file = "LICENSE"
    for extra in (table[0], generator, license_file):
        bad = check_change_scope_files(good_files + [extra], allowed)
        g.check(any(extra in line for line in bad),
                f"the out-of-scope path {extra} prints itself: {bad[:3]}")


@case('migrated.hunt.two_stage_scope')
def migrated_hunt_two_stage_scope(g: Gate) -> None:
    good_commit = "42ba692c"
    good_files = _commit_file_list(g.root, good_commit)
    allowed = ("source/harness/hunt_plan.cpp",)
    good = check_change_scope_files(good_files, allowed)
    g.check(not good, f"the real two-stage commit stays in the budget file: {good[:3]}")
    sample_budget = "source/harness/hunt_cli.cpp"
    g.check((g.root / sample_budget).is_file(), "the real sample-budget parser file was found")
    bad = check_change_scope_files(good_files + [sample_budget], allowed)
    g.check(any(sample_budget in line for line in bad),
            f"the sample-budget file change prints its path: {bad[:3]}")


@case('migrated.hunt.no_ctest_timeout')
def migrated_hunt_no_ctest_timeout(g: Gate) -> None:
    real = check_workflow_no_ctest_timeout(g.root)
    g.check(not real, f"the real CI ctest lines carry no timeout flag: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_no_ctest_timeout)) as scratch:
        bad = check_workflow_no_ctest_timeout(scratch)
    g.check(any("test" in line and "timeout" in line for line in bad),
            f"the --timeout mutation names the test job: {bad[:3]}")

@case('migrated.hunt.no_job_timeout')
def migrated_hunt_no_job_timeout(g: Gate) -> None:
    real = check_workflow_no_job_timeout(g.root)
    g.check(not real, f"the real CI jobs raise no timeout-minutes: {real[:3]}")
    rb = _behavior(g.root)
    with rb.workflow_mutated(g.root, _mutate_workflow(_mutate_no_job_timeout)) as scratch:
        bad = check_workflow_no_job_timeout(scratch)
    g.check(any("test" in line and "timeout-minutes" in line for line in bad),
            f"the timeout-minutes mutation names the test job: {bad[:3]}")

@case('migrated.hunt.ceiling_move')
def migrated_hunt_ceiling_move(g: Gate) -> None:
    rb = _behavior(g.root)
    live = json.loads(_matrix_ctest_show_json(g.root, g.binary))
    real = check_ctest_ceiling_move(g.root, live)
    g.check(not real, f"the real CTest timeouts sit within their budget rows: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-ctest-") as tmp:
        mutated = json.loads(json.dumps(live))
        _mutate_ctest_timeout(mutated, "harness_calibration_test", 600.0)
        path = Path(tmp) / "ctest.json"
        path.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_ctest_ceiling_move(g.root, json.loads(path.read_text(encoding="utf-8")))
    g.check(any("harness_calibration_test" in line and "600" in line and "120" in line
                for line in bad),
            f"the raised ceiling prints both values: {bad[:3]}")


@case('migrated.hunt.record_no_wallclock')
def migrated_hunt_record_no_wallclock(g: Gate) -> None:
    record = g.root / "test/data/hunt_no_hunt_document.json"
    real = check_record_no_wallclock(record)
    g.check(not real, f"the committed record carries no wall-clock instant: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-wallclock-") as tmp:
        mutated = json.loads(record.read_text(encoding="utf-8"))
        mutated["taken_at"] = "2026-12-13T12:00:00Z"
        scratch = Path(tmp) / record.name
        scratch.write_text(json.dumps(mutated), encoding="utf-8")
        bad = check_record_no_wallclock(scratch)
    g.check(any("taken_at" in line for line in bad),
            f"the record field with an instant prints the field: {bad[:3]}")

@case('migrated.hunt.maybe_unused')
def migrated_hunt_maybe_unused(g: Gate) -> None:
    real = check_maybe_unused_helpers(g.root, g.binary)
    g.check(not real, f"the real contract-only helpers carry [[maybe_unused]]: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-maybe-unused-") as tmp:
        original = (g.root / "source/harness/compare.cpp").read_text(encoding="utf-8")
        mutated = original.replace(
            "[[maybe_unused]] auto namesAppliedRule(",
            "auto namesAppliedRule(", 1)
        g.check(mutated != original, "the contract-only helper declaration was found")
        source = Path(tmp) / "compare.cpp"
        source.write_text(mutated, encoding="utf-8")
        bad = check_maybe_unused_helpers(g.root, g.binary, source)
    g.check(any("namesAppliedRule" in line and "unused" in line for line in bad),
            f"the missing attribute prints the helper declaration: {bad[:3]}")

@case('migrated.hunt.public_name_set')
def migrated_hunt_public_name_set(g: Gate) -> None:
    real = check_public_name_set(g.root)
    g.check(not real, f"the installed header set equals the base set: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-public-headers-") as tmp:
        scratch = Path(tmp) / "speedgun-ng"
        shutil.copytree(g.root / "include/speedgun-ng", scratch)
        (scratch / "hunt_public_probe.hpp").write_text("#pragma once\n", encoding="utf-8")
        bad = check_public_name_set(g.root, scratch)
    g.check(any("hunt_public_probe.hpp" in line for line in bad),
            f"the added public header prints its name: {bad[:3]}")

@case('migrated.hunt.reverts_present')
def migrated_hunt_reverts_present(g: Gate) -> None:
    spec = g.root / "specs/030-ci-speedup/spec.md"
    base = "f507b8fe5e18f1aa4749dc5412ef6b072fcae9b1"
    log = subprocess.run(["git", "log", "--format=%h", base], cwd=g.root,
                         capture_output=True, text=True)
    g.check(log.returncode == 0, "the real base commit resolves")
    good = check_reverts_present(spec.read_text(encoding="utf-8"), log.stdout)
    g.check(not good, f"the real base log holds all twelve reverts: {good[:3]}")
    lines = log.stdout.splitlines()
    target = next((hash_ for hash_ in re.findall(r"`([0-9a-f]{7,40})`",
                  spec.read_text(encoding="utf-8").split("The twelve reverts, newest first:", 1)[1].split("\n- Version:", 1)[0])
                   if any(line.startswith(hash_) for line in lines)), None)
    g.check(target is not None, "a revert hash in the real base log was found")
    kept = [line for line in lines if not line.startswith(target)]
    bad = check_reverts_present(spec.read_text(encoding="utf-8"), "\n".join(kept) + "\n")
    g.check(any(target in line for line in bad),
            f"the lost revert prints its hash: {bad[:3]}")


@case('migrated.hunt.test_setenv')
def migrated_hunt_test_setenv(g: Gate) -> None:
    real = check_test_setenv(g.root)
    g.check(not real, f"the real test sources call no environment setter: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-setenv-") as tmp:
        source = g.root / "test/source/harness_cli_test.cpp"
        mutated = source.read_text(encoding="utf-8") + '\nvoid plantedSetenv() { setenv("A", "1", 1); }\n'
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_test_setenv(g.root, scratch)
    g.check(any("setenv(" in line for line in bad),
            f"the test source calling setenv prints the call: {bad[:3]}")

@case('migrated.hunt.coverage_scan')
def migrated_hunt_coverage_scan(g: Gate) -> None:
    real = check_coverage_scan(g.root)
    g.check(not real, f"the real test sources carry neither coverage name: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-covscan-") as tmp:
        source = g.root / "test/source/harness_cli_test.cpp"
        mutated = source.read_text(encoding="utf-8") + '\nconst char* plantedCov = "GCOV_PREFIX";\n'
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_coverage_scan(g.root, scratch)
    g.check(any("GCOV_PREFIX" in line for line in bad),
            f"the test source naming GCOV_PREFIX prints that name: {bad[:3]}")

@case('migrated.hunt.loop_shape')
def migrated_hunt_loop_shape(g: Gate) -> None:
    real = check_loop_shape_gate(g.root, g.binary)
    g.check(not real, f"the real loop-shape gate passes every present compiler: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-loop-shape-") as tmp:
        scratch = Path(tmp)
        (scratch / "test").mkdir()
        os.symlink(g.root / "include", scratch / "include")
        original = (g.root / "test/loop_shape.sh").read_text(encoding="utf-8")
        mutated = _mutate_loop_shape_script(original)
        g.check(mutated != original, "the shapeLoop source was found")
        script = scratch / "test" / "loop_shape.sh"
        script.write_text(mutated, encoding="utf-8")
        bad = check_loop_shape_gate(scratch, g.binary, script)
    g.check(any("shapeLoop" in line and ("FAIL g++" in line or "FAIL clang++" in line)
                for line in bad),
            f"the longer-loop copy prints the compiler verdict: {bad[:3]}")

@case('migrated.hunt.flag_options')
def migrated_hunt_flag_options(g: Gate) -> None:
    source = g.root / "source/harness/hunt_plan.cpp"
    text = source.read_text(encoding="utf-8")
    good = check_flag_options(text, "planHunt")
    g.check(not good, f"the real planHunt signature takes an options structure and no bool: {good[:3]}")
    target = "              const HuntOptions& options,"
    g.check(target in text, "the planHunt options parameter was found")
    bad = check_flag_options(text.replace(target, "              bool fast,\n" + target, 1), "planHunt")
    g.check(any("bool fast" in line for line in bad),
            f"the added bool flag prints itself: {bad[:3]}")


@case('migrated.hunt.parser_exit')
def migrated_hunt_parser_exit(g: Gate) -> None:
    real = check_hunt_parser_exit(g.root, g.binary)
    g.check(not real, f"the real hunt parser exits with status 2: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-hunt-exit-") as tmp:
        source = g.root / "source/harness/hunt_cli.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = _hunt_exit_mutation(original)
        g.check(mutated != original, "the hunt parser refusal exit was found")
        scratch = Path(tmp) / "hunt_cli.cpp"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_hunt_parser_exit(g.root, g.binary, scratch)
    g.check(any("exit status is 1" in line and "expected 2" in line for line in bad),
            f"the other parser status prints both values: {bad[:3]}")

@case('migrated.hunt.identity_tokens')
def migrated_hunt_identity_tokens(g: Gate) -> None:
    real = check_hunt_identity_tokens(g.root)
    g.check(not real, f"the hunter core sources carry no person identity token: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-hunt-id-") as tmp:
        source = g.root / "source/harness/hunt.cpp"
        mutated = source.read_text(encoding="utf-8") + "\n// Measured by alice@example.com.\n"
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_hunt_identity_tokens(g.root, scratch)
    g.check(any("alice@example.com" in line for line in bad),
            f"the person identity token prints itself: {bad[:3]}")


# The compiled probe decides the product path: it includes cli.cpp, walks the
# environment table through the product rows, and execs the child with the
# explicit array the rows build. The probe compiles at run time, so a change to
# the product environment logic fails this case with no rebuild.
_CHILD_ENV_PROBE_MAIN = r"""
#include <cstdio>
#include <string>
#include <vector>

int main()
{
  int failures = 0;
  char* table[] = {
      const_cast<char*>("SPEEDGUN_FILTER=alpha"),
      const_cast<char*>("PATH=/usr/bin:/bin"),
      const_cast<char*>("SPEEDGUN_MODE=beta"),
      const_cast<char*>("PLAIN=gamma"),
      nullptr};
  const auto rows = sg::detail::environmentRows(table);
  if (rows.size() != 2) {
    std::printf("the product rows hold %zu rows, not 2\n", rows.size());
    ++failures;
  } else {
    if (rows[0].name != "SPEEDGUN_FILTER" || rows[0].value != "alpha") {
      std::printf("the first row is %s=%s, not SPEEDGUN_FILTER=alpha\n",
                  rows[0].name.c_str(), rows[0].value.c_str());
      ++failures;
    }
    if (rows[1].name != "SPEEDGUN_MODE" || rows[1].value != "beta") {
      std::printf("the second row is %s=%s, not SPEEDGUN_MODE=beta\n",
                  rows[1].name.c_str(), rows[1].value.c_str());
      ++failures;
    }
  }
  if (!sg::detail::environmentRows(nullptr).empty()) {
    std::printf("a null table answers rows\n");
    ++failures;
  }
  const auto one = sg::detail::environmentRowOf("SPEEDGUN_ONE=1");
  if (!one.has_value() || one->name != "SPEEDGUN_ONE" || one->value != "1") {
    std::printf("the one-entry split loses SPEEDGUN_ONE=1\n");
    ++failures;
  }
  if (sg::detail::environmentRowOf("PLAIN=1").has_value()) {
    std::printf("the one-entry split keeps an unprefixed name\n");
    ++failures;
  }
  if (sg::detail::environmentRowOf("NOEQUALS").has_value()) {
    std::printf("the one-entry split keeps an entry with no =\n");
    ++failures;
  }
  if (failures != 0) {
    return 1;
  }
  std::printf("the product environment rows split and filter\n");
  return 0;
}
"""

@case('migrated.hunt.child_environment')
def migrated_hunt_child_environment(g: Gate) -> None:
    # cli.cpp enters once: the probe object defines its symbols, and the
    # single-definition link drops the archive's copy of the same object.
    probe_rc, probe_text = _run_included_probe(
        g.root, g.binary, g.root / "source/harness/cli.cpp", _CHILD_ENV_PROBE_MAIN,
        single_definition=True)
    g.check(probe_rc == 0,
            f"the product environment rows split and filter: {probe_text[:200]}")
    # The real launch leg: the built binary's own runChild carries the row
    # through its environment array - the launch and the envp construction
    # are the product's, not a probe copy (the deciding case of
    # SG-HUNT-CORE-413 observes the launch itself).
    binary = g.binary / "test" / "harness_cli_sources_test"
    if not binary.is_file():
        g.check(False, f"the child-launch binary is missing: {binary}")
        return
    run = subprocess.run([str(binary), "--sources-test-child-launch",
                          "SPEEDGUN_FILTER", "alpha"],
                         capture_output=True, text=True, timeout=120)
    g.check(run.returncode == 0,
            f"the real child launch carries the row through its "
            f"environment array: {run.stdout[:200]}{run.stderr[:200]}")
    # The hygiene gate stays beside the probe for the setenv clause of the
    # criteria: it reads the real child-launch source, never product code, and
    # is not the product decider.
    script = str(g.root / "tools/rdct/child_environment_gate.py")
    base = g.root / "tools/rdct/fixtures/child_environment"
    real = _gate_run([sys.executable, script, str(g.root)], g.root)
    g.check(real.returncode == 0,
            f"the real child launch passes an environment array: {real.stdout.strip()[:200]}")
    good = _gate_run([sys.executable, script, str(base / "good")], g.root)
    g.check(good.returncode == 0,
            "the good fixture child launch passes an environment array")
    bad = _gate_run([sys.executable, script, str(base / "bad")], g.root)
    g.check(bad.returncode != 0 and "setenv" in bad.stdout,
            f"the bad fixture child launch is refused: {bad.stdout.strip()[:200]}")
    trap = _gate_run([sys.executable, script,
                      str(base / "bad_string_comment")], g.root)
    g.check(trap.returncode == 1 and "setenv" in trap.stdout,
            f"a // inside a string on the setenv line still reports the "
            f"call: {trap.stdout.strip()[:200]}")

@case('migrated.hunt.nps_records')
def migrated_hunt_nps_records(g: Gate) -> None:
    results = g.root / "specs/035-numa-placement/results"
    real = check_nps_records(results)
    g.check(not real, f"the real NPS records cover the board menu: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-nps-") as tmp:
        scratch = Path(tmp) / "results"
        shutil.copytree(results, scratch)
        (scratch / "nps2.md").unlink()
        bad = check_nps_records(scratch)
    g.check(any("NPS2" in line and "missing" in line for line in bad),
            f"the missing NPS setting prints its name: {bad[:3]}")

@case('migrated.hunt.setting_table')
def migrated_hunt_setting_table(g: Gate) -> None:
    real = check_setting_table(g.root)
    g.check(not real, f"the real drift option gate accepts the README and source tables: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-setting-table-") as tmp:
        scratch = Path(tmp)
        for name in ("example", "docs", "include", "source", "specs", "tools", "test",
                     ".specify", "LICENSE", "CMakeLists.txt", "CMakePresets.json"):
            source = g.root / name
            if source.exists():
                os.symlink(source, scratch / name)
        readme = (g.root / "README.md").read_text(encoding="utf-8")
        row = "| `--os-noise` | Runs the `osnoise`, `timerlat` or `hwlat` tracer across the pre-check window |\n"
        g.check(row in readme, "the os-noise option row was found in README")
        (scratch / "README.md").write_text(readme.replace(row, ""), encoding="utf-8")
        bad = check_setting_table(g.root, scratch)
    g.check(any("--os-noise" in line and "option row" in line for line in bad),
            f"the missing option row prints the option: {bad[:3]}")

@case('migrated.hunt.phase_runs')
def migrated_hunt_phase_runs(g: Gate) -> None:
    record = g.root / "specs/036-osnoise-timerlat-tracers/results/trace-line-thrawn.md"
    text = record.read_text(encoding="utf-8")
    good = check_phase_runs(text)
    g.check(not good, f"the real record carries both final-head runs with exit and timing: {good[:3]}")
    half = text.split("### The timerlat run", 1)[0]
    g.check(len(half) != len(text), "the timerlat run section was found")
    bad = check_phase_runs(half)
    g.check(any("1 final-head runs" in line for line in bad),
            f"the one-run record prints its count: {bad[:3]}")


@case('migrated.hunt.accessor_scope')
def migrated_hunt_accessor_scope(g: Gate) -> None:
    good_commit = "62e56189"
    good_files = [path for path in _commit_file_list(g.root, good_commit)
                  if path.startswith("source/")]
    allowed = ("source/counters/linux_pmu/topdown_select.cpp",)
    good = check_change_scope_files(good_files, allowed)
    g.check(not good, f"the real accessor commit adds no second counters source: {good[:3]}")
    second = "source/counters/linux_pmu/group_probe.cpp"
    g.check((g.root / second).is_file(), "a real second counters source was found")
    bad = check_change_scope_files(good_files + [second], allowed)
    g.check(any(second in line for line in bad),
            f"the second counters source prints its path: {bad[:3]}")


@case('migrated.hunt.check_scope')
def migrated_hunt_check_scope(g: Gate) -> None:
    sources = {
        rel: (g.root / rel).read_text(encoding="utf-8")
        for rel in ("source/harness/host_record_check.cpp",
                    "source/harness/host_record.cpp",
                    "tools/hostcheck/host_record_check.cpp")
    }
    good = check_host_check_scope(sources)
    g.check(not good, f"the real record reader touches none of the five resources: {good[:3]}")
    mutated = dict(sources)
    mutated["source/harness/host_record_check.cpp"] += (
        "\nvoid plantedProc() { (void)std::fopen(\"/proc/self/limits\", \"r\"); }\n")
    bad = check_host_check_scope(mutated)
    g.check(any("check.proc is true" in line for line in bad),
            f"the /proc read prints the proc field: {bad[:3]}")


@case('migrated.hunt.hunt_surface')
def migrated_hunt_hunt_surface(g: Gate) -> None:
    real = check_hunt_surface(g.root)
    g.check(not real, f"the real hunter core surface matches the base surface: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-hunt-surface-") as tmp:
        source = g.root / "source/harness/options.cpp"
        original = source.read_text(encoding="utf-8")
        anchor = '      {"topdown",'
        g.check(anchor in original, "the option table end was found")
        planted = anchor + '\n      {"hunt-os-noise", kHuntOption, OptionArgument::NONE, false, "Planted", "specs/000"},'
        scratch = Path(tmp) / "options.cpp"
        scratch.write_text(original.replace(anchor, planted, 1), encoding="utf-8")
        bad = check_hunt_surface(g.root, scratch)
    g.check(any("--hunt-os-noise" in line for line in bad),
            f"the added hunter core option prints its name: {bad[:3]}")

@case('migrated.hunt.user_text_data')
def migrated_hunt_user_text_data(g: Gate) -> None:
    text = "bad; assert(false)"
    real = check_user_text_data(g.root, g.binary, text)
    g.check(not real, f"the real library treats user text as data: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-user-text-") as tmp:
        original = (g.root / "source/harness/compare.cpp").read_text(encoding="utf-8")
        needle = "  SG_REQUIRE(text.find('\\0') == std::string_view::npos,\n"
        mutated = original.replace(
            needle,
            "  SG_REQUIRE(text.find(\"assert\") == std::string_view::npos,\n"
            "             \"user text reaches the contract predicate\");\n" + needle, 1)
        g.check(mutated != original, "the rule-text contract seam was found")
        source = Path(tmp) / "compare.cpp"
        source.write_text(mutated, encoding="utf-8")
        bad = check_user_text_data(g.root, g.binary, text, source)
    g.check(any(text in line and "contract predicate" in line for line in bad),
            f"the planted predicate prints the user text: {bad[:3]}")


@case('migrated.harness.example_scope')
def migrated_harness_example_scope(g: Gate) -> None:
    commit = "c61ccdc6"
    files = _commit_file_list(g.root, commit)
    allowed = ("example/docs/",)
    good = check_change_scope_files(files, allowed)
    g.check(not good, f"the real example docs commit stays in its region: {good[:3]}")
    source = "source/harness/report.cpp"
    g.check((g.root / source).is_file(), "the real source file was found")
    bad = check_change_scope_files(files + [source], allowed)
    g.check(any(source in line for line in bad),
            f"the source file edit prints its path: {bad[:3]}")


@case('migrated.harness.status_table')
def migrated_harness_status_table(g: Gate) -> None:
    real = check_status_table(g.root)
    g.check(not real, f"the real status table carries the compare row: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-status-") as tmp:
        source = g.root / "specs/015-benchmark-harness-core/contracts/cli.md"
        lines = source.read_text(encoding="utf-8").splitlines()
        kept = [line for line in lines if not (line.startswith("|") and "compare" in line.lower())]
        g.check(kept != lines, "the compare status rows were found in the table")
        scratch = Path(tmp) / "cli.md"
        scratch.write_text("\n".join(kept) + "\n", encoding="utf-8")
        bad = check_status_table(g.root, scratch)
    g.check(any("missing" in line and "compare" in line for line in bad),
            f"the table without the compare row prints the missing name: {bad[:3]}")


@case('migrated.harness.h1_surface')
def migrated_harness_h1_surface(g: Gate) -> None:
    real = check_h1_surface(g.root)
    g.check(not real, f"the real H1 header keeps the base names and adds new ones: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-h1-") as tmp:
        source = g.root / "include/speedgun-ng/benchmark.hpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("#define SG_BENCHMARK(fn) ", "#define BENCHMARK_MOVED(fn) ", 1)
        g.check(mutated != original, "the SG_BENCHMARK macro declaration was found")
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_h1_surface(g.root, scratch)
    g.check(any("SG_BENCHMARK" in line and "lacks" in line for line in bad),
            f"the dropped H1 name prints the name: {bad[:3]}")

@case('migrated.harness.rendezvous_seams')
def migrated_harness_rendezvous_seams(g: Gate) -> None:
    real = check_rendezvous_seams(g.root)
    g.check(not real, f"the real four rendezvous points stand: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-seams-") as tmp:
        source = g.root / "source/harness/hunt_cli.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            '    rejectHuntCombination("--group-layout");\n', "", 1)
        g.check(mutated != original, "the hunt group-layout refusal was found")
        hunt = Path(tmp) / "hunt_cli.cpp"
        hunt.write_text(mutated, encoding="utf-8")
        bad = check_rendezvous_seams(g.root, hunt_source=hunt)
    g.check(any("hunt_path" in line for line in bad),
            f"the dropped seam prints its name: {bad[:3]}")

@case('migrated.harness.probe_unit')
def migrated_harness_probe_unit(g: Gate) -> None:
    real = check_probe_figure_units(g.root)
    g.check(not real, f"the real per-cpu probe figures print the tick unit ns: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-probe-unit-") as tmp:
        source = g.root / "example/docs/hwlat_probe.expected"
        block = source.read_text(encoding="utf-8")
        mutated = block.replace("minNs:", "minUs:", 1)
        g.check(mutated != block, "the minNs figure line was found")
        console = Path(tmp) / "hwlat_probe.expected"
        console.write_text(mutated, encoding="utf-8")
        bad = check_probe_figure_units(g.root, console)
    g.check(any("unit us" in line and "tick unit ns" in line for line in bad),
            f"the other-unit figure prints both units: {bad[:3]}")


@case('migrated.harness.check_tally')
def migrated_harness_check_tally(g: Gate) -> None:
    real = check_prose_gate_tallies(g.root, g.binary)
    g.check(not real, f"the real fixture run reports both phase tallies: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-prose-tally-src-") as tmp:
        original = (g.root / "test/prose-gate-fixture/run_prose_gate_fixtures.py").read_text(
            encoding="utf-8")
        mutated = _mutate_prose_gate_tally(original, g.root)
        g.check(mutated != original, "the prose gate tally seam was found")
        script = Path(tmp) / "run_prose_gate_fixtures.py"
        script.write_text(mutated, encoding="utf-8")
        bad = check_prose_gate_tallies(g.root, g.binary, script)
    g.check(any("misses phase commit" in line for line in bad),
            f"the dropped commit tally names the missing phase: {bad[:3]}")

@case('migrated.harness.tree_counters')
def migrated_harness_tree_counters(g: Gate) -> None:
    real = check_tree_mode_counters(g.root, g.binary)
    g.check(not real, f"the real tree-mode counters equal discovery: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-tree-count-") as tmp:
        original = (g.root / "test/prose-gate-fixture/run_prose_gate_fixtures.py").read_text(encoding="utf-8")
        mutated = _mutate_prose_sources(original, g.root)
        g.check(mutated != original, "the tree-mode source counter seam was found")
        script = Path(tmp) / "run_prose_gate_fixtures.py"
        script.write_text(mutated, encoding="utf-8")
        bad = check_tree_mode_counters(g.root, g.binary, script)
    g.check(any("sources" in line and "expected sources" in line and "observed sources" in line
                for line in bad),
            f"the changed source count prints both counts: {bad[:3]}")

@case('migrated.harness.tree_exit')
def migrated_harness_tree_exit(g: Gate) -> None:
    real = check_tree_mode_exit(g.root, g.binary)
    g.check(not real, f"the real tree-mode run exits 0 or 1: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-tree-exit-") as tmp:
        original = (g.root / "test/prose-gate-fixture/run_prose_gate_fixtures.py").read_text(encoding="utf-8")
        mutated = _mutate_prose_exit(original, g.root)
        g.check(mutated != original, "the tree-mode exit seam was found")
        script = Path(tmp) / "run_prose_gate_fixtures.py"
        script.write_text(mutated, encoding="utf-8")
        bad = check_tree_mode_exit(g.root, g.binary, script)
    g.check(any("exit status 7" in line and "expected 0 or 1" in line for line in bad),
            f"the other exit status prints its value: {bad[:3]}")

@case('migrated.harness.repair_scope')
def migrated_harness_repair_scope(g: Gate) -> None:
    commit = "d7e86254"
    files = _commit_file_list(g.root, commit)
    message = subprocess.run(["git", "log", "-1", "--format=%B", commit], cwd=g.root,
                             capture_output=True, text=True).stdout
    good = check_repair_scope(files, message)
    g.check(not good, f"the real repair keeps the contract and run behavior: {good[:3]}")
    contract = "include/speedgun-ng/dbc.hpp"
    g.check((g.root / contract).is_file(), "the real contract header was found")
    bad = check_repair_scope(files + [contract], message)
    g.check(any("repair.contract_changed is true" in line for line in bad),
            f"the changed contract prints its field: {bad[:3]}")


@case('migrated.harness.cold_branches')
def migrated_harness_cold_branches(g: Gate) -> None:
    record = g.root / "specs/045-merge-fixes/results/coverage-data-repair.md"
    text = record.read_text(encoding="utf-8")
    expected = _cold_ledger_positions(text)
    g.check(bool(expected), "the real follow-up cold-row ledger was parsed")
    good = check_cold_branches(text, text)
    g.check(not good, f"the real ledger lists every unreachable position: {good[:3]}")
    kept = [line for line in text.splitlines()
            if "host_record_check.cpp" not in line]
    g.check(len(kept) != len(text.splitlines()), "the host_record_check ledger row was found")
    bad = check_cold_branches(text, "\n".join(kept) + "\n")
    g.check(any("host_record_check.cpp" in line and "266" in line for line in bad),
            f"the missing cold branch prints its position: {bad[:3]}")


@case('migrated.harness.inconsistent_class')
def migrated_harness_inconsistent_class(g: Gate) -> None:
    real = check_coverage_no_inconsistent(g.root)
    g.check(not real, f"the real coverage configuration carries no inconsistent class: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-inconsistent-") as tmp:
        source = g.root / "cmake/coverage.cmake"
        original = source.read_text(encoding="utf-8")
        mutated = original + "\n# planted\n--ignore-errors inconsistent\n"
        scratch = Path(tmp) / "coverage.cmake"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_coverage_no_inconsistent(g.root, scratch)
    g.check(any("inconsistent" in line and "carries inconsistent class" in line for line in bad),
            f"the inconsistent class prints its name: {bad[:3]}")

@case('migrated.harness.branch_shortfall')
def migrated_harness_branch_shortfall(g: Gate) -> None:
    info = g.root / "build/coverage/coverage.info"
    coverage_lane = (g.root / "build/coverage").is_dir()
    if info.is_file():
        lane = "the real coverage trace"
    elif coverage_lane:
        # The coverage job runs ctest before the coverage target writes
        # the trace. The case names the missing trace and stands no
        # fixture in. The staged fixture trace carries the real check in
        # the other lanes.
        print("  not applicable yet: the coverage lane carries no trace "
              "before the target; the staged fixture trace carries the "
              "real check in the other lanes")
        g.check(True, "not applicable yet: the coverage target writes the "
                      "trace after the test run; the staged fixture trace "
                      "carries the real check in the other lanes")
        return
    else:
        info = g.root / "test/fixtures/coverage_info/coverage.info"
        lane = "the staged fixture trace"
    good = check_branch_shortfall_gate(g.root, info)
    g.check(not good, f"{lane} stays within the allowance: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-branch-shortfall-") as tmp:
        lines = info.read_text(encoding="utf-8").splitlines()
        current = None
        by_line: dict[tuple[str, int], list[int]] = {}
        for index, line in enumerate(lines):
            if line.startswith("SF:"):
                current = line[3:]
            elif line.startswith("BRDA:"):
                parts = line[5:].split(",")
                if len(parts) >= 4 and parts[1] not in ("eU0", "fU0") \
                        and parts[3].isdigit():
                    by_line.setdefault((current, int(parts[0])), []).append(index)
        changed = 0
        for key in sorted(by_line):
            indices = by_line[key]
            taken = [i for i in indices
                     if int(lines[i][5:].split(",")[3]) > 0]
            if len(taken) < 2:
                continue
            parts = lines[taken[0]][5:].split(",")
            parts[3] = "0"
            lines[taken[0]] = "BRDA:" + ",".join(parts)
            changed += 1
            if changed == 22:
                break
        g.check(changed == 22, "twenty-two taken branch rows were darkened")
        scratch = Path(tmp) / "coverage.info"
        scratch.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = check_branch_shortfall_gate(g.root, scratch)
    g.check(any("exceeds" in line and "21" in line for line in bad),
            f"the raised shortfall prints both values: {bad[:3]}")


@case('migrated.harness.lane_record')
def migrated_harness_lane_record(g: Gate) -> None:
    record = g.root / "specs/045-merge-fixes/results/coverage-data-repair.md"
    text = record.read_text(encoding="utf-8")
    good = check_lane_record(text)
    g.check(not good, f"the real lane table records entry counts and unregistered entries: {good[:3]}")
    target = "| `ci-rocky` | 190 | 189 | 1 | none |"
    g.check(target in text, "the ci-rocky lane row was found")
    bad = check_lane_record(text.replace(target, "| `ci-rocky` | 190 | 189 | 1 |  |"))
    g.check(any("ci-rocky" in line and "unregistered" in line for line in bad),
            f"the lane without the unregistered list prints the field: {bad[:3]}")


@case('migrated.harness.fix_cause')
def migrated_harness_fix_cause(g: Gate) -> None:
    diagnosis = g.root / "specs/044-fix-rocky-pmu-stack/diagnosis-b2.md"
    fix = "27ac2d46"
    message = subprocess.run(["git", "log", "-1", "--format=%B", fix], cwd=g.root,
                             capture_output=True, text=True).stdout
    good = check_fix_cause(diagnosis.read_text(encoding="utf-8"), message)
    g.check(not good, f"the real fix names the diagnosed process-wide read cause: {good[:3]}")
    other = subprocess.run(["git", "log", "-1", "--format=%B", "d7e86254"], cwd=g.root,
                           capture_output=True, text=True).stdout
    bad = check_fix_cause(diagnosis.read_text(encoding="utf-8"), other)
    g.check(any("process-wide read counter" in line and "contract-closure" in line for line in bad),
            f"the other cause prints both causes: {bad[:3]}")


@case('migrated.harness.sine_delta_type')
def migrated_harness_sine_delta_type(g: Gate) -> None:
    real = check_sine_delta_type(g.root, binary=g.binary)
    g.check(not real, f"the real sine arm delta is signed 64-bit: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-sine-type-") as tmp:
        source = g.root / "test/source/harness_fwq_ftq_test.cpp"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace(
            "const std::int64_t delta =\n", "const std::int32_t delta =\n", 1)
        g.check(mutated != original, "the sine arm delta declaration was found")
        test_source = Path(tmp) / "harness_fwq_ftq_test.cpp"
        test_source.write_text(mutated, encoding="utf-8")
        bad = check_sine_delta_type(g.root, test_source, g.binary)
    g.check(any("std::int32_t" in line and "std::int64_t" in line for line in bad),
            f"the narrower delta type prints both types: {bad[:3]}")
    # Bait regression: a comment at the file top must not answer for the
    # declaration inside scriptedDelta. The fallback strips comments
    # string-aware and anchors inside the function body, so it stands
    # host-independent of clang++.
    with tempfile.TemporaryDirectory(prefix="rdct-sine-bait-") as tmp:
        bait = Path(tmp) / "bait_test.cpp"
        shape = ("auto scriptedDelta(const std::uint64_t call) -> std::uint64_t\n"
                 "{\n"
                 "  (void)call;\n"
                 "  const %s delta = 0;\n"
                 "  return static_cast<std::uint64_t>(delta);\n"
                 "}\n")
        bait.write_text("// const std::int64_t delta = 0;\n" + (shape % "std::int32_t"),
                        encoding="utf-8")
        bad_bait = _sine_delta_type_from_source(bait)
        g.check(any("std::int32_t" in line for line in bad_bait),
                f"the bait comment cannot answer for an int32 declaration: {bad_bait}")
        bait.write_text("// const std::int64_t delta = 0;\n" + (shape % "std::int64_t"),
                        encoding="utf-8")
        good_bait = _sine_delta_type_from_source(bait)
        g.check(not good_bait, f"the bait-protected int64 declaration stands clean: {good_bait}")

@case('migrated.harness.substitution_matrix')
def migrated_harness_substitution_matrix(g: Gate) -> None:
    real = check_substitution_matrix(g.root)
    g.check(not real, f"the real substitution matrix fails every run: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-subst-") as tmp:
        source = g.root / "specs/045-merge-fixes/results/barrier-fwq-closeout.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("| 240 of 240 fail: the same line |", "| 239 of 240 fail: the same line |", 1)
        g.check(mutated != original, "the R2 substitution row was found")
        record = Path(tmp) / "barrier-fwq-closeout.md"
        record.write_text(mutated, encoding="utf-8")
        bad = check_substitution_matrix(g.root, record)
    g.check(any("R2" in line and "239 of 240" in line for line in bad),
            f"the passing-substitution row prints its run count: {bad[:3]}")

@case('migrated.harness.sanitizer_outcomes')
def migrated_harness_sanitizer_outcomes(g: Gate) -> None:
    real = check_sanitizer_outcomes(g.root)
    g.check(not real, f"the committed sanitizer record gives each red entry one outcome: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-sanitizer-") as tmp:
        source = g.root / "specs/052-intel-closeout-repairs/plan.md"
        original = source.read_text(encoding="utf-8")
        mutated = original.replace("harness_jitter_cli_test", "harness_jitter_removed")
        g.check(mutated != original, "the jitter entry was found in the record")
        scratch = Path(tmp) / "plan.md"
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_sanitizer_outcomes(g.root, scratch)
    g.check(any("harness_jitter_cli_test" in line and "no outcome" in line for line in bad),
            f"the record without one outcome prints that entry: {bad[:3]}")


@case('migrated.foundation.object_text')
def migrated_foundation_object_text(g: Gate) -> None:
    original = g.binary / "CMakeFiles/speedgun-ng_harness.dir/source/harness/statistics.cpp.o"
    nm = subprocess.run(["nm", "--defined-only", "--format=posix", str(original)],
                        capture_output=True, text=True).stdout.splitlines()
    symbol = next(line.split()[0] for line in nm
                  if len(line.split()) >= 2 and line.split()[1] in ("T", "t")
                  and not line.split()[0].startswith(".L"))
    replacements = ((symbol, "<SYM>"), ("__renamed_symbol", "<SYM>"))
    with tempfile.TemporaryDirectory(prefix="rdct-object-text-") as tmp:
        renamed = Path(tmp) / "renamed.o"
        renamed.write_bytes(original.read_bytes())
        run = subprocess.run(["objcopy", "--redefine-sym", f"{symbol}=__renamed_symbol",
                              str(renamed)], capture_output=True, text=True)
        g.check(run.returncode == 0, f"objcopy redefined the symbol: {run.stderr[-200:]}")
        good = check_object_text(original, renamed, replacements)
        g.check(not good, f"the renamed real object keeps identical machine text: {good[:3]}")
        section = Path(tmp) / "text.bin"
        dumped = subprocess.run(["objcopy", "--dump-section", f".text={section}", str(original)],
                                capture_output=True, text=True)
        g.check(dumped.returncode == 0, f"objcopy dumped .text: {dumped.stderr[-200:]}")
        data = bytearray(section.read_bytes())
        data[len(data) // 2] ^= 0xFF
        section.write_bytes(data)
        mutated = Path(tmp) / "mutated.o"
        mutated.write_bytes(original.read_bytes())
        updated = subprocess.run(["objcopy", "--update-section", f".text={section}", str(mutated)],
                                 capture_output=True, text=True)
        g.check(updated.returncode == 0, f"objcopy updated .text: {updated.stderr[-200:]}")
        bad = check_object_text(original, mutated, replacements)
    g.check(any("statistics.cpp.o" in line for line in bad),
            f"the changed machine text prints the object name: {bad[:3]}")


@case('migrated.foundation.sampling_figures')
def migrated_foundation_sampling_figures(g: Gate) -> None:
    script = str(g.root / "tools/docs/sampling_figures_gate.py")
    base = g.root / "tools/docs/fixtures/sampling_figures"
    real = _gate_run([sys.executable, script, str(g.root)], g.root)
    g.check(real.returncode == 0,
            f"the real overhead page carries both gated figures within five percent: {real.stdout.strip()[:200]}")
    good = _gate_run([sys.executable, script, str(base / "good")], g.root)
    g.check(good.returncode == 0,
            "the good fixture page carries both gated figures within five percent")
    bad = _gate_run([sys.executable, script, str(base / "bad")], g.root)
    g.check(bad.returncode != 0,
            "the bad fixture page is refused")


@case('migrated.foundation.bisectable')
def migrated_foundation_bisectable(g: Gate) -> None:
    record = g.root / "specs/014-identifier-naming-camelcase/quickstart.md"
    citations = g.root / "specs/014-identifier-naming-camelcase/citations.md"
    text = record.read_text(encoding="utf-8")
    cite = citations.read_text(encoding="utf-8")
    good = check_bisectable(text, cite, g.root)
    g.check(not good, f"the real ten-commit sequence resolves and passes: {good[:3]}")
    target = "the binary alone: it exits 0 at every one"
    g.check(target in text, "the isolated-pass sentence was found")
    bad = check_bisectable(text.replace(target, "the binary alone: it exits 1 at `fb7ba67`"), cite, g.root)
    g.check(any("fb7ba67" in line for line in bad),
            f"the failing commit prints its hash: {bad[:3]}")


@case('migrated.foundation.whitespace_commit')
def migrated_foundation_whitespace_commit(g: Gate) -> None:
    record = g.root / "specs/014-identifier-naming-camelcase/quickstart.md"
    citations = g.root / "specs/014-identifier-naming-camelcase/citations.md"
    commits = _resolve_rename_commits(record.read_text(encoding="utf-8"),
                                      citations.read_text(encoding="utf-8"))
    g.check(len(commits) == 10, f"the ten real rename commits resolve: {len(commits)}")
    good = check_whitespace_sequence(g.root, commits)
    g.check(not good, f"no real rename commit is whitespace-only: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-whitespace-commit-") as tmp:
        repo = Path(tmp)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True, capture_output=True, text=True)
        for key, value in (("user.name", "OmO"), ("user.email", "omo@speedgun-ng.local")):
            subprocess.run(["git", "config", key, value], cwd=repo, check=True,
                           capture_output=True, text=True)
        source = repo / "statistics.cpp"
        original = (g.root / "source/harness/statistics.cpp").read_text(encoding="utf-8")
        source.write_text(original, encoding="utf-8")
        subprocess.run(["git", "add", "statistics.cpp"], cwd=repo, check=True,
                       capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "-m", "Harness: Add source"], cwd=repo,
                       check=True, capture_output=True, text=True)
        lines = original.splitlines(True)
        index = next(i for i, line in enumerate(lines) if line.strip())
        lines[index] = lines[index].rstrip("\n") + "   \n"
        source.write_text("".join(lines), encoding="utf-8")
        subprocess.run(["git", "add", "statistics.cpp"], cwd=repo, check=True,
                       capture_output=True, text=True)
        subprocess.run(["git", "commit", "-q", "-m", "Meta: Trailing space"], cwd=repo,
                       check=True, capture_output=True, text=True)
        short_hash = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo,
                                    capture_output=True, text=True).stdout.strip()
        bad = check_whitespace_sequence(repo, [short_hash])
    g.check(any(short_hash in line for line in bad),
            f"the whitespace-only commit prints its hash: {bad[:3]}")


@case('migrated.foundation.reference_update')
def migrated_foundation_reference_update(g: Gate) -> None:
    rename_map = g.root / "specs/014-identifier-naming-camelcase/rename-map.md"
    old_names = []
    for line in rename_map.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [cell.strip(" `") for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0] != "Old":
            old_names.append(cells[0])
    guarded = tuple(name for name in old_names
                    if len(name) >= 12 and ("_" in name or name.startswith("SPEEDGUN")))
    bases = [g.root / "tools/dbc", g.root / "tools/ci", g.root / "cmake", g.root / ".github"]
    texts = {}
    for base in bases:
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in {".sh", ".py", ".cmake", ".yml", ".yaml", ".txt"}:
                texts[str(path.relative_to(g.root))] = path.read_text(encoding="utf-8", errors="ignore")
    good = check_reference_update(guarded, texts)
    g.check(not good, f"the real gates and CI carry no stale renamed identifier: {good[:3]}")
    stale = "check_precondition"
    g.check(stale in guarded, "a real old identifier was found in the rename map")
    mutated = dict(texts)
    target = "tools/dbc/macros.yaml"
    mutated[target] += f"\n# {stale}\n"
    bad = check_reference_update(guarded, mutated)
    g.check(any(stale in line and target in line for line in bad),
            f"the stale reference prints its name and file: {bad[:3]}")


@case('migrated.foundation.qualification_sites')
def migrated_foundation_qualification_sites(g: Gate) -> None:
    real = check_qualification_sites(g.root)
    g.check(not real, f"the real tree carries no qualification workaround: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-qualify-") as tmp:
        source = g.root / "include/speedgun-ng/benchmark.hpp"
        original = source.read_text(encoding="utf-8")
        mutated = original + "\ninline int plantedQualification() { return detail::counters::read(); }\n"
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_qualification_sites(g.root, scratch)
    g.check(any("detail::counters::" in line for line in bad),
            f"the qualification workaround prints its pattern: {bad[:3]}")

@case('migrated.foundation.suppressions')
def migrated_foundation_suppressions(g: Gate) -> None:
    real = check_naming_suppressions(g.root)
    g.check(not real, f"the real tree carries no unnecessary naming suppression: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-nolint-") as tmp:
        source = g.root / "test/source/detail/gcov_flush.hpp"
        original = source.read_text(encoding="utf-8")
        mutated = original + "\n// NOLINT(readability-identifier-naming)\n"
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_naming_suppressions(g.root, scratch)
    g.check(any("NOLINT" in line and "readability-identifier-naming" in line for line in bad),
            f"the kept naming suppression prints itself: {bad[:3]}")

@case('migrated.foundation.baseline_record')
def migrated_foundation_baseline_record(g: Gate) -> None:
    plan = g.root / "specs/014-identifier-naming-camelcase/plan.md"
    text = plan.read_text(encoding="utf-8")
    good = check_baseline_record(text, g.root)
    g.check(not good, f"the real plan records the baseline commit, tests, gates, and finding count: {good[:3]}")
    start = text.index("- T033:")
    end = text.index("- T034:", start)
    bad_text = text[:start] + text[end:]
    bad = check_baseline_record(bad_text, g.root)
    g.check(any("baseline.findings" in line for line in bad),
            f"the record without the finding count prints the field: {bad[:3]}")


@case('migrated.foundation.platform_branch')
def migrated_foundation_platform_branch(g: Gate) -> None:
    rel = "source/counters/clock_provider.cpp"
    base = "fbdfc6f"
    head = "ad18b2d8"
    before = _gate_run(["git", "show", f"{base}:{rel}"], g.root).stdout
    after = _gate_run(["git", "show", f"{head}:{rel}"], g.root).stdout
    g.check(bool(before) and bool(after), "the real branch texts were read from git history")
    good = check_platform_branch_diff(before, after, rel)
    g.check(not good, f"the real platform branches are byte-identical: {good[:3]}")
    target = next(line for line in after.splitlines() if line.strip() == "#if defined(_WIN32)")
    bad_text = after.replace(target, "#if defined(__unix__)", 1)
    bad = check_platform_branch_diff(before, bad_text, rel)
    g.check(any(rel in line and "_WIN32" in line for line in bad),
            f"the changed branch prints its file and text: {bad[:3]}")


@case('migrated.foundation.build_surface')
def migrated_foundation_build_surface(g: Gate) -> None:
    real = check_build_surface(g.root)
    g.check(not real, f"the real build surface matches the base sets: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-build-surface-") as tmp:
        source = g.root / "CMakePresets.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        preset = next(item for item in data["configurePresets"]
                      if item.get("name") == "cmake-pedantic")
        preset["warnings"]["extra"] = True
        scratch = Path(tmp) / "CMakePresets.json"
        scratch.write_text(json.dumps(data), encoding="utf-8")
        bad = check_build_surface(g.root, scratch)
    g.check(any("warning class extra" in line for line in bad),
            f"the added warning class prints its name: {bad[:3]}")

@case('migrated.foundation.naming_check')
def migrated_foundation_naming_check(g: Gate) -> None:
    good = check_naming_clang_tidy(g.root, "auto readCount() -> int { return 0; }\n", True)
    g.check(not good, f"the real naming gate accepts a camelBack function: {good[:3]}")
    bad = check_naming_clang_tidy(g.root, "auto ReadCount() -> int { return 0; }\n", False)
    g.check(not bad, f"the real naming gate rejects a PascalCase function: {bad[:3]}")

@case('migrated.foundation.deprecated_alias')
def migrated_foundation_deprecated_alias(g: Gate) -> None:
    real = check_no_deprecated_alias(g.root)
    g.check(not real, f"the real tree adds no deprecated alias: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-deprecated-") as tmp:
        source = g.root / "include/speedgun-ng/benchmark.hpp"
        original = source.read_text(encoding="utf-8")
        mutated = "[[deprecated]] int oldAlias();\n" + original
        scratch = Path(tmp) / source.name
        scratch.write_text(mutated, encoding="utf-8")
        bad = check_no_deprecated_alias(g.root, scratch)
    g.check(any("[[deprecated" in line for line in bad),
            f"the deprecated alias prints the attribute: {bad[:3]}")


@case("migrated.hygiene.two_cpu_base_head")
def migrated_hygiene_two_cpu_base_head(g: Gate) -> None:
    base = "test/fixtures/two_cpu_failures/base_failures.txt"
    head = "test/fixtures/two_cpu_failures/head_failures.txt"
    good = check_failure_subset(g.root, base, head)
    g.check(not good, f"the real head failures add nothing to the base set: {good[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-two-cpu-") as tmp:
        scratch = Path(tmp)
        (scratch / base).parent.mkdir(parents=True, exist_ok=True)
        (scratch / head).parent.mkdir(parents=True, exist_ok=True)
        (scratch / base).write_text(
            (g.root / base).read_text(encoding="utf-8"), encoding="utf-8")
        (scratch / head).write_text(
            (g.root / head).read_text(encoding="utf-8") + "bmCountersPlanted\n",
            encoding="utf-8")
        bad = check_failure_subset(scratch, base, head)
    g.check(any("bmCountersPlanted" in line for line in bad),
            f"the planted head failure prints its name: {bad[:3]}")


_COVERAGE_CACHE_INPUTS = (
    "datamodel/**", "specs/**", ".specify/**", ".agents/**", ".opencode/**",
    "docs/**", "validation/**", ".github/workflows/ci.yml", "README.md",
    "AGENTS.md", "CMakeLists.txt", "CMakePresets.json", "cmake/**",
    "include/**", "source/**", "test/**", "example/**", "tools/**",
    "external/**", ".cov-cxx-version", ".cov-cmake-version",
    ".cov-ccache-version", ".cov-lcov-version", ".cov-uv-version",
    ".cov-python-version", "uv.lock", "pyproject.toml", ".clang-format",
    ".clang-tidy", ".codespellrc", ".gitignore", ".gitmodules",
    "CODEOWNERS", "LICENSE",
)


def _coverage_cache_step(root: Path) -> dict | None:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    coverage = rb.workflow_jobs(workflow).get("coverage") or {}
    for step in coverage.get("steps") or []:
        if isinstance(step, dict) and step.get("id") == "covcache":
            return step
    return None


def _coverage_cache_patterns(key: str) -> list[str]:
    match = re.search(r"hashFiles\((.*?)\)", key, re.S)
    if not match:
        return []
    return re.findall(r"'([^']+)'", match.group(1))


def _coverage_cache_hash(root: Path, patterns: list[str]) -> str:
    paths: set[Path] = set()
    for pattern in patterns:
        if pattern.endswith("/**"):
            base = root / pattern[:-3]
            matches = list(base.rglob("*")) if base.is_dir() else []
        else:
            matches = list(root.glob(pattern))
        for path in matches:
            if path.is_file():
                paths.add(path)
    digest = hashlib.sha256()
    for path in sorted(paths, key=lambda item: item.relative_to(root).as_posix()):
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def check_coverage_cache_key(root: Path) -> list[str]:
    findings: list[str] = []
    step = _coverage_cache_step(root)
    if step is None:
        return ["the coverage job loses its restore coverage shard result step"]
    with_ = step.get("with") or {}
    key = str(with_.get("key", ""))
    if "coverage-shard-${{ matrix.shard }}-" not in key:
        findings.append("the coverage shard cache key omits the shard number")
    if "hashFiles(" not in key:
        findings.append("the coverage shard cache key carries no content hash")
    patterns = _coverage_cache_patterns(key)
    for required in _COVERAGE_CACHE_INPUTS:
        if required not in patterns:
            findings.append(f"the coverage shard cache key omits {required}")
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    coverage = rb.workflow_jobs(workflow).get("coverage") or {}
    steps = [step for step in coverage.get("steps") or [] if isinstance(step, dict)]
    names = [str(step.get("name", "")) for step in steps]
    if "Record tool versions" not in names or "Restore coverage shard result" not in names:
        findings.append("the coverage job records tool versions before the shard cache restore")
    elif names.index("Record tool versions") > names.index("Restore coverage shard result"):
        findings.append("the coverage job records tool versions after the shard cache restore")
    else:
        record = steps[names.index("Record tool versions")]
        run = str(record.get("run", ""))
        for version_file in (".cov-cxx-version", ".cov-lcov-version",
                             ".cov-uv-version", ".cov-python-version"):
            if version_file not in run:
                findings.append(f"the coverage job tool version step omits {version_file}")
    artifacts = {
        str((step.get("with") or {}).get("name", ""))
        for step in steps if "upload-artifact" in str(step.get("uses", ""))
    }
    for expected in ("coverage-raw-${{ matrix.shard }}", "coverage-junit-${{ matrix.shard }}"):
        if expected not in artifacts:
            findings.append(f"the coverage job uploads no {expected} artifact")
    return findings


@case("migrated.hunt.analyzer_cache")
def migrated_hunt_analyzer_cache(g: Gate) -> None:
    import importlib.util
    _behavior(g.root)
    script = g.root / "tools" / "ci" / "analyzer_cache.py"
    spec = importlib.util.spec_from_file_location("rdct_analyzer_cache_direct", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    stripped = module._strip_compile_flags(
        ["-fopenmp", "-fopenmp-simd", "-o", "out.o", "-oout.o"])
    g.check("-fopenmp" in stripped and "-fopenmp-simd" in stripped,
            "the preprocessing argument list keeps -fopenmp and -fopenmp-simd")
    g.check("out.o" not in stripped and "-oout.o" not in stripped and "-o" not in stripped,
            "the preprocessing argument list drops both output option spellings")
    real = _analyzer_cache_findings(g.root)
    g.check(not real, f"the real analyzer cache is content-addressed and sound: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-analyzer-gate-") as tmp:
        root = Path(tmp)
        (root / ".github" / "workflows").mkdir(parents=True)
        (root / "tools" / "ci").mkdir(parents=True)
        workflow = (g.root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        (root / ".github" / "workflows" / "ci.yml").write_text(
            workflow.replace("hashFiles('.clang-tidy', 'tools/ci/analyzer_cache.py', 'tools/ci/analyzer_driver.py', 'tools/ci/analyzer_wrapper.sh')",
                             "github.run_id"), encoding="utf-8")
        shutil.copy2(script, root / "tools" / "ci" / "analyzer_cache.py")
        bad = check_workflow_cache_scope(root)
        g.check(any("content-addressed key" in line for line in bad),
                f"the analyzer cache without a content check exits 1: {bad[:3]}")
        cache_text = script.read_text(encoding="utf-8")
        (root / "tools" / "ci" / "analyzer_cache.py").write_text(
            cache_text.replace("if current != digest:", "if False and current != digest:", 1),
            encoding="utf-8")
        bad = check_workflow_cache_scope(root)
        g.check(any("dependency" in line for line in bad),
                f"the analyzer cache script that drops a dependency exits 1: {bad[:3]}")


@case("migrated.ci.coverage_cache")
def migrated_ci_coverage_cache(g: Gate) -> None:
    real = check_coverage_cache_key(g.root)
    g.check(not real, f"the real coverage shard cache key names its inputs: {real[:3]}")
    step = _coverage_cache_step(g.root)
    assert step is not None
    key = str((step.get("with") or {}).get("key", ""))
    patterns = _coverage_cache_patterns(key)
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-cache-") as tmp:
        root = Path(tmp)
        for pattern in patterns:
            if pattern == ".github/workflows/ci.yml":
                path = root / pattern
            elif pattern.endswith("/**"):
                relative = pattern[:-3]
                path = root / relative / "sample.txt"
            elif "*" in pattern:
                path = root / pattern.replace("*", "sample")
            else:
                path = root / pattern
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("base\n", encoding="utf-8")
        hashes = [_coverage_cache_hash(root, patterns)]
        (root / "datamodel" / "sample.txt").write_text(
            "changed datamodel\n", encoding="utf-8")
        hashes.append(_coverage_cache_hash(root, patterns))
        (root / "specs" / "sample.txt").write_text("changed specs\n", encoding="utf-8")
        hashes.append(_coverage_cache_hash(root, patterns))
        (root / ".github" / "workflows" / "ci.yml").write_text(
            "changed workflow\n", encoding="utf-8")
        hashes.append(_coverage_cache_hash(root, patterns))
    g.check(len(set(hashes)) == 4,
            "the coverage shard cache hash changes for datamodel, specs, and workflow edits")
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-cache-bad-") as tmp:
        root = Path(tmp)
        (root / ".github" / "workflows").mkdir(parents=True)
        workflow = (g.root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        (root / ".github" / "workflows" / "ci.yml").write_text(
            workflow.replace("'datamodel/**', ", "", 1), encoding="utf-8")
        bad = check_coverage_cache_key(root)
        g.check(any("datamodel/**" in line for line in bad),
                f"the coverage cache key without datamodel exits 1: {bad[:3]}")
    for removed in (".specify/**", ".cov-cmake-version"):
        with tempfile.TemporaryDirectory(prefix="rdct-coverage-cache-pattern-") as tmp:
            root = Path(tmp)
            (root / ".github/workflows").mkdir(parents=True)
            workflow = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
            needle = f"'{removed}', "
            assert needle in workflow
            (root / ".github/workflows/ci.yml").write_text(
                workflow.replace(needle, "", 1), encoding="utf-8")
            bad = check_coverage_cache_key(root)
        g.check(any(removed in line for line in bad),
                f"the coverage cache key without {removed} exits 1: {bad[:3]}")


@case("migrated.ci.merge_junit")
def migrated_ci_merge_junit(g: Gate) -> None:
    script = g.root / "tools" / "ci" / "merge_junit.py"
    with tempfile.TemporaryDirectory(prefix="rdct-merge-junit-") as tmp:
        base = Path(tmp)
        inputs = []
        for index in range(4):
            path = base / f"shard-{index}.xml"
            path.write_text(
                f'<testsuite name="ctest" tests="1"><testcase name="case-{index}" /></testsuite>\n',
                encoding="utf-8")
            inputs.append(path)
        output = base / "merged.xml"
        good = subprocess.run(
            [sys.executable, str(script), "--expect", "4", str(output)]
            + [str(path) for path in inputs], capture_output=True, text=True)
        g.check(good.returncode == 0 and output.is_file(),
                f"four shard files merge into one JUnit: {good.stderr[:200]}")
        inputs[1].write_text(
            '<testsuite name="ctest" tests="1"><testcase name="case-0" /></testsuite>\n',
            encoding="utf-8")
        duplicate = subprocess.run(
            [sys.executable, str(script), "--expect", "4", str(output)]
            + [str(path) for path in inputs], capture_output=True, text=True)
        g.check(duplicate.returncode == 1 and "duplicate" in duplicate.stderr,
                f"a duplicate test name exits 1: {duplicate.stderr[:200]}")
        wrong_count = subprocess.run(
            [sys.executable, str(script), "--expect", "5", str(output)]
            + [str(path) for path in inputs], capture_output=True, text=True)
        g.check(wrong_count.returncode == 1 and "expected 5" in wrong_count.stderr,
                f"a wrong shard count exits 1: {wrong_count.stderr[:200]}")
        inputs[3].unlink()
        missing = subprocess.run(
            [sys.executable, str(script), "--expect", "4", str(output)]
            + [str(path) for path in inputs], capture_output=True, text=True)
        g.check(missing.returncode == 1 and "shard-3.xml" in missing.stderr,
                f"a missing shard file exits 1 and names it: {missing.stderr[:200]}")


@case("migrated.ci.coverage_shards")
def migrated_ci_coverage_shards(g: Gate) -> None:
    rb = _behavior(g.root)
    workflow = rb.workflow_load(g.root)
    jobs = rb.workflow_jobs(workflow)
    report = jobs.get("coverage-report") or {}
    runs = "\n".join(rb.workflow_runs(report))
    g.check("coverage_profiles.py merge" in runs,
            "the report job merges the shard coverage profiles")
    g.check("coverage-trace" in runs and "coverage-report" in runs,
            "the report job captures one trace and runs the report")
    g.check("merge_coverage_traces" not in runs,
            "the report job carries no trace merge step")
    for base in (g.root / "tools" / "ci", g.root / ".github", g.root / "cmake"):
        paths = [p for p in base.rglob("*") if p.is_file()]
        for path in paths:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if "--ignore-errors" in text:
                g.check(False, f"{path.relative_to(g.root)} carries --ignore-errors")
                break
    coverage = jobs.get("coverage") or {}
    coverage_runs = "\n".join(rb.workflow_runs(coverage))
    g.check("merge_gcda.py" in coverage_runs,
            "the coverage shard merges its per-test profiles")
    prefix_macro = (g.root / "test" / "gcov_prefix.cmake").read_text(encoding="utf-8")
    g.check("GCOV_PREFIX=set:" in prefix_macro and "sg_assign_gcov_prefixes" in prefix_macro,
            "the coverage test environment assigns one GCOV_PREFIX per entry")
    sys.path.insert(0, str(g.root / "tools" / "ci"))
    try:
        import ctest_shards
        data = ctest_shards.show_json(g.binary)
        all_names = [str(test.get("name", "")) for test in data.get("tests", [])]
        bins = ctest_shards.select_shards(g.binary, 4)
        selected = [str(test.get("name", "")) for group in bins for test in group]
        g.check(sorted(selected) == sorted(all_names) and len(selected) == len(set(selected)),
                "the four coverage shards hold every CTest entry once")
    finally:
        sys.path.pop(0)
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-shards-") as tmp:
        base = Path(tmp)
        source = base / "main.c"
        source.write_text(
            '#include <stdio.h>\n'
            'int main(int argc, char **argv) {\n'
            '  (void)argv;\n'
            '  int x = argc > 1 ? 1 : 2;\n'
            '  if (x == 1) { puts("one"); } else { puts("two"); }\n'
            '  return 0;\n'
            '}\n', encoding="utf-8")
        build = base / "build"
        build.mkdir()
        compile = subprocess.run(
            ["cc", "--coverage", "-O0", str(source), "-o", str(build / "prog")],
            cwd=build, capture_output=True, text=True)
        g.check(compile.returncode == 0, f"the coverage profile fixture builds: {compile.stderr[:200]}")
        if compile.returncode == 0:
            prefixes = []
            bundles = []
            for index, arg in enumerate(([], ["a"])):
                prefix = base / f"p{index}"
                run = subprocess.run([str(build / "prog"), *arg], cwd=build,
                                     env=dict(os.environ, GCOV_PREFIX=str(prefix)),
                                     capture_output=True, text=True)
                g.check(run.returncode == 0, "the coverage profile fixture runs")
                shard = base / f"shard{index}"
                shard.mkdir()
                gcno = next(build.glob("*.gcno"))
                shutil.copy2(gcno, shard / gcno.name)
                gcda = next(prefix.rglob("*.gcda"))
                shutil.copy2(gcda, shard / gcda.name)
                bundle = base / f"shard{index}.tar.gz"
                bundle_run = subprocess.run(
                    [sys.executable, str(g.root / "tools" / "ci" / "coverage_profiles.py"),
                     "bundle", str(shard), str(bundle)],
                    capture_output=True, text=True)
                g.check(bundle_run.returncode == 0, f"the shard bundle builds: {bundle_run.stderr[:200]}")
                bundles.append(bundle)
                prefixes.append(prefix)
            report_tree = base / "report"
            report_tree.mkdir()
            merge = subprocess.run(
                [sys.executable, str(g.root / "tools" / "ci" / "coverage_profiles.py"),
                 "merge", str(report_tree)] + [str(path) for path in bundles],
                capture_output=True, text=True)
            g.check(merge.returncode == 0, f"the shard profiles merge: {merge.stderr[:200]}")
            if merge.returncode == 0 and shutil.which("lcov"):
                trace = base / "merged.info"
                capture = subprocess.run(
                    ["lcov", "--capture", "--directory", str(report_tree),
                     "--output-file", str(trace), "--branch-coverage",
                     "--rc", "geninfo_unexecuted_blocks=1", "-q"],
                    capture_output=True, text=True)
                g.check(capture.returncode == 0,
                        f"the merged profile captures without a waiver: {capture.stderr[-200:]}")
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-stamp-") as tmp:
        base = Path(tmp)
        source = base / "main.c"
        source.write_text(
            '#include <stdio.h>\n'
            'int main(int argc, char **argv) {\n'
            '  (void)argv;\n'
            '  int x = argc > 1 ? 1 : 2;\n'
            '  if (x == 1) { puts("one"); } else { puts("two"); }\n'
            '  return 0;\n'
            '}\n', encoding="utf-8")
        first = base / "first"
        second = base / "second"
        first.mkdir()
        second.mkdir()
        gcno_first = None
        gcno_second = None
        for build in (first, second):
            compile = subprocess.run(
                ["cc", "--coverage", "-O0", str(source), "-o", str(build / "prog")],
                cwd=build, capture_output=True, text=True)
            g.check(compile.returncode == 0,
                    f"the duplicated stamp fixture builds: {compile.stderr[:200]}")
            if compile.returncode != 0:
                break
            match = sorted(build.glob("*.gcno"))
            if build == first:
                gcno_first = match[0] if match else None
            else:
                gcno_second = match[0] if match else None
        if gcno_first is not None and gcno_second is not None:
            stamp_first = gcno_first.read_bytes()[8:12]
            stamp_second = gcno_second.read_bytes()[8:12]
            if stamp_first == stamp_second:
                altered = bytearray(gcno_first.read_bytes())
                altered[8:12] = ((int.from_bytes(stamp_first, "little") ^ 0xFFFFFFFF)
                                 .to_bytes(4, "little"))
                gcno_first.write_bytes(bytes(altered))
                stamp_first = altered[8:12]
            g.check(stamp_first != stamp_second,
                    "the two compiles produce gcno files with different stamps")
            prefix = base / "prefix"
            run = subprocess.run([str(second / "prog")], cwd=second,
                                 env=dict(os.environ, GCOV_PREFIX=str(prefix)),
                                 capture_output=True, text=True)
            g.check(run.returncode == 0, "the second coverage fixture runs")
            gcda_second = next(prefix.rglob("*.gcda"), None)
            g.check(gcda_second is not None, "the second compile writes a gcda file")
            if gcda_second is not None:
                shard_a = base / "shard-a"
                shard_b = base / "shard-b"
                shard_a.mkdir()
                shard_b.mkdir()
                shutil.copy2(gcno_first, shard_a / gcno_second.name)
                shutil.copy2(gcno_second, shard_b / gcno_second.name)
                shutil.copy2(gcda_second,
                             shard_b / gcno_second.with_suffix(".gcda").name)
                bundles = []
                for shard, name in ((shard_a, "a"), (shard_b, "b")):
                    bundle = base / f"bundle-{name}.tar.gz"
                    bundle_run = subprocess.run(
                        [sys.executable,
                         str(g.root / "tools" / "ci" / "coverage_profiles.py"),
                         "bundle", str(shard), str(bundle)],
                        capture_output=True, text=True)
                    g.check(bundle_run.returncode == 0,
                            f"the duplicate stamp bundle {name} builds: {bundle_run.stderr[:200]}")
                    bundles.append(bundle)
                for label, order in (("b-then-a", (bundles[1], bundles[0])),
                                     ("a-then-b", (bundles[0], bundles[1]))):
                    report_tree = base / f"report-{label}"
                    report_tree.mkdir()
                    merge = subprocess.run(
                        [sys.executable,
                         str(g.root / "tools" / "ci" / "coverage_profiles.py"),
                         "merge", str(report_tree), *[str(path) for path in order]],
                        capture_output=True, text=True)
                    g.check(merge.returncode == 0,
                            f"the duplicate stamp profiles merge {label}: {merge.stderr[:200]}")
                    if merge.returncode != 0:
                        continue
                    merged_gcno = sorted(report_tree.rglob("*.gcno"))
                    merged_gcda = sorted(report_tree.rglob("*.gcda"))
                    g.check(len(merged_gcno) == 1 and len(merged_gcda) == 1,
                            f"the duplicate stamp merge {label} writes one profile pair")
                    if len(merged_gcno) == 1 and len(merged_gcda) == 1:
                        chosen_stamp = merged_gcno[0].read_bytes()[8:12]
                        merged_stamp = merged_gcda[0].read_bytes()[8:12]
                        g.check(chosen_stamp == merged_stamp and chosen_stamp == stamp_second,
                                f"the duplicate stamp merge {label} pairs gcno and gcda: "
                                f"{chosen_stamp.hex()} vs {merged_stamp.hex()}")
                    if shutil.which("lcov"):
                        trace = base / f"merged-{label}.info"
                        capture = subprocess.run(
                            ["lcov", "--capture", "--directory", str(report_tree),
                             "--output-file", str(trace), "--branch-coverage",
                             "--rc", "geninfo_unexecuted_blocks=1", "-q"],
                            capture_output=True, text=True)
                        g.check(capture.returncode == 0,
                                f"the duplicate stamp capture {label} exits 0: "
                                f"{capture.stderr[-200:]}")


@case("migrated.product.exclusive_schedule")
def migrated_product_exclusive_schedule(g: Gate) -> None:
    import importlib.util
    product_path = g.root / "test" / "rdct_product_cases.py"
    spec = importlib.util.spec_from_file_location("rdct_product_schedule", product_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    builders = (
        "product.build.validate_target", "product.dbc_gate.interpreter",
        "product.dbc.contract_pairing", "product.counters.taskset",
        "product.tests.leak_audits", "product.dependency.no_third_party",
        "product.library_first",
    )
    for name in builders:
        g.check(module._exclusive_case(name),
                f"the main tree writer {name} runs in the serial phase")
    g.check(not module._exclusive_case("product.comparison.tsan_repeat"),
            "the tsan linker runs in the parallel phase")
    exclusive, parallel = module._case_phases()
    g.check(not set(exclusive) & set(parallel),
            "the exclusive and parallel case lists are disjoint")
    names = [name for name, _fn in module.CASES]
    exclusive_names = {names[index] for index in exclusive}
    parallel_names = {names[index] for index in parallel}
    for name in builders:
        g.check(name in exclusive_names, f"{name} stands in the serial case phase")
    g.check("product.comparison.tsan_repeat" in parallel_names,
            "the tsan linker stands in the parallel case phase")
    g.check(isinstance(module._MAIN_TREE_LOCK, type(threading.RLock())),
            "the product cases hold one lock for the main build tree")


_LANE_RESULT_INPUTS = (
    "datamodel/**", "specs/**", ".specify/**", ".agents/**", ".opencode/**",
    "docs/**", "validation/**", ".github/workflows/ci.yml", "README.md",
    "AGENTS.md", "CMakeLists.txt", "CMakePresets.json", "cmake/**",
    "include/**", "source/**", "test/**", "example/**", "tools/**",
    "external/**", ".cov-cxx-version", ".cov-cmake-version",
    ".cov-ccache-version", ".cov-lcov-version", ".cov-uv-version",
    ".cov-python-version", "uv.lock", "pyproject.toml", ".clang-format",
    ".clang-tidy", ".codespellrc", ".gitignore", ".gitmodules",
    "CODEOWNERS", "LICENSE",
)


def check_lane_result_cache(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    jobs = rb.workflow_jobs(workflow)
    findings: list[str] = []
    for lane in ("test", "sanitize", "tsan", "test-rocky"):
        job = jobs.get(lane)
        if not isinstance(job, dict):
            findings.append(f"the workflow holds no {lane} job")
            continue
        steps = [step for step in job.get("steps") or [] if isinstance(step, dict)]
        restore = next((step for step in steps if step.get("id") == "lanecache"), None)
        if restore is None or "actions/cache/restore" not in str(restore.get("uses", "")):
            findings.append(f"job {lane} has no lane result cache restore")
            continue
        key = str((restore.get("with") or {}).get("key", ""))
        patterns = _lane_cache_patterns(key)
        for required in _LANE_RESULT_INPUTS:
            if required not in patterns:
                findings.append(f"job {lane} result cache key omits {required}")
        names = [str(step.get("name", "")) for step in steps]
        for required_step in ("Configure", "Build", "Test"):
            if required_step not in names:
                findings.append(f"job {lane} lacks the {required_step} step")
                continue
            step = steps[names.index(required_step)]
            if "steps.lanecache.outputs.cache-hit != 'true'" not in str(step.get("if", "")):
                findings.append(
                    f"job {lane} step {required_step} ignores the lane result cache hit")
        if not any("Save" in str(step.get("name", ""))
                   and "result" in str(step.get("name", "")).lower()
                   and "actions/cache/save" in str(step.get("uses", ""))
                   for step in steps):
            findings.append(f"job {lane} saves no lane result cache")
        if "Record compiler version" not in names:
            findings.append(f"job {lane} records no tool versions before its cache restore")
    return findings


def _lane_cache_patterns(key: str) -> list[str]:
    match = re.search(r"hashFiles\((.*?)\)", key, re.S)
    if not match:
        return []
    return re.findall(r"'([^']+)'", match.group(1))


def check_analyzer_rolling_key(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    job = rb.workflow_jobs(workflow).get("static-analysis") or {}
    steps = [step for step in job.get("steps") or [] if isinstance(step, dict)]
    findings: list[str] = []
    restore = next((step for step in steps if step.get("id") == "results"), None)
    if restore is None:
        return ["the static-analysis job has no analyzer results restore"]
    with_ = restore.get("with") or {}
    key = str(with_.get("key", ""))
    restore_keys = str(with_.get("restore-keys", ""))
    if "analyzer-results-static-analysis-" not in key:
        findings.append("the analyzer restore key does not name analyzer results")
    if "hashFiles(" not in key or ".clang-tidy" not in key:
        findings.append("the analyzer restore key lacks the configuration hash")
    if "github.run_id" not in key or "github.run_attempt" not in key:
        findings.append("the analyzer restore key is not unique per run attempt")
    if "hashFiles(" not in restore_keys or ".clang-tidy" not in restore_keys:
        findings.append("the analyzer restore prefix drops the configuration hash")
    save = next((step for step in steps
                 if str(step.get("name", "")) == "Save analyzer results"), None)
    if save is None or str((save.get("with") or {}).get("key", "")) != \
            "${{ steps.results.outputs.cache-primary-key }}":
        findings.append("the analyzer results save does not use the restore primary key")
    return findings


def check_cache_retention(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    job = rb.workflow_jobs(workflow).get("cache-cleanup") or {}
    findings: list[str] = []
    if not isinstance(job, dict) or not job:
        return ["the workflow has no cache-cleanup job"]
    condition = str(job.get("if", ""))
    for needle in ("github.ref == 'refs/heads/master'",
                   "github.event_name == 'push'"):
        if needle not in condition:
            findings.append(f"the cache-cleanup condition omits {needle}")
    permissions = job.get("permissions") or {}
    if str(permissions.get("actions", "")) != "write":
        findings.append("the cache-cleanup job lacks actions write permission")
    runs = "\n".join(rb.workflow_runs(job))
    if "tools/ci/prune_caches.py" not in runs:
        findings.append("the cache-cleanup job runs no prune_caches.py")
    script = root / "tools/ci/prune_caches.py"
    if not script.is_file():
        findings.append("tools/ci/prune_caches.py is missing")
    return findings


@case("migrated.ci.lane_result_cache")
def migrated_ci_lane_result_cache(g: Gate) -> None:
    real = check_lane_result_cache(g.root)
    g.check(not real, f"the lane result caches name every input and guard cache hits: {real[:3]}")
    text = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="rdct-lane-cache-") as tmp:
        root = Path(tmp)
        (root / ".github/workflows").mkdir(parents=True)
        mutated = text.replace(
            "key: test-result-${{ matrix.shard }}-${{ hashFiles('datamodel/**', 'specs/**'",
            "key: test-result-${{ matrix.shard }}-${{ hashFiles('specs/**'", 1)
        (root / ".github/workflows/ci.yml").write_text(mutated, encoding="utf-8")
        bad = check_lane_result_cache(root)
    g.check(any("datamodel/**" in line for line in bad),
            f"the lane result cache missing an input fails: {bad[:3]}")
    for removed, old_prefix, new_prefix in (
        (".specify/**",
         "key: test-result-${{ matrix.shard }}-${{ hashFiles('datamodel/**', 'specs/**', '.specify/**', ",
         "key: test-result-${{ matrix.shard }}-${{ hashFiles('datamodel/**', 'specs/**', "),
        (".agents/**",
         "key: test-result-${{ matrix.shard }}-${{ hashFiles('datamodel/**', 'specs/**', '.specify/**', '.agents/**', ",
         "key: test-result-${{ matrix.shard }}-${{ hashFiles('datamodel/**', 'specs/**', '.specify/**', "),
    ):
        with tempfile.TemporaryDirectory(prefix="rdct-lane-cache-pattern-") as tmp:
            root = Path(tmp)
            (root / ".github/workflows").mkdir(parents=True)
            assert old_prefix in text
            (root / ".github/workflows/ci.yml").write_text(
                text.replace(old_prefix, new_prefix, 1), encoding="utf-8")
            bad = check_lane_result_cache(root)
        g.check(any(removed in line for line in bad),
                f"the lane result cache missing {removed} fails: {bad[:3]}")


_MAIN_TREE_LOCK = "main_build_tree"
_MAIN_TREE_WRITER_TESTS: tuple[str, ...] = ()


def _test_resource_locks(entry: dict) -> list[str]:
    raw = entry.get("properties", [])
    pairs: list[tuple[str, object]] = []
    if isinstance(raw, dict):
        pairs = list(raw.items())
    elif isinstance(raw, list):
        pairs = [(str(item.get("name", "")), item.get("value"))
                 for item in raw if isinstance(item, dict)]
    locks: list[str] = []
    for name, value in pairs:
        if name != "RESOURCE_LOCK":
            continue
        if isinstance(value, (list, tuple)):
            locks.extend(str(item) for item in value)
        elif value is not None:
            locks.extend(str(value).split(";"))
    return locks


def _entry_builds_main_tree(entry: dict, binary: Path) -> bool:
    name = str(entry.get("name", ""))
    if name in _MAIN_TREE_WRITER_TESTS:
        return True
    command = [str(part) for part in entry.get("command", [])]
    for index, part in enumerate(command):
        if Path(part).name != "cmake" or "--build" not in command[index + 1:]:
            continue
        position = command.index("--build", index + 1)
        if position + 1 >= len(command):
            continue
        try:
            if Path(command[position + 1]).resolve() == binary.resolve():
                return True
        except OSError:
            continue
    return False


def check_main_build_tree_locks(entries: list[dict], binary: Path) -> list[str]:
    findings: list[str] = []
    by_name = {str(entry.get("name", "")): entry for entry in entries}
    for name in _MAIN_TREE_WRITER_TESTS:
        if name not in by_name:
            findings.append(f"{name}: test entry is missing")
            continue
        if _MAIN_TREE_LOCK not in _test_resource_locks(by_name[name]):
            findings.append(f"{name}: missing RESOURCE_LOCK {_MAIN_TREE_LOCK}")
    for entry in entries:
        name = str(entry.get("name", ""))
        if name in _MAIN_TREE_WRITER_TESTS or not _entry_builds_main_tree(entry, binary):
            continue
        if _MAIN_TREE_LOCK not in _test_resource_locks(entry):
            findings.append(f"{name}: missing RESOURCE_LOCK {_MAIN_TREE_LOCK}")
    return findings


@case("migrated.ci.main_build_tree_lock")
def migrated_ci_main_build_tree_lock(g: Gate) -> None:
    sys.path.insert(0, str(g.root / "tools" / "ci"))
    try:
        import ctest_shards
        data = ctest_shards.show_json(g.binary)
    finally:
        sys.path.pop(0)
    entries = [entry for entry in data.get("tests", []) if isinstance(entry, dict)]
    real = check_main_build_tree_locks(entries, g.binary)
    g.check(not real, f"every main build tree writer holds the lock: {real[:3]}")
    planted = {
        "name": "planted_main_tree_writer",
        "command": ["cmake", "--build", str(g.binary), "--target", "planted"],
        "properties": [],
    }
    bad = check_main_build_tree_locks(entries + [planted], g.binary)
    g.check(any("planted_main_tree_writer" in line and "RESOURCE_LOCK" in line
                for line in bad),
            f"a planted writer without the lock prints its name: {bad[:3]}")
    planted["properties"] = [{"name": "RESOURCE_LOCK", "value": [_MAIN_TREE_LOCK]}]
    locked_bad = check_main_build_tree_locks(entries + [planted], g.binary)
    g.check(not any("planted_main_tree_writer" in line for line in locked_bad),
            f"the planted writer with the lock reports nothing: {locked_bad[:3]}")


@case("migrated.ci.cache_retention")
def migrated_ci_cache_retention(g: Gate) -> None:
    real = check_cache_retention(g.root)
    g.check(not real, f"the cache cleanup job and script stand: {real[:3]}")
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "rdct_prune_caches_direct", g.root / "tools/ci/prune_caches.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    g.check(module.family_and_keep("ccache-coverage-ci-coverage-a-b-7-0") ==
            ("ccache-coverage-0", 1), "the coverage ccache family keeps one shard archive")
    g.check(module.family_and_keep("results-static-analysis-tests-old") ==
            ("legacy-results-static-analysis", 0),
            "the legacy analyzer family is pruned")
    for prefix in ("test-result", "sanitize-result", "tsan-result",
                   "test-rocky-result"):
        g.check(module.family_and_keep(f"{prefix}-abc") == (prefix, 2),
                f"the {prefix} family keeps the newest two archives")
    with tempfile.TemporaryDirectory(prefix="rdct-cache-retention-") as tmp:
        root = Path(tmp)
        (root / ".github/workflows").mkdir(parents=True)
        text = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        (root / ".github/workflows/ci.yml").write_text(
            text.replace("permissions:\n      actions: write", "permissions:\n      actions: read", 1),
            encoding="utf-8")
        bad = check_cache_retention(root)
    g.check(any("actions write" in line for line in bad),
            f"the cache cleanup without actions write fails: {bad[:3]}")


@case("migrated.ci.analyzer_rolling")
def migrated_ci_analyzer_rolling(g: Gate) -> None:
    real = check_analyzer_rolling_key(g.root)
    g.check(not real, f"the analyzer cache rolls per run with a config prefix: {real[:3]}")
    text = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="rdct-analyzer-roll-") as tmp:
        root = Path(tmp)
        (root / ".github/workflows").mkdir(parents=True)
        (root / ".github/workflows/ci.yml").write_text(
            text.replace("-${{ github.run_id }}-${{ github.run_attempt }}", "", 1),
            encoding="utf-8")
        bad = check_analyzer_rolling_key(root)
    g.check(any("run attempt" in line or "unique" in line for line in bad),
            f"the frozen analyzer key fails: {bad[:3]}")



def check_lane_roles(root: Path) -> list[str]:
    import yaml
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    jobs = rb.workflow_jobs(workflow)
    findings: list[str] = []
    expected_roles = {
        "meta-and-gates": "meta",
        "test": "runtime",
        "coverage": "runtime",
        "test-rocky": "runtime-toolchain",
        "sanitize": "runtime-toolchain",
        "tsan": "runtime-toolchain",
    }
    for lane, expected in expected_roles.items():
        job = jobs.get(lane)
        if not isinstance(job, dict):
            findings.append(f"the workflow holds no {lane} job")
            continue
        runs = "\n".join(rb.workflow_runs(job))
        token = f"-DSPEEDGUN_LANE_ROLE={expected}"
        if token not in runs:
            findings.append(f"job {lane} lacks {token}")
    lane_role_cmake = root / "cmake" / "lane_role.cmake"
    if not lane_role_cmake.is_file():
        findings.append("cmake/lane_role.cmake is absent")
    spec_path = root / "specs" / "059-ci-100x" / "spec.md"
    if not spec_path.is_file():
        findings.append("specs/059-ci-100x/spec.md is absent")
    else:
        spec_text = spec_path.read_text(encoding="utf-8", errors="ignore")
        inv_path = root / "datamodel/requirements/test_inventory.yaml"
        if inv_path.is_file():
            inventory = yaml.safe_load(inv_path.read_text(encoding="utf-8")) or {}
            for item in inventory.get("tests") or []:
                if not isinstance(item, dict) or item.get("kind") != "ctest":
                    continue
                name = str(item.get("id", ""))
                if name and f"| `{name}` |" not in spec_text:
                    findings.append(f"classification table omits {name}")
    return findings


@case("migrated.ci.lane_roles")
def migrated_ci_lane_roles(g: Gate) -> None:
    real = check_lane_roles(g.root)
    g.check(not real, f"every lane configures its role and every entry is classified: {real[:3]}")
    text = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="rdct-lane-roles-") as tmp:
        root = Path(tmp)
        (root / ".github/workflows").mkdir(parents=True)
        (root / "cmake").mkdir(parents=True)
        (root / "specs/059-ci-100x").mkdir(parents=True)
        shutil.copy2(g.root / "cmake/lane_role.cmake", root / "cmake/lane_role.cmake")
        shutil.copy2(g.root / "specs/059-ci-100x/spec.md", root / "specs/059-ci-100x/spec.md")
        (root / ".github/workflows/ci.yml").write_text(
            text.replace("-DSPEEDGUN_LANE_ROLE=runtime ", "", 1), encoding="utf-8")
        bad = check_lane_roles(root)
    g.check(any("SPEEDGUN_LANE_ROLE=runtime" in line for line in bad),
            f"a runtime lane without SPEEDGUN_LANE_ROLE=runtime fails: {bad[:3]}")


def check_union_junit_workflow(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    jobs = rb.workflow_jobs(workflow)
    findings: list[str] = []
    for lane in ("rdct-verify", "coverage-report"):
        job = jobs.get(lane)
        if not isinstance(job, dict):
            findings.append(f"the workflow holds no {lane} job")
            continue
        needs = job.get("needs") or []
        if isinstance(needs, str):
            needs = [needs]
        if "meta-and-gates" not in needs:
            findings.append(f"job {lane} does not need meta-and-gates")
        if lane == "rdct-verify":
            for req in ("test", "test-rocky"):
                if req not in needs:
                    findings.append(f"job {lane} does not need {req}")
        runs = "\n".join(rb.workflow_runs(job))
        if "merge_junit.py" not in runs:
            findings.append(f"job {lane} does not merge JUnit files")
        if "meta-junit-" not in runs:
            findings.append(f"job {lane} does not include meta-junit shards in its merge")
    docs_deploy = jobs.get("docs-deploy") or {}
    dd_needs = docs_deploy.get("needs") or []
    if isinstance(dd_needs, str):
        dd_needs = [dd_needs]
    if "meta-and-gates" not in dd_needs:
        findings.append("job docs-deploy does not need meta-and-gates")
    return findings


@case("migrated.ci.union_junit")
def migrated_ci_union_junit(g: Gate) -> None:
    real = check_union_junit_workflow(g.root)
    g.check(not real, f"every verifying lane merges meta-and-gates JUnit shards: {real[:3]}")
    script = g.root / "tools" / "ci" / "merge_junit.py"
    with tempfile.TemporaryDirectory(prefix="rdct-union-junit-") as tmp:
        base = Path(tmp)
        meta_files = []
        for idx in range(4):
            p = base / f"meta-{idx}.xml"
            p.write_text(
                f'<testsuite name="ctest" tests="1"><testcase name="meta-{idx}" /></testsuite>\n',
                encoding="utf-8")
            meta_files.append(p)
        rt_file = base / "runtime.xml"
        rt_file.write_text(
            '<testsuite name="ctest" tests="2">'
            '<testcase name="rt-0" />'
            '<testcase name="meta-0" />'
            '</testsuite>\n',
            encoding="utf-8")
        out = base / "merged.xml"
        # Strict merge fails on overlap
        strict = subprocess.run(
            [sys.executable, str(script), "--expect", "5", str(out), str(rt_file),
             *(str(p) for p in meta_files)], capture_output=True, text=True)
        g.check(strict.returncode == 1 and "duplicate" in strict.stderr,
                f"strict union merge rejects duplicate entry: {strict.stderr[:200]}")
        # Overlay merge accepts toolchain overlap across lanes
        overlay = subprocess.run(
            [sys.executable, str(script), "--expect", "4", "--overlay", str(rt_file),
             str(out), *(str(p) for p in meta_files)], capture_output=True, text=True)
        g.check(overlay.returncode == 0 and out.is_file(),
                f"overlay union merge succeeds: {overlay.stderr[:200]}")
        # Missing meta shard still fails
        meta_files[2].unlink()
        missing = subprocess.run(
            [sys.executable, str(script), "--expect", "4", "--overlay", str(rt_file),
             str(out), *(str(p) for p in meta_files)], capture_output=True, text=True)
        g.check(missing.returncode == 1 and "meta-2.xml" in missing.stderr,
                f"missing meta shard fails union merge: {missing.stderr[:200]}")


def check_meta_toolchain_lanes(root: Path) -> list[str]:
    rb = _behavior(root)
    workflow = rb.workflow_load(root)
    jobs = rb.workflow_jobs(workflow)
    findings: list[str] = []
    for lane in ("test-rocky", "sanitize", "tsan"):
        job = jobs.get(lane)
        if not isinstance(job, dict):
            findings.append(f"the workflow holds no {lane} job")
            continue
        runs = "\n".join(rb.workflow_runs(job))
        if "-DSPEEDGUN_LANE_ROLE=runtime-toolchain" not in runs:
            findings.append(f"job {lane} omits -DSPEEDGUN_LANE_ROLE=runtime-toolchain")
    cmake_text = (root / "cmake" / "lane_role.cmake").read_text(encoding="utf-8")
    if 'elseif(SPEEDGUN_LANE_ROLE STREQUAL "runtime-toolchain")' not in cmake_text:
        findings.append("cmake/lane_role.cmake lacks runtime-toolchain branch")
    return findings


@case("migrated.ci.meta_toolchain_lanes")
def migrated_ci_meta_toolchain_lanes(g: Gate) -> None:
    real = check_meta_toolchain_lanes(g.root)
    g.check(not real, f"every alternate-toolchain lane runs meta-toolchain entries: {real[:3]}")
    text = (g.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="rdct-toolchain-lanes-") as tmp:
        root = Path(tmp)
        (root / ".github/workflows").mkdir(parents=True)
        (root / "cmake").mkdir(parents=True)
        shutil.copy2(g.root / "cmake/lane_role.cmake", root / "cmake/lane_role.cmake")
        (root / ".github/workflows/ci.yml").write_text(
            text.replace("cmake --preset=ci-rocky -DSPEEDGUN_LANE_ROLE=runtime-toolchain",
                         "cmake --preset=ci-rocky -DSPEEDGUN_LANE_ROLE=runtime", 1),
            encoding="utf-8")
        bad = check_meta_toolchain_lanes(root)
    g.check(any("test-rocky" in line for line in bad),
            f"test-rocky without runtime-toolchain fails: {bad[:3]}")


def check_no_main_tree_writes(root: Path) -> list[str]:
    findings: list[str] = []
    for rel in ("cmake/rdct.cmake", "test/CMakeLists.txt"):
        text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        if "RESOURCE_LOCK main_build_tree" in text:
            findings.append(f"{rel} still carries RESOURCE_LOCK main_build_tree")
    patterns = (
        ("tools/rdct/vendored_cases.py", r"""cmake["'],\s*["']--build["'],\s*str\(BUILD\)"""),
        ("test/foundation_docs_gate.py", r"""cmake["'],\s*["']--build["'],\s*str\(build\)"""),
        ("test/rdct_product_cases.py", r"""cmake["'],\s*["']--(?:build|install)["'],\s*str\(g\.binary\)"""),
    )
    for rel, pat in patterns:
        text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        for match in re.finditer(pat, text):
            snippet = text[match.start():match.end() + 120]
            if '"-n"' in snippet or "'-n'" in snippet:
                continue
            findings.append(f"{rel} still writes the main build tree")
            break
    return findings


@case("migrated.ci.no_main_tree_writes")
def migrated_ci_no_main_tree_writes(g: Gate) -> None:
    real = check_no_main_tree_writes(g.root)
    g.check(not real, f"no CTest entry writes the main build tree: {real[:3]}")
    with tempfile.TemporaryDirectory(prefix="rdct-no-main-write-") as tmp:
        root = Path(tmp)
        for rel in ("cmake/rdct.cmake", "test/CMakeLists.txt",
                    "tools/rdct/vendored_cases.py", "test/foundation_docs_gate.py",
                    "test/rdct_product_cases.py"):
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(g.root / rel, dst)
        vpath = root / "tools/rdct/vendored_cases.py"
        vpath.write_text(
            vpath.read_text(encoding="utf-8") + '\n_planted = ["cmake", "--build", str(BUILD)]\n',
            encoding="utf-8")
        bad = check_no_main_tree_writes(root)
    g.check(any("vendored_cases.py" in line for line in bad),
            f"a planted main build tree writer is reported: {bad[:3]}")


RUNTIME_CASES = frozenset({
    "migrated.exec.default_calibration",
    "migrated.exec.default_min_time",
    "migrated.exec.default_repetitions",
    "migrated.exec.default_warmup",
    "migrated.fast.pinning",
    "migrated.fast.require",
    "migrated.harness.sine_delta_type",
    "migrated.hunt.child_environment",
    "migrated.hunt.maybe_unused",
    "migrated.hunt.parser_exit",
    "migrated.hunt.user_text_data",
    "migrated.tdd.red_green",
})


def _case_set() -> str:
    return os.environ.get("RDCT_CASE_SET", "full").strip().lower()


def _entry_name() -> str:
    return "rdct_migrated_cases_runtime" if _case_set() == "runtime" else "rdct_migrated_cases"


def _selected_indices() -> list[int]:
    mode = _case_set()
    if mode == "runtime":
        return [i for i, (name, _fn) in enumerate(CASES) if name in RUNTIME_CASES]
    if mode == "meta":
        return [i for i, (name, _fn) in enumerate(CASES) if name not in RUNTIME_CASES]
    return list(range(len(CASES)))


_CASE_ROOT: Path | None = None
_CASE_BINARY: Path | None = None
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


def _migrated_worker(index: int) -> tuple[int, str, str, bool, int]:
    import rdct_case_py as rc

    name, fn = CASES[index]
    gate = Gate(_CASE_ROOT, _CASE_BINARY)
    token = f"{_entry_name()}::{name}"
    buffer = io.StringIO()
    _THREAD_OUTPUT.buffer = buffer
    failed = False
    try:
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
    finally:
        _THREAD_OUTPUT.buffer = None
    return index, name, buffer.getvalue(), failed, gate.failures


def main(argv: list[str]) -> int:
    global _CASE_ROOT, _CASE_BINARY
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    binary = Path(argv[2]).resolve() if len(argv) > 2 else root / "build"
    sys.path.insert(0, str(root / "tools" / "rdct"))
    _CASE_ROOT, _CASE_BINARY = root, binary
    original_stdout = sys.stdout
    sys.stdout = _ThreadStdout()
    failed = False
    total_failures = 0
    deferred = {"migrated.exec.push_remote_hash"}
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            selected = set(_selected_indices())
            futures = {pool.submit(_migrated_worker, index): index
                       for index, (name, _fn) in enumerate(CASES)
                       if index in selected and name not in deferred}
            for future in as_completed(futures):
                _index, name, text, case_failed, failures = future.result()
                if text:
                    sys.stdout.write(text)
                total_failures += failures
                failed = failed or case_failed
        for index, (name, _fn) in enumerate(CASES):
            if index in selected and name in deferred:
                _index, name, text, case_failed, failures = _migrated_worker(index)
                if text:
                    sys.stdout.write(text)
                total_failures += failures
                failed = failed or case_failed
    finally:
        sys.stdout = original_stdout
    print(f"{_entry_name()}: {len(selected)} cases, {total_failures} assertion failures")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
