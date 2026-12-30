#!/usr/bin/env python3
"""Sweep the registry for facts that moved, host names, and process text."""
from __future__ import annotations

import argparse
import json
import subprocess
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

HOME = re.compile(r"(?:[/]home[/][A-Za-z0-9._-]+/|\$HOME/|[/]Users/)")
LANE = re.compile(r"\b(?:[0-9a-f]{7,40}|the lane|this lane|squashed head|at base|owner approves|marker count)\b", re.I)
HOST = re.compile(r"\bon\s+([A-Za-z0-9._-]+)\b")
FORBIDDEN_HOSTS = {
    "".join(("corsa", "irone")),
    "".join(("thr", "awn")),
    "".join(("ga", "ry")),
}


def host_names() -> set[str]:
    names = {name.lower() for name in FORBIDDEN_HOSTS}
    for path in (c.ROOT / "validation").rglob("*.yaml"):
        data = c.load_yaml(path) or {}
        for value in data.values() if isinstance(data, dict) else []:
            if isinstance(value, dict):
                for key in ("host", "hostname", "machine"):
                    if isinstance(value.get(key), str):
                        names.add(value[key].lower())
    return names


def spec_host_findings(root: Path | None = None) -> list[tuple[str, str, str]]:
    base = (root or c.ROOT) / "specs" / "055-rdct-upgrade"
    found = []
    for path in sorted([*base.glob("*.yaml"), *base.glob("*.md")]):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in HOST.finditer(text):
            if match.group(1).lower() in host_names():
                found.append((path.relative_to(root or c.ROOT).as_posix(), "spec", match.group(1)))
    return found


CLAIM_ID = re.compile(r"SG-[A-Z]+-[A-Z]+-\d+(?:\.\d+)*")
CLAIM_HEADERS = ("Covering record", "New record")


def claim_ids(cell: str) -> list[str]:
    """Read the IDs in a sweep-report claim cell, expanding `-N` suffixes."""
    ids: list[str] = []
    for part in cell.split(","):
        part = part.strip()
        match = CLAIM_ID.search(part)
        if match:
            ids.append(match.group(0))
        elif part.startswith("-") and ids:
            base = ids[-1].rsplit("-", 1)[0]
            if re.fullmatch(r"-\d+(?:\.\d+)*", part):
                ids.append(base + part)
    return ids


def coverage_claim_findings(root: Path | None = None) -> list[tuple[str, str, str, str]]:
    """Report a sweep-report claim that names an ID the requirement store lacks."""
    path = (root or c.ROOT) / "specs" / "055-rdct-upgrade" / "sweep-report.md"
    if not path.is_file():
        return []
    known = {str(rec.get("id")) for rec in c.all_requirements()}
    out = []
    header = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not (line.startswith("|") and line.rstrip().endswith("|")):
            header = None
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells if cells and cells[0] == "Moved ID" else None
            continue
        if len(cells) != len(header) or set("".join(cells)) <= set("-: "):
            continue
        column = next((index for index, name in enumerate(header) if name in CLAIM_HEADERS), None)
        if column is None:
            continue
        for rid in claim_ids(cells[column]):
            if rid not in known:
                out.append(("claim", path.relative_to(root or c.ROOT).as_posix(),
                            f"line {number}", rid))
    return out


MOVED_ID = re.compile(r"SG-[A-Z]+(?:-[A-Z0-9]+)*-\d+(?:\.\d+)*")
CASE_NAME = re.compile(r"[A-Za-z0-9_]+::[A-Za-z0-9_.]+")
BASELINE_NAME = "moved-ids-baseline.txt"
EXPECTED_NAME = "moved-ids-expected.txt"
PROCESS_BASELINE = "specs/055-rdct-upgrade/process-requirements-baseline.yaml"
PROCESS_REQ = "specs/055-rdct-upgrade/process-requirements.yaml"
SUPERSEDED_MD = "specs/055-rdct-upgrade/superseded.md"
ACTIVE_DISP = "active EARS requirement"
SUPERSEDED_DISP = "superseded.md row retained"
MAPPED_DISP = "mapped through historical Moved IDs row to current covering record"
RETIRED_DISP = "retired process text; no durable coverage"
KNOWN_DISPOSITIONS = frozenset(
    {ACTIVE_DISP, SUPERSEDED_DISP, MAPPED_DISP, RETIRED_DISP})


