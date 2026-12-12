#!/usr/bin/env python3
"""Compare every master obligation unit with the current requirement store."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

ROOT = c.ROOT
MASTER = ROOT / "specs" / "055-rdct-upgrade" / "master-obligations.yaml"
LEDGER = ROOT / "specs" / "055-rdct-upgrade" / "obligation-ledger.yaml"
SUPERSEDED = ROOT / "specs" / "055-rdct-upgrade" / "superseded.md"
MATCHES = {"exact", "semantic", "criteria-only", "superseded", "manual", "allowed-process"}
STOP = set("the a an and or of to in on for by with from as is are be it its this that shall not no every each any one two three new old after before when where which who whom whose what how than then so such same other more most only also into over under above below between within without".split())


def norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", str(text).lower()).split())


def toks(text: str) -> set[str]:
    return {word for word in norm(text).split() if word not in STOP and len(word) > 1}


def split_clauses(statement: str) -> list[str]:
    """Split a master statement into one clause per shall, keeping each subject."""
    out = []
    for sentence in re.split(r"(?<=[.])\s+", statement):
        if "shall" not in sentence.lower():
            continue
        for segment in re.split(r";\s+", sentence):
            parts = re.split(r"(?i)\s+shall\s+", segment)
            if len(parts) < 2:
                continue
            subject = parts[0].strip()
            for verb in parts[1:]:
                clause = f"{subject} shall {verb.strip()}".strip()
                if clause:
                    out.append(clause)
    return out


def master_units():
    import yaml
    data = yaml.safe_load(MASTER.read_text(encoding="utf-8"))
    rows = data.get("records") if isinstance(data, dict) else data
    out = []
    superseded = norm(SUPERSEDED.read_text(encoding="utf-8")) if SUPERSEDED.is_file() else ""
    for rec in rows or []:
        statement = rec.get("statement", "")
        if statement and norm(statement) in superseded:
            out.append({"master_id": rec["id"], "unit": 0, "text": statement.strip()})
            continue
        for index, clause in enumerate(split_clauses(statement)):
            out.append({"master_id": rec["id"], "unit": index, "text": clause.strip()})
    return out


def store():
    out = {}
    for path in sorted((ROOT / "datamodel" / "requirements").rglob("*.yaml")):
        try:
            import yaml
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out[str(rec["id"])] = rec
    process = ROOT / "specs" / "055-rdct-upgrade" / "process-requirements.yaml"
    if process.is_file():
        import yaml
        pdata = yaml.safe_load(process.read_text(encoding="utf-8")) or {}
        for rec in pdata.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out.setdefault(str(rec["id"]), rec)
    return out


def content_tokens(text: str) -> set[str]:
    out = set()
    for word in norm(text).split():
        if word in STOP or len(word) < 3:
            continue
        if any(ch.isdigit() for ch in word):
            continue
        out.add(word)
    return out


def cover(unit: str, text: str) -> float:
    wanted = content_tokens(unit)
    if not wanted:
        return 0.0
    return len(wanted & content_tokens(text)) / len(wanted)


def best_match(unit: str, master_id: str, rows: dict):
    unit_n = norm(unit)
    exact = [rid for rid, rec in rows.items()
             if unit_n and unit_n in norm(rec.get("statement", ""))]
    if exact:
        return exact[0], "exact", f"the current statement {exact[0]} carries the master sentence"
    best = None
    for rid, rec in rows.items():
        statement = rec.get("statement", "")
        score = cover(unit, statement)
        if score >= 0.55 and (best is None or score > best[0]):
            best = (score, rid, statement, "semantic")
        criteria = (rec.get("verification") or {}).get("criteria", "")
        cscore = cover(unit, criteria)
        if cscore >= 0.55 and (best is None or cscore > best[0]):
            best = (cscore, rid, criteria, "criteria-only")
    if best is None:
        return None, None, ""
    score, rid, sentence, match = best
    snippet = re.sub(r"\s+", " ", sentence).strip()[:160]
    return rid, match, f"score {score:.2f} against {rid}: {snippet}"


def build_ledger():
    import yaml
    rows = store()
    superseded_n = norm(SUPERSEDED.read_text(encoding="utf-8"))
    ledger = []
    for unit in master_units():
        req, match, reason = best_match(unit["text"], unit["master_id"], rows)
        if req is None and norm(unit["text"]) in superseded_n:
            req, match, reason = "superseded", "superseded", "the superseded ledger carries the full master text"
        ledger.append({"master_id": unit["master_id"], "unit": unit["unit"],
                       "text": unit["text"], "requirement": req,
                       "match": match, "reason": reason})
    LEDGER.write_text(yaml.dump(ledger, sort_keys=False, width=100, allow_unicode=True), encoding="utf-8")
    return ledger


def errors(root: Path) -> list[str]:
    import yaml
    rows = store()
    ledger_rows = yaml.safe_load(LEDGER.read_text(encoding="utf-8")) if LEDGER.is_file() else []
    if not isinstance(ledger_rows, list):
        return ["OBLIG-LEDGER: the ledger is not a list"]
    expected = {(u["master_id"], u["unit"]) for u in master_units()}
    seen = set()
    out = []
    for row in ledger_rows:
        key = (row.get("master_id"), row.get("unit"))
        seen.add(key)
        req = row.get("requirement")
        if not req:
            out.append(f"OBLIG-DROP {key}: no current requirement states the master sentence")
            continue
        if row.get("match") not in MATCHES:
            out.append(f"OBLIG-MATCH {key}: match {row.get('match')!r} is not exact, semantic, criteria-only, or superseded")
        if row.get("match") == "manual":
            note = str(row.get("note") or row.get("reason") or "")
            if len(note.split()) < 12:
                out.append(f"OBLIG-MANUAL {key}: the manual note holds fewer than 12 words")
            target = rows.get(req) if req != "superseded" else None
            if target is not None and not (target.get("verification") or {}).get("deciding"):
                out.append(f"OBLIG-MANUAL {key}: the mapped requirement has no deciding case")
        if row.get("match") == "superseded":
            superseded_text = SUPERSEDED.read_text(encoding="utf-8") if SUPERSEDED.is_file() else ""
            if norm(row.get("text", "")) not in norm(superseded_text):
                out.append(f"OBLIG-SUPERSEDED {key}: superseded.md holds no row for this master text")
        if req != "superseded" and req not in rows:
            out.append(f"OBLIG-UNKNOWN {key}: requirement {req} is not in the store")
        if not row.get("reason"):
            out.append(f"OBLIG-REASON {key}: no reason stands")
    for key in sorted(expected - seen):
        out.append(f"OBLIG-MISSING {key}: the ledger holds no row")
    for key in sorted(seen - expected):
        out.append(f"OBLIG-EXTRA {key}: the ledger names no master sentence")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--write-ledger", action="store_true")
    args = parser.parse_args(argv)
    if args.write_ledger:
        rows = build_ledger()
        found = errors(ROOT)
        print(f"{len(rows)} rows, {sum(1 for r in rows if not r['requirement'])} with no requirement")
        for line in found:
            print(line)
        return 0 if not found else 1
    root = Path(args.data_root).resolve() if args.data_root else ROOT
    found = errors(root)
    for line in found:
        print(line)
    print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
