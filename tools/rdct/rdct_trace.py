"""Generate the RDCT traceability matrix. This report does not gate."""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c


CODE_LINE = re.compile(r"' Code:\s*(\S+)")


def approval_states(root: Path | None = None) -> dict[str, str]:
    root = Path(root).resolve() if root else c.ROOT
    path = root / "datamodel" / "requirements" / "approval_ledger.yaml"
    if not path.is_file():
        return {}
    data = c.load_yaml(path) or {}
    return {row.get("requirement"): row.get("decision") or "unreviewed"
            for row in data.get("approval") or [] if row.get("requirement")}


def code_lines(view: dict, root: Path | None = None) -> list[str]:
    root = Path(root).resolve() if root else c.ROOT
    path = root / str(view.get("source", ""))
    if not path.is_file():
        return []
    return CODE_LINE.findall(path.read_text(encoding="utf-8"))


def rows(root: Path | None = None) -> list[dict]:
    tests = {t["id"]: t for t in c.all_tests()}
    views = c.all_views()
    rationale = c.all_rationale()
    states = approval_states(root)
    def exists(tid: str) -> bool:
        if tid.startswith("case:"):
            rest = tid[len("case:"):]
            if "::" not in rest:
                return False
            ctest, case = rest.split("::", 1)
            entry = tests.get(ctest)
            return bool(entry and case in (entry.get("cases") or []))
        if tid.startswith("test:"):
            return tid[len("test:"):] in tests
        return False

    out = []
    for rec in c.all_requirements():
        rid = rec.get("id", "")
        rel = rec.get("relationships") or {}
        linked_views = [v for v in views if rid in (v.get("requirements") or [])]
        code_paths = sorted({path for view in linked_views for path in code_lines(view, root)})
        linked_rationale = [r.get("id", "") for r in rationale if rid in ((r.get("enforced_by") or {}).get("requirements") or [])]
        verified = rel.get("verified_by", []) or []
        out.append({
            "id": rid,
            "statement": rec.get("statement", ""),
            "type": rec.get("type", ""),
            "ears_pattern": rec.get("ears_pattern", ""),
            "satisfies": ";".join(rel.get("satisfies", []) or []),
            "usecases": ";".join(rel.get("usecases", []) or []),
            "design_views": ";".join(v.get("source", "") for v in linked_views),
            "design_rationale": ";".join(linked_rationale),
            "code_paths": ";".join(code_paths),
            "verification_method": (rec.get("verification") or {}).get("method", ""),
            "verified_by": ";".join(verified),
            "review_state": states.get(rid, "unreviewed"),
            "test_exists": ";".join(str(exists(tid)) for tid in verified),
        })
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["csv", "json"], default="json")
    parser.add_argument("--out", default=os.environ.get("RDCT_BUILD_DIR", str(c.ROOT / "build")) + "/generated/rdct/traceability")
    args = parser.parse_args(argv)
    data = rows()
    out = c.ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "json":
        path = out.with_suffix(".json")
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        path = out.with_suffix(".csv")
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(data[0]) if data else [])
            writer.writeheader()
            writer.writerows(data)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