def _inventory_map(root: Path) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """The ctest entries of test_inventory.yaml: id to sources, id to cases."""
    path = root / "datamodel/requirements/test_inventory.yaml"
    sources: dict[str, list[str]] = {}
    cases: dict[str, list[str]] = {}
    if not path.is_file():
        return sources, cases
    data = c.load_yaml(path) or {}
    for entry in data.get("tests") or []:
        if isinstance(entry, dict) and entry.get("id"):
            sources[str(entry["id"])] = [str(item) for item in (entry.get("sources") or [])]
            cases[str(entry["id"])] = [str(item) for item in (entry.get("cases") or [])]
    return sources, cases


def derive_population() -> tuple[set[str] | None, list[tuple[str, str, str, str]]]:
    """The expected moved-ID population: the tracked baseline file
    specs/055-rdct-upgrade/process-requirements-baseline.yaml holds the
    IDs from the db4c6823 process requirements, and the derivation
    subtracts the IDs the current process file retains. The file stands
    in for the git object the branch squash orphaned. Fail closed: when
    the file is missing or carries no IDs the caller emits the finding,
    never a skip."""
    import yaml
    path = c.ROOT / PROCESS_BASELINE
    if not path.is_file():
        return None, [("moved-population", "derivation", PROCESS_BASELINE,
                       "the tracked population snapshot is missing")]
    old = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    old_ids = {str(row.get("id")) for row in (old.get("requirements") or []) if row.get("id")}
    if not old_ids:
        return None, [("moved-population", "derivation", PROCESS_BASELINE,
                       "the tracked population snapshot carries no IDs")]
    current = c.ROOT / PROCESS_REQ
    if not current.is_file():
        return None, [("moved-population", "derivation", PROCESS_REQ,
                       "the current process rows are missing")]
    retained = {str(row.get("id"))
                for row in (c.load_yaml(current) or {}).get("requirements") or []
                if row.get("id")}
    return old_ids - retained, []


def expected_population(base: Path) -> tuple[set[str] | None, list[tuple[str, str, str, str]]]:
    """The expected moved-ID population. The real root derives it from git;
    a fixture root declares its own in moved-ids-expected.txt, the way the
    derivation names it for the tables under test."""
    if base == c.ROOT:
        return derive_population()
    path = base / "specs" / "055-rdct-upgrade" / EXPECTED_NAME
    if not path.is_file():
        return None, [("moved-expected", "expected", str(path),
                       "the fixture declares no expected population file")]
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")}, []


def superseded_keys(root: Path) -> tuple[set[tuple[str, int]], set[str]]:
    """The (master_id, unit) keys and retired_ids superseded.md carries; the
    fixture root decides when it carries its own, else the real root."""
    path = root / SUPERSEDED_MD
    if not path.is_file():
        path = c.ROOT / SUPERSEDED_MD
    keys: set[tuple[str, int]] = set()
    retired: set[str] = set()
    master = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"-\s*master_id:\s*(SG-[\w.-]+)", line)
        if m:
            master = m.group(1)
            continue
        m = re.match(r"-\s*retired_id:\s*(SG-[\w.-]+)", line)
        if m:
            retired.add(m.group(1))
            continue
        m = re.match(r"\s+unit:\s*(\d+)", line)
        if m and master:
            keys.add((master, int(m.group(1))))
            master = None
    return keys, retired


def sup_backed(rid: str, pair: str, keys: set[tuple[str, int]],
               retired: set[str]) -> bool:
    """superseded.md backs the row as it stands: a nonblank pair resolves
    (master, unit), or the row's own ID (or its .N master base) resolves as
    a master_id or a retired_id. Blank cannot hide an unknown ID."""
    m = re.match(r"(SG-[\w.-]+)\s+unit\s+(\d+)$", pair.strip())
    if m:
        return (m.group(1), int(m.group(2))) in keys
    masters = {master for master, _ in keys}
    if rid in masters or rid in retired:
        return True
    mm = re.match(r"^(.*)\.(\d+)$", rid)
    return bool(mm and (mm.group(1) in masters or mm.group(1) in retired))


