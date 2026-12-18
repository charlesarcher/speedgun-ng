#!/usr/bin/env python3
"""Check requirement criteria and use-case filler text (055 B4, C1).

A criterion says what a tester observes: at least 12 words, no registry ID, no
template words, not a restatement of the statement (Jaccard below 0.8), and
unique across records. A use case holds no priority filler and no "path
reports an error" failure line.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

BANNED = ("cited source file", "exercises", "golden example")
PRIORITY_FILLER = re.compile(r"why this priority", re.I)
ERROR_FILLER = re.compile(r"path reports an error", re.I)
MIN_WORDS = 12
OBSERVABLE = (
    "exit", "status", "output", "line", "field", "value", "number", "error",
    "file", "state", "message", "print", "writ", "read", "report", "record",
    "emit", "contain", "equal", "show", "log", "return", "reject", "accept",
)
MODAL = re.compile(
    r"\b(?:shall|should|must|will|would|can|could|may|might|needs? to|has to|is required to)\b"
    r"|\bis able to\b", re.I)


def tokens(text: str) -> set[str]:
    return {x.lower() for x in re.findall(r"[A-Za-z0-9_]+", text)}


def jaccard(a: str, b: str) -> float:
    left, right = tokens(a), tokens(b)
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def load_store(root: Path) -> tuple[list[dict], list[dict]]:
    import yaml
    records: list[dict] = []
    usecases: list[dict] = []
    directory = requirements_dir(root)
    if not directory.exists():
        return records, usecases
    for path in sorted(directory.rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        records.extend(rec for rec in data.get("requirements") or [] if isinstance(rec, dict))
        usecases.extend(rec for rec in data.get("usecases") or [] if isinstance(rec, dict))
    return records, usecases


def strings(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        out = []
        for item in value:
            out.extend(strings(item))
        return out
    if isinstance(value, dict):
        out = []
        for item in value.values():
            out.extend(strings(item))
        return out
    return []


def errors(data_root: str | Path | None = None) -> list[str]:
    root = Path(data_root).resolve() if data_root else c.ROOT
    records, usecases = load_store(root)
    out: list[str] = []
    if not records:
        return ["CRITERIA-EMPTY: no requirement records under " + str(requirements_dir(root))]
    import yaml
    inventory = requirements_dir(root) / "test_inventory.yaml"
    entries = {}
    if inventory.is_file():
        data = yaml.safe_load(inventory.read_text(encoding="utf-8")) or {}
        entries = {t.get("id"): t for t in data.get("tests") or [] if isinstance(t, dict)}
    seen: dict[str, str] = {}
    for rec in records:
        rid = rec.get("id", "<missing>")
        criterion = (rec.get("verification") or {}).get("criteria")
        if not isinstance(criterion, str) or not criterion.strip():
            out.append(f"CRITERIA-SHORT {rid}: criteria is absent")
            continue
        if len(criterion.split()) < MIN_WORDS:
            out.append(f"CRITERIA-SHORT {rid}: fewer than {MIN_WORDS} words")
        if "SG-" in criterion:
            out.append(f"CRITERIA-ID {rid}: names a registry ID")
        lowered = criterion.lower()
        if any(word in lowered for word in BANNED):
            out.append(f"CRITERIA-TEMPLATE {rid}: cites a source file or a golden example")
        if any(phrase in lowered for phrase in (
                "record number", "this criterion", "the record also",
                "the named case", "the deciding case", "the named file")):
            out.append(f"CRITERIA-TEMPLATE {rid}: uses a template opening")
        if "the checked file" in lowered:
            out.append(f"CRITERIA-PLACEHOLDER {rid}: uses the placeholder 'the checked file'")
        suffix = str(rid).rsplit("-", 1)[-1]
        if suffix and re.search(rf"(?<!\d){re.escape(suffix)}(?!\d)", criterion):
            out.append(f"CRITERIA-ID {rid}: names its own record number")
        if jaccard(criterion, rec.get("statement", "")) >= 0.8:
            out.append(f"CRITERIA-RESTATE {rid}: restates the statement")
        if not any(char.isdigit() for char in criterion) and not any(word in lowered for word in OBSERVABLE):
            out.append(f"CRITERIA-OBSERVABLE {rid}: names no exit status, output, value, file, or state")
        if "prints PASS" in criterion or "prints pass" in criterion.lower():
            out.append(f"CRITERIA-TEMPLATE {rid}: uses PASS wording")
        if "after the assertion" in lowered:
            out.append(f"CRITERIA-TEMPLATE {rid}: uses assertion status wording")
        if "observed output value" in lowered:
            out.append(f"CRITERIA-TEMPLATE {rid}: uses observed-output wording")
        if "the ctest entry completes" in lowered:
            out.append(f"CRITERIA-TEMPLATE {rid}: uses entry-completion wording")
        if "confirms completes" in lowered:
            out.append(f"CRITERIA-TEMPLATE {rid}: uses completion wording")
        if re.search(r"\bPASS lines?\b", criterion, re.I):
            out.append(f"CRITERIA-TEMPLATE {rid}: uses PASS wording")
        modal = MODAL.search(criterion)
        if modal:
            out.append(f"CRITERIA-MODAL {rid}: states a modal obligation ({modal.group(0)})")
        for sentence in re.split(r"(?<=[.])\s+", criterion):
            if sentence and sentence[0].islower():
                out.append(f"CRITERIA-SENTENCE {rid}: a sentence starts with a lower-case letter")
        if re.search(r"\bRunning\s+[A-Za-z0-9_]+::", criterion):
            out.append(f"CRITERIA-TEMPLATE {rid}: names the deciding case")
        for sentence in re.split(r"(?<=[.])\s+", criterion):
            if sentence.startswith(("Given", "Input:")) and re.search(
                    r"\b(?:the|a|an|of|to|in|on|under|beside|and)[.]?$",
                    sentence.strip(), re.I):
                out.append(f"CRITERIA-TEMPLATE {rid}: sentence ends in a function word")
        split_sentences = re.split(r"(?<=[.])\s+", criterion)
        for position, sentence in enumerate(split_sentences[:-1]):
            if re.match(r"(?i)^given\b", sentence.strip()) and "," not in sentence:
                out.append(f"CRITERIA-TEMPLATE {rid}: a standalone Given fragment")
                break
        for sentence in re.split(r"(?<=[.])\s+", criterion):
            if re.search(
                    r"\b(?:the|a|an|of|to|in|and|or|what|which|that)[.]?$",
                    sentence.strip(), re.I):
                out.append(f"CRITERIA-TEMPLATE {rid}: sentence ends in a function word")
        dec = str((rec.get("verification") or {}).get("deciding", ""))
        m = re.match(r"case:([A-Za-z0-9_]+)::", dec)
        if m and m.group(1) in entries:
            sources = [str(s) for s in (entries[m.group(1)].get("sources") or [])]
            for named in re.findall(r"[A-Za-z0-9_./-]+\.(?:cpp|hpp|py|sh|json|yaml|md|txt)", criterion):
                if named not in sources and not any(named in src for src in sources):
                    out.append(f"CRITERIA-FILE {rid}: names {named}, which the deciding entry does not read")
        if criterion in seen:
            out.append(f"CRITERIA-DUPLICATE {rid}: same text as {seen[criterion]}")
        else:
            seen[criterion] = rid
    prefixes: dict[str, list[str]] = {}
    for rec in records:
        criterion = (rec.get("verification") or {}).get("criteria")
        if isinstance(criterion, str) and criterion.strip():
            prefix = " ".join(criterion.split()[:5]).lower()
            prefixes.setdefault(prefix, []).append(str(rec.get("id")))
    for rec in records:
        criterion = (rec.get("verification") or {}).get("criteria")
        if isinstance(criterion, str) and criterion.strip():
            prefix = " ".join(criterion.split()[:5]).lower()
            if len(prefixes.get(prefix, [])) > 20:
                out.append(f"CRITERIA-DUPLICATE {rec.get('id')}: first five words match more than 20 criteria")
    for uc in usecases:
        uid = uc.get("id", "<missing>")
        for text in strings(uc):
            if PRIORITY_FILLER.search(text):
                out.append(f"UC-FILLER {uid}: priority filler line")
                break
        for text in strings(uc):
            if ERROR_FILLER.search(text):
                out.append(f"UC-FILLER {uid}: failure path repeats the filler line")
                break
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors(args.data_root)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
        hollow = sum(1 for line in found if line.startswith("CRITERIA-"))
        filler = sum(1 for line in found if line.startswith("UC-FILLER"))
        print(f"{hollow} hollow criteria")
        print(f"{filler} filler use cases")
        print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
