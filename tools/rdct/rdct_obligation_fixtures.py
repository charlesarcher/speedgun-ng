#!/usr/bin/env python3
"""Fixtures for the obligation gate: template notes, clause nouns, and lane rows."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures" / "obligations"
sys.path.insert(0, str(HERE))


def load():
    spec = importlib.util.spec_from_file_location("rdct_obligations_fixture", HERE / "rdct_obligations.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(name: str, module) -> tuple[int, str]:
    root = FIXTURES / name
    module.MASTER = root / "master-obligations.yaml"
    module.LEDGER = root / "obligation-ledger.yaml"
    module.SUPERSEDED = root / "superseded.md"
    module.PROCESS = root / "process-requirements.yaml"
    found = module.errors(root)
    return (1 if found else 0), "\n".join(found)


def main() -> int:
    module = load()
    checks = [
        ("good", 0, ""),
        ("bad_template", 1, "the manual note is the template"),
        ("bad_template_equivalent", 1, "the manual note is the template"),
        ("bad_no_noun", 1, "the manual note names no clause noun"),
        ("bad_drop", 1, "OBLIG-DROP"),
        ("bad_process", 1, "fails the lane rule"),
        ("bad_superseded", 1, "reason repeats"),
        ("bad_superseded", 1, "ruling repeats"),
        ("bad_superseded_normalized", 1, "reason repeats"),
        ("bad_superseded_normalized", 1, "ruling repeats"),
        ("bad_superseded_template", 1, "the reason is the template prefix"),
        ("bad_superseded_template_sentence", 1, "carries the template sentence"),
        ("bad_superseded_repeat_sentence", 1, "repeats with"),
        ("good_superseded_distinct", 0, ""),
        ("bad_negated_platform", 1, "OBLIG-SEMANTIC-POLARITY"),
        ("bad_negated_master", 1, "OBLIG-SEMANTIC-POLARITY"),
        ("good_split_items", 0, ""),
        ("bad_split_items", 1,
         "OBLIG-SEMANTIC-NOUN ('SG-SCRATCH-001', 2): the clause noun gamma is not in the target statement"),
        ("good_hard_atoms", 0, ""),
        ("bad_hard_atoms", 1,
         "OBLIG-HARD-ATOM ('SG-SCRATCH-001', 0): the clause literal alpha is not in the target statement or an alias"),
        ("bad_hard_atoms", 1,
         "OBLIG-HARD-ATOM ('SG-SCRATCH-001', 0): the clause option --alpha is not in the target statement or an alias"),
        ("good_hard_number", 0, ""),
        ("bad_hard_number", 1,
         "OBLIG-HARD-ATOM ('SG-SCRATCH-001', 0): the clause number 42 is not in the target statement or an alias"),
        ("bad_criteria_only", 1, "OBLIG-MATCH ('SG-SCRATCH-001', 0)"),
        ("bad_semantic_number", 1,
         "OBLIG-HARD-ATOM ('SG-SCRATCH-001', 0): the clause number 13.0.0 is not in the target statement or an alias"),
        ("good_citation_numbers", 0, ""),
        ("good_citation_target_number", 0, ""),
        ("bad_citation_target_number", 1,
         "OBLIG-HARD-ATOM ('SG-SCRATCH-001', 0): the clause number 8 is not in the target statement or an alias"),
        ("good_criteria_atom", 0, ""),
    ]
    failures = 0
    for name, wanted, token in checks:
        code, output = run(name, module)
        if code != wanted or token not in output:
            failures += 1
            print(f"FAIL {name}: exit {code}, expected exit {wanted} with {token!r}\n{output}")
        else:
            print(f"PASS {name}: {token or 'no finding'}")
    print(f"rdct obligation fixtures: {len(checks) - failures}/{len(checks)} checks pass")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