def moved_id_findings(root: Path | None = None) -> list[tuple[str, str, str, str]]:
    """Report moved-ID table duplicates, claim-column prose, dispositions
    the sources do not back, and completeness against the derived expected
    population.

    The tables stand one row per expected moved ID: the derivation (the
    tracked ID baseline for the real root, the fixture's expected file
    otherwise) names the population, the baseline file cross-checks it,
    every Moved ID stands once, the Covering record and Deciding case columns hold only ID and
    case tokens, each case token names a case its runner lists exactly, and
    each row's disposition is the one the sources state."""
    base = root or c.ROOT
    path = base / "specs" / "055-rdct-upgrade" / "sweep-report.md"
    baseline_path = base / "specs" / "055-rdct-upgrade" / BASELINE_NAME
    out: list[tuple[str, str, str, str]] = []
    if not path.is_file():
        return out
    rel = path.relative_to(base).as_posix()
    # The inventory, the store, and superseded.md always come from the real
    # root (the fixture-scoped superseded.md decides when one is carried).
    inv_sources, inv_cases = _inventory_map(c.ROOT)

    # Spec 059 split four hybrid Python runners into meta and runtime CTest
    # entries while specs/055-rdct-upgrade/sweep-report.md remains immutable.
    split_family: dict[str, tuple[str, ...]] = {
        "rdct_product_cases": ("rdct_product_cases", "rdct_product_cases_meta"),
        "rdct_migrated_cases": ("rdct_migrated_cases", "rdct_migrated_cases_runtime"),
        "vendored_cases": ("vendored_cases", "vendored_cases_runtime"),
        "foundation_docs_gate": ("foundation_docs_gate", "foundation_docs_gate_runtime"),
    }
    canonical_runner = {
        member: base_name
        for base_name, members in split_family.items()
        for member in members
    }

    def canonical_case(token: str) -> str:
        runner, sep, case = token.partition("::")
        if not sep:
            return token
        return f"{canonical_runner.get(runner, runner)}::{case}"

    def listed(runner: str, case: str) -> bool:
        return any(case in inv_cases.get(member, ())
                   for member in split_family.get(runner, (runner,)))

    store: dict[str, dict] = {}
    for rec in c.all_requirements():
        store[str(rec.get("id"))] = rec
    store_deciding: dict[str, str] = {}
    for sid, rec in store.items():
        deciding = str(((rec.get("verification") or {}).get("deciding")) or "")
        if deciding.startswith("case:"):
            deciding = deciding[len("case:"):]
        if deciding:
            store_deciding[sid] = deciding
    keys, retired = superseded_keys(base)

    seen: dict[str, int] = {}
    ids: set[str] = set()
    header = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("### ") or line.startswith("## "):
            header = None
            continue
        if not (line.startswith("|") and line.rstrip().endswith("|")):
            header = None
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells if cells and cells[0] == "Moved ID" else None
            continue
        if len(cells) != len(header) or set("".join(cells)) <= set("-: "):
            continue
        rid, where = cells[0], f"line {number}"
        ids.add(rid)
        if not MOVED_ID.fullmatch(rid):
            out.append(("moved-prose", rid or "?", where, f"Moved ID holds {rid!r}"))
        if rid in seen:
            out.append(("moved-duplicate", rid, where, f"the same ID stands at line {seen[rid]}"))
        else:
            seen[rid] = number
        columns = dict(zip(header, cells))
        covering = columns.get("Covering record", "")
        covering_tokens = [item.strip() for item in covering.split(",") if item.strip()]
        for part in covering_tokens:
            if not MOVED_ID.fullmatch(part) and not re.fullmatch(r"-\d+(?:\.\d+)*", part):
                out.append(("moved-prose", rid, where, f"Covering record holds {part!r}"))
        deciding = columns.get("Deciding case", "")
        deciding_tokens = set()
        for part in [item.strip() for item in deciding.split(",") if item.strip()]:
            if not CASE_NAME.fullmatch(part):
                out.append(("moved-prose", rid, where, f"Deciding case holds {part!r}"))
                continue
            deciding_tokens.add(part)
            runner, _, case = part.partition("::")
            if not listed(runner, case):
                out.append(("moved-case", rid, where,
                            f"Deciding case names {part}, which the inventory does not list"))
        # Disposition verification: the class the sources state.
        disp = columns.get("Current disposition", "")
        if disp not in KNOWN_DISPOSITIONS:
            out.append(("moved-disposition", rid, where,
                        f"the disposition {disp!r} is not one the sources state"))
        elif disp == ACTIVE_DISP:
            if rid not in store:
                out.append(("moved-active", rid, where,
                            "the row declares an active EARS requirement the product store does not carry"))
            elif not covering.strip():
                out.append(("moved-active", rid, where,
                            "the active row carries no covering record"))
            elif not deciding.strip():
                out.append(("moved-active", rid, where,
                            "the active row carries no deciding case"))
            else:
                for part in covering_tokens:
                    if not MOVED_ID.fullmatch(part):
                        continue
                    if part not in store:
                        out.append(("moved-covering-unresolvable", rid, where,
                                    f"the covering record {part} is not a store record"))
                    elif (store_deciding.get(part)
                          and canonical_case(store_deciding[part])
                          not in {canonical_case(t) for t in deciding_tokens}):
                        out.append(("moved-covering-deciding-missing", rid, where,
                                    f"the row's deciding lacks the covering record's {store_deciding[part]}"))
        elif disp == SUPERSEDED_DISP:
            if not sup_backed(rid, columns.get("Superseded master/unit", ""), keys, retired):
                out.append(("moved-superseded", rid, where,
                            "superseded.md does not back the row"))
        elif disp == MAPPED_DISP:
            if not covering.strip():
                out.append(("moved-mapped", rid, where,
                            "the mapped row carries no covering record"))
            for part in covering_tokens:
                if MOVED_ID.fullmatch(part) and part not in store:
                    out.append(("moved-mapped-unresolvable", rid, where,
                                f"the mapped row's covering {part} is not a store record"))
    expected, exp_findings = expected_population(base)
    out.extend(exp_findings)
    if expected is not None:
        for rid in sorted(expected - ids):
            out.append(("moved-completeness", rid, "expected", "the tables omit the ID"))
        for rid in sorted(ids - expected):
            out.append(("moved-completeness", rid, "table",
                        "the tables add an ID beyond the expected population"))
    baseline: set[str] = set()
    if not baseline_path.is_file():
        out.append(("moved-baseline", "baseline", baseline_path.as_posix(),
                    "the baseline file is missing; the expected population is authoritative, the file is a cross-check"))
    else:
        baseline = {line.strip() for line in baseline_path.read_text(encoding="utf-8").splitlines()
                    if line.strip() and not line.startswith("#")}
        if expected is not None:
            for rid in sorted(expected ^ baseline):
                out.append(("moved-baseline-drift", rid, "baseline",
                            "the baseline disagrees with the expected population"))
    return out


