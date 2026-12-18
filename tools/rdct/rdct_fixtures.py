#!/usr/bin/env python3
"""Run every C1 static gate against its good and bad fixtures.

Each gate owns tools/rdct/fixtures/<gate>/. A good fixture must exit 0. A
bad_* fixture must exit non-zero and print the token in its expected.txt.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rdct_criteria
import check_ears
import rdct_deciding
import rdct_design
import rdct_mutation_audit
import rdct_pins
import rdct_process
import rdct_sweep

FIXTURES = HERE / "fixtures"


def run_gate(module, gate: str, directory: Path) -> tuple[int, str]:
    if gate == "ears":
        arguments = ["--store", str(directory / "datamodel/requirements"),
                     "--schemas", str(HERE.parents[1] / "datamodel/schemas")]
    else:
        arguments = ["--data-root", str(directory)]
    if gate == "mutation":
        arguments += ["--path", str(directory / "mutation-audit.md")]
    if gate == "process":
        arguments += ["--path", str(directory / "process-requirements.yaml")]
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
        code = module.main(arguments)
    return code, buffer.getvalue()


def main() -> int:
    gates = [
        ("ears", check_ears),
        ("deciding", rdct_deciding),
        ("criteria", rdct_criteria),
        ("design", rdct_design),
        ("mutation", rdct_mutation_audit),
        ("pins", rdct_pins),
        ("process", rdct_process),
    ]
    failures = 0
    checks = 0
    for gate, module in gates:
        base = FIXTURES / gate
        if not base.exists():
            print(f"FAIL {gate}: no fixture directory {base}")
            failures += 1
            continue
        for directory in sorted(base.glob("good*")):
            code, output = run_gate(module, gate, directory)
            checks += 1
            if code != 0:
                failures += 1
                print(f"FAIL {gate}/{directory.name}: exit {code}\n{output}")
            else:
                print(f"PASS {gate}/{directory.name}")
        for directory in sorted(base.glob("bad_*")):
            expected = (directory / "expected.txt").read_text(encoding="utf-8").strip()
            code, output = run_gate(module, gate, directory)
            checks += 1
            if code == 0 or expected not in output:
                failures += 1
                print(f"FAIL {gate}/{directory.name}: exit {code}, expected {expected}\n{output}")
            else:
                print(f"PASS {gate}/{directory.name}")
    checks += 1
    with tempfile.TemporaryDirectory(prefix="rdct-sweep-host-") as tmp:
        stage = Path(tmp) / "specs" / "055-rdct-upgrade"
        stage.mkdir(parents=True)
        planted = "".join(("thr", "awn"))
        (stage / "bad.md").write_text(f"The check shall run on {planted}.\n", encoding="utf-8")
        found = rdct_sweep.spec_host_findings(Path(tmp))
        if not found:
            failures += 1
            print("FAIL sweep/bad_host: planted host name not found")
        else:
            print("PASS sweep/bad_host")
    checks += 1
    good = FIXTURES / "sweep" / "good"
    if rdct_sweep.spec_host_findings(good):
        failures += 1
        print("FAIL sweep/good: clean fixture reported a host name")
    else:
        print("PASS sweep/good")
    print(f"rdct fixtures: {checks - failures}/{checks} checks pass")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
