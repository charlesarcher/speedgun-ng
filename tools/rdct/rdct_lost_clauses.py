#!/usr/bin/env python3
"""Read-only report-only audit of old clauses lost from current requirements."""
from __future__ import annotations
import argparse, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import rdct_obligations as ro

PATH_PROV = re.compile(
    r"`[^`]*\.(?:md|hpp|cpp|h|json|yaml|txt)(?::\d+(?:-\d+)?)?[^`]*`"
    r"|\b[\w./-]+\.(?:md|hpp|cpp|h|json|yaml|txt)\b|\bE-\d+\b", re.I)
RATIONALE = re.compile(r"\b(?:because|since|therefore|rejected|candidate)\b", re.I)


def sentences(text: str):
    t = re.sub(r"\s+", " ", str(text)).strip()
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(`\"])", t) if s.strip()]


def old_clauses(statement: str):
    out = []
    for s in sentences(statement):
        for seg in re.split(r";\s+", s):
            seg = seg.strip()
            if not seg:
                continue
            if "shall" in seg.lower():
                parts = ro.split_clauses(seg)
                if parts:
                    for p in parts:
                        out.append((p, True))
                else:
                    out.append((seg, True))
            else:
                out.append((seg, False))
    return out


def load_store(req_root: Path):
    out = {}
    for path in sorted(req_root.rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out[str(rec["id"])] = rec
    return out


def raw_target(rec):
    return ro.raw_target(rec)


def carry(need, raw, aliases=None):
    aliases = ro.alias_index(aliases or {})
    nouns = set(ro.key_nouns(raw))
    for n in need["nouns"]:
        if n in nouns:
            continue
        av = ro.norm(str(aliases.get(n, "")))
        if av and av in raw:
            continue
        return False
    alias_words = {ro.norm(str(v)) for v in aliases.values()}
    for field in ("literals", "numbers", "options", "files"):
        for value in need.get(field) or []:
            nv = ro.norm(str(value))
            if nv and nv not in raw and nv not in alias_words:
                return False
    return True


def load_root(root: Path):
    spec = root / "specs" / "055-rdct-upgrade"
    master_p = root / "master-obligations.yaml" if (root / "master-obligations.yaml").is_file() else spec / "master-obligations.yaml"
    ledger_p = root / "obligation-ledger.yaml" if (root / "obligation-ledger.yaml").is_file() else spec / "obligation-ledger.yaml"
    sup_p = root / "superseded.md" if (root / "superseded.md").is_file() else spec / "superseded.md"
    req_root = root / "datamodel" / "requirements"
    master = yaml.safe_load(master_p.read_text(encoding="utf-8"))
    records = master.get("records") if isinstance(master, dict) else master
    reqs = load_store(req_root)
    ledger_rows = yaml.safe_load(ledger_p.read_text(encoding="utf-8")) or []
    sup_rows = yaml.safe_load(sup_p.read_text(encoding="utf-8")) or []
    return records or [], reqs, ledger_rows, sup_rows


def audit(root: Path):
    records, reqs, ledger_rows, sup_rows = load_root(root)
    led_by = defaultdict(list)
    for r in ledger_rows:
        if isinstance(r, dict):
            led_by[str(r.get("master_id"))].append(r)
    sup_by = defaultdict(list)
    for r in sup_rows:
        if isinstance(r, dict):
            sup_by[str(r.get("master_id"))].append(r)
    children = defaultdict(list)
    for rid in reqs:
        if "." in rid:
            base = rid.split(".")[0]
            if base in reqs:
                children[base].append(rid)
    counts = Counter()
    lines = []
    lost_records = set()
    for rec in records:
        mid = str(rec.get("id"))
        stmt = str(rec.get("statement") or "")
        cur = reqs.get(mid)
        cur_stmt = str(cur.get("statement") or "") if cur is not None else ""
        for idx, (clause, from_shall) in enumerate(old_clauses(stmt)):
            need = ro.atoms(clause)
            cls = "NORMATIVE" if from_shall else (
                "PROVENANCE-RATIONALE" if (PATH_PROV.search(clause) or RATIONALE.search(clause)) else "NORMATIVE")
            retained = False
            if cur is not None and carry(need, raw_target(cur), {}):
                retained = True
            if retained:
                counts[(cls, "RETAINED")] += 1
                continue
            disposed = False
            target = None
            evidence = ""
            nclause = ro.norm(clause)
            for lr in led_by.get(mid, []):
                ltext = ro.norm(str(lr.get("text") or ""))
                if not ltext or not (ltext == nclause or nclause in ltext or ltext in nclause):
                    continue
                req_id = str(lr.get("requirement") or "")
                if req_id == "superseded":
                    continue
                trec = reqs.get(req_id)
                if trec is None:
                    continue
                if carry(need, raw_target(trec), lr.get("aliases") or {}):
                    disposed = True
                    target = req_id
                    evidence = str(lr.get("note") or lr.get("reason") or "")
                    break
            if not disposed:
                for cid in children.get(mid, []):
                    if carry(need, raw_target(reqs[cid]), {}):
                        disposed = True
                        target = cid
                        evidence = str(reqs[cid].get("statement") or "")
                        break
            if not disposed:
                for se in sup_by.get(mid, []):
                    if (ro.norm(str(se.get("text") or "")) == nclause
                            and str(se.get("reason") or "").strip()
                            and str(se.get("ruling") or "").strip()):
                        disposed = True
                        target = "superseded"
                        evidence = str(se.get("reason") or "")
                        break
            status = "DISPOSED" if disposed else "LOST"
            counts[(cls, status)] += 1
            if status == "LOST":
                lost_records.add(mid)
            lines.append(
                f"CLAUSE-AUDIT {mid} UNIT={idx} CLASS={cls} STATUS={status} "
                f"OLD={json.dumps(clause, ensure_ascii=False)} "
                f"CURRENT={json.dumps(cur_stmt, ensure_ascii=False)} "
                f"TARGET={target or '-'} EVIDENCE={json.dumps(evidence[:240], ensure_ascii=False)}")
    total = sum(counts.values())
    header = (f"CLAUSE-AUDIT SUMMARY TOTAL={total} "
              f"NORMATIVE_RETAINED={counts[('NORMATIVE','RETAINED')]} "
              f"NORMATIVE_DISPOSED={counts[('NORMATIVE','DISPOSED')]} "
              f"NORMATIVE_LOST={counts[('NORMATIVE','LOST')]} "
              f"PROVENANCE-RATIONALE_RETAINED={counts[('PROVENANCE-RATIONALE','RETAINED')]} "
              f"PROVENANCE-RATIONALE_DISPOSED={counts[('PROVENANCE-RATIONALE','DISPOSED')]} "
              f"PROVENANCE-RATIONALE_LOST={counts[('PROVENANCE-RATIONALE','LOST')]} "
              f"LOST_RECORDS={len(lost_records)} LOST_LINES={counts[('NORMATIVE','LOST')] + counts[('PROVENANCE-RATIONALE','LOST')]}")
    return header, lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default=None)
    args = ap.parse_args(argv)
    root = Path(args.data_root).resolve() if args.data_root else DEFAULT_ROOT
    header, lines = audit(root)
    print(header)
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