def records():
    for rec in c.all_requirements():
        yield rec.get("id", "<missing>"), "statement", rec.get("statement", "")
        yield rec.get("id", "<missing>"), "criteria", (rec.get("verification") or {}).get("criteria", "")
        for key, value in (rec.get("relationships") or {}).items():
            if isinstance(value, list):
                yield rec.get("id", "<missing>"), key, " ".join(str(v) for v in value)
    for uc in c.all_usecases():
        yield uc.get("id", "<missing>"), "usecase", json.dumps(uc)
    for path in c.VIEWS.rglob("*.puml"):
        yield path.relative_to(c.ROOT).as_posix(), "view", path.read_text(encoding="utf-8")
    for path in c.RATIONALE.rglob("*.yaml"):
        yield path.relative_to(c.ROOT).as_posix(), "rationale", path.read_text(encoding="utf-8")


def literal_exists(literal: str, corpus: str, paths: str, tracked: set[str]) -> bool:
    if " " in literal.strip() and not re.search(r"(?:/|\.(?:hpp|cpp|py|sh|cmake|md|yaml|json)|^--[a-z]|::)", literal.strip()):
        return True
    if "<" in literal or ">" in literal:
        return True
    base = re.sub(r":\d+(?:-\d+)?$", "", literal).strip("<>")
    base = re.sub(r"\(.*\)$", "", base).rstrip("()")
    if literal.startswith("--"):
        base = re.split(r"=|\[", base, 1)[0]
        return base in corpus or base in paths
    if base in corpus or base in paths or base in tracked:
        return True
    if "/" in base and (c.ROOT / base).exists():
        return True
    if "/" in base and any(path.endswith(base) for path in tracked):
        return True
    if "::" in base:
        return all(part in corpus for part in base.split("::") if part)
    if "." in base and "/" not in base:
        return base.rsplit(".", 1)[-1].rstrip("()") in corpus
    return False


def source_corpus() -> tuple[str, list[str], set[str]]:
    chunks = []
    names = []
    tracked = set(subprocess.run(["git", "-c", f"safe.directory={c.ROOT}", "ls-files"], cwd=c.ROOT, capture_output=True, text=True, check=True).stdout.splitlines())
    for base in ("include", "source", "tools", "cmake", ".github", "test", "external"):
        root = c.ROOT / base
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix in {".hpp", ".h", ".cpp", ".c", ".sh", ".py", ".cmake", ".yml", ".yaml", ".txt", ".json", ".puml"}:
                chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
                names.append(path.relative_to(c.ROOT).as_posix())
    return "\n".join(chunks), names, tracked


def lane_count_findings(root: Path | None = None) -> list[tuple[str, str, str, str]]:
    """Report a sweep-report lane count that the process file contradicts."""
    base = root or c.ROOT
    path = base / "specs" / "055-rdct-upgrade" / "sweep-report.md"
    process = base / "specs" / "055-rdct-upgrade" / "process-requirements.yaml"
    if not path.is_file() or not process.is_file():
        return []
    data = c.load_yaml(process) or {}
    counts = Counter()
    for rec in data.get("requirements") or []:
        counts[str(rec.get("lane_step") or "")] += 1
    out = []
    seen: set[str] = set()
    header = None
    in_section = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            in_section = line.strip() == "## Retained process rows per lane step"
            header = None
            continue
        if not in_section:
            continue
        if not (line.startswith("|") and line.rstrip().endswith("|")):
            header = None
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if len(cells) < 2 or set("".join(cells)) <= set("-: "):
            continue
        lane, value = cells[0], cells[1]
        if lane == "Total" or not value.lstrip("-").isdigit():
            continue
        seen.add(lane)
        if counts.get(lane, 0) != int(value):
            out.append(("lane-count", path.relative_to(base).as_posix(),
                        f"line {number}",
                        f"{lane}: report {value}, file {counts.get(lane, 0)}"))
    for lane in c.LANE_STEPS:
        if lane not in seen:
            out.append(("lane-count", path.relative_to(base).as_posix(),
                        "table", f"{lane}: no row in the report"))
    return out


def findings() -> list[tuple[str, str, str, str]]:
    out = (list(coverage_claim_findings()) + list(lane_count_findings())
           + moved_id_findings())
    hosts = host_names()
    corpus, files, tracked = source_corpus()
    corpus_paths = "\n".join(files)
    for path, field, name in spec_host_findings():
        out.append(("host", path, field, name))
    for rid, field, text in records():
        if HOME.search(text):
            out.append(("home", rid, field, text))
        lane_match = LANE.search(text)
        if lane_match:
            token = lane_match.group(0)
            durable_pin = bool(re.fullmatch(r"[0-9a-f]{7,40}", token, re.I)) and bool(
                re.search(r"submodule commit|annotated tag|tag `v|submodule pin|expects commit", text, re.I)
            )
            if not durable_pin:
                out.append(("lane", rid, field, text))
        for match in HOST.finditer(text):
            if match.group(1) in hosts:
                out.append(("host", rid, field, match.group(1)))
        negated = re.search(r"(?:shall|does|must)\s+(?:not|carry no|contain no|have no|track no)|\bno\s+`|(?:contains|carries|tracks|names) no", text, re.I)
        for literal in re.findall(r"`([^`]{3,})`", text):
            if negated:
                continue
            if literal.startswith("--") and len(literal.split()) != 1:
                continue
            # Check paths, file names, flags, and qualified names. Plain prose
            # in backticks is not a source literal claim.
            if literal.startswith("SG-") or re.match(r"^[a-z]+:[a-z_/.-]+$", literal):
                continue
            if not re.search(r"(?:/|\.(?:hpp|cpp|py|sh|cmake|md|yaml|json)|^--[a-z]|::)", literal):
                continue
            if not literal_exists(literal, corpus, corpus_paths, tracked):
                out.append(("literal", rid, field, literal))
    return out


def process_lane_counts() -> Counter:
    path = c.ROOT / "specs" / "055-rdct-upgrade" / "process-requirements.yaml"
    data = c.load_yaml(path) or {}
    return Counter(str(rec.get("lane_step") or "") for rec in data.get("requirements") or [])


def report_text(found) -> str:
    kinds = Counter(kind for kind, _, _, _ in found)
    lines = ["# Sweep report", "", f"Findings: {len(found)}", ""]
    for kind, count in sorted(kinds.items()):
        lines.append(f"- {kind}: {count}")
    if found:
        lines.append("")
        for kind, rid, field, detail in found:
            lines.append(f"- {kind} `{rid}` `{field}` `{detail}`")
    lanes = process_lane_counts()
    names = sorted(set(c.LANE_STEPS) | {lane for lane in lanes if lane})
    lines += ["", "## Retained process rows per lane step", "",
              "| lane_step | Retained rows |", "|---|---:|"]
    for lane in names:
        lines.append(f"| {lane} | {lanes.get(lane, 0)} |")
    lines.append(f"| Total | {sum(lanes.values())} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fail", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args(argv)
    found = findings()
    if args.report:
        path = c.ROOT / "specs" / "055-rdct-upgrade" / "sweep-report.md"
        path.write_text(report_text(found), encoding="utf-8")
        print(path.relative_to(c.ROOT).as_posix())
    counts = Counter(kind for kind, _, _, _ in found)
    print(f"{len(found)} findings")
    for kind, count in sorted(counts.items()):
        print(f"{kind}: {count}")
    if args.fail and found:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
