#!/usr/bin/env python3
"""Fixture harness for tools/docs/report_shape.py (contracts/report-shape.md S-5).

The mask golden pairs are pinned constants checked in both directions. The
end-to-end cases run the tool against a scratch page and a fake binary
script that prints pinned stdout, so the planted failure proves the
comparison can fail, not only the fold. The runner imports the mask and the
comparator: with the tool absent, that import is the red state.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "docs"))

try:
    from report_shape import classify, compare, mask
except ImportError as error:
    print(f"red state: the report shape gate has no tool: {error}")
    raise SystemExit(1)

STDOUT = (
    "speedgun-ng 0.8.0 build=Release",
    "bmSum    iterations=1048576  real time/iter (ns)=  660.5  "
    "cpu time/iter (ns)=  659.4  overhead floor (ns)=680.000  endpoint samples=2",
    "bmTouch  iterations=52428800  real time/iter (ns)=0.12  "
    "cpu time/iter (ns)=0.11  overhead floor (ns)=681.000  endpoint samples=2",
)
AGGREGATE = (
    "bmSum     AGGREGATE  primary time/iter (ns) mean=660.1 median=660.1 "
    "sd=1.2 cv=0.0018 min=659.4 max=660.5 n=2"
)
# 019 FR-006: a program that opens counters prints one column per name after
# the metric fields and one statistic line per name in the aggregate family.
COUNTER_ROW = STDOUT[1] + "  bytes_per_second=1048576.0"
COUNTER_STAT = (
    "bmSum            bytes_per_second mean=1048576.0 median=1048576.0 "
    "sd=1.2 cv=0.0018 min=1048575.0 max=1048577.0 n=2"
)
# 019 FR-011: a labeled row carries the trailing label field, and the
# aggregate carries it only when every repetition shares it.
LABEL_ROW = STDOUT[1] + "  label=avx2"
LABEL_AGGREGATE = AGGREGATE + "  label=avx2"
# 020 FR-025, FR-026: a threaded result prints one disclosure line after its
# rows, and one noise warning line after that result when its spinning
# contexts share one cpu or outnumber the cpus the host has online. The
# account flag stands after a slot that named a cpu, so the no-pin line
# holds the wait mode and the placement word.
DISCLOSURE = "  contexts=2  ctx0=SPIN/NO_PIN  ctx1=SPIN/NO_PIN"
PINNED = "  contexts=2  ctx0=SPIN/3/applied  ctx1=SPIN/7/applied"
WARNING = "warning: spinning contexts oversubscribed (2 spin, 8 cpus)"
THREAD_RUN = (STDOUT[0], STDOUT[1], DISCLOSURE, WARNING)


# 033 FR-042: the pre-check block prints one unit per measured cpu and the
# probe fold block one value and one disclosure line per probe cpu, so the
# comparison reads the cpus the host gives the run as one occurrence on both
# sides. The pairs below pin which counts fold away and which lines still
# stand on their own name.
def precheck_unit(cpu: int, role: str) -> tuple[str, ...]:
    """One measured cpu of the pre-check block: the header, one stats line and
    one attribution line, the lines the fold groups as one unit."""
    return (
        f"precheck cpu {cpu} ({role})",
        "gapCount: 0",
        "switch delta: 0, schedule delta: 0 (source: /proc/schedstat)",
    )


HOST_SETTINGS = (
    "host settings: isolcpus=not available nohz_full=not available "
    "rcu_nocbs=not available",
)
GOVERNORS = (
    "governor: cpu 0 powersave (source: /sys devices system cpu "
    "scaling_governor)",
    "governor: cpu 24 powersave (source: /sys devices system cpu "
    "scaling_governor)",
)
AFFINITY = (
    "irq affinity: cpu 0 0,1,2 (source: /proc/irq)",
    "irq affinity: cpu 24 0,1,2 (source: /proc/irq)",
)
PINNING = ("pinning candidates: cpu 0 0.00 cpu 24 0.00",)
PROBE_BLOCK = (
    "jitter probe: cpus 0,24,1",
    "gapCount: 0 0 0",
    "gapsPerSecond: 0.00 0.00 0.00",
    "jitter: probe on cpus 0,24,1",
    "jitter: cpu 0 kept 0 dropped 0",
    "jitter: cpu 24 kept 0 dropped 0",
    "jitter: cpu 1 kept 0 dropped 0",
    "jitter: split and percentiles use the kept gaps only",
)
# One host's probe run: two planned cpus and one candidate cpu measured, three
# cpus probed.
PROBE_RUN = (
    STDOUT[0],
    *precheck_unit(0, "planned"),
    *precheck_unit(24, "planned"),
    *precheck_unit(1, "candidate"),
    *HOST_SETTINGS, *GOVERNORS, *AFFINITY, *PINNING,
    STDOUT[1],
    *PROBE_BLOCK,
)
# The same run on a host that leaves no cpu for a candidate: the candidate unit
# stands unprinted and the block says so once beside the host settings (034
# console contract, the empty-candidate-set answer).
NO_CANDIDATE_RUN = (
    STDOUT[0],
    *precheck_unit(0, "planned"),
    *precheck_unit(24, "planned"),
    *HOST_SETTINGS, *GOVERNORS, *AFFINITY,
    "precheck candidates: none",
    *PINNING,
    STDOUT[1],
    *PROBE_BLOCK,
)
# The same run on a host that leaves an L3 group with no free cpu, which the
# probe block discloses (027 FR-035).
SKIPPED_GROUP_RUN = (*PROBE_RUN, "jitter: skipped L3 group(s) 0")
# A run whose candidate cpu stands between the two planned cpus, and the block
# that leaves that unit out of the middle rather than off the end.
MIDDLE_CANDIDATE_RUN = (
    STDOUT[0],
    *precheck_unit(0, "planned"),
    *precheck_unit(1, "candidate"),
    *precheck_unit(24, "planned"),
    *HOST_SETTINGS, *GOVERNORS, *AFFINITY, *PINNING,
    STDOUT[1],
    *PROBE_BLOCK,
)
MIDDLE_CANDIDATE_BLOCK = (
    STDOUT[0],
    *precheck_unit(0, "planned"),
    *precheck_unit(24, "planned"),
    *HOST_SETTINGS, *GOVERNORS, *AFFINITY, *PINNING,
    STDOUT[1],
    *PROBE_BLOCK,
)
# A probe fold field that holds one value where the cpu list names three cpus.
ONE_VALUE_RUN = tuple(
    line.replace("gapCount: 0 0 0", "gapCount: 0") for line in PROBE_RUN
)
# specs/043 FR-011, FR-019: one FWQ run. The calibration group of four prints
# one column per probe cpu ahead of the batch, outside the fold block, and the
# series and period lines print one column per probe cpu inside it. The method
# word is the one token of the group that keeps its bytes, so the pair below
# fails a block recorded from the fwq method against a run of the ftq one.
CALIBRATION_FWQ = (
    "method: fwq fwq fwq",
    "workCount: 1 1 1",
    "targetNs: 1000 1000 1000",
    "calibrationSpanNs: 673555680 673387344 336998382",
)
SERIES_FWQ = (
    "jitter probe: cpus 0,24,1",
    "gapCount: 0 0 0",
    "sampleCount: 65536 65536 65536",
    "meanValue: 65.37 66.70 61.52",
    "period1Ns: 1071063 2185596 2752512",
    "period5Ns: 1428084 728532 550502",
    "period1Power: 1.00 1.00 1.00",
    "period5Power: 0.32 0.07 0.16",
    "jitter: probe on cpus 0,24,1",
    "jitter: cpu 0 kept 0 dropped 0",
    "jitter: cpu 24 kept 0 dropped 0",
    "jitter: cpu 1 kept 0 dropped 0",
    "jitter: split and percentiles use the kept gaps only",
)
FWQ_RUN = (STDOUT[0], *CALIBRATION_FWQ, STDOUT[1], *SERIES_FWQ)
# The same program on a host that gives the run one probe cpu: every column
# count the host sets folds out of both sides, the field names and the method
# word keeping their bytes.
FWQ_RUN_ONE = (
    STDOUT[0],
    "method: fwq",
    "workCount: 1",
    "targetNs: 1000",
    "calibrationSpanNs: 673555680",
    STDOUT[1],
    "jitter probe: cpus 0",
    "gapCount: 0",
    "sampleCount: 65536",
    "meanValue: 65.37",
    "period1Ns: 1071063",
    "period5Ns: 0",
    "period1Power: 1.00",
    "period5Power: 0.00",
    "jitter: probe on cpus 0",
    "jitter: cpu 0 kept 0 dropped 0",
    "jitter: split and percentiles use the kept gaps only",
)
FTQ_RUN = tuple(line.replace("method: fwq", "method: ftq") for line in FWQ_RUN)

FAILURES: list[str] = []


def check(case: str, ok: bool, detail: str = "", rdct: tuple[str, ...] = ()) -> None:
    for token in rdct:
        print(f"RDCT-CASE {token} BEGIN")
        print(f"RDCT-CASE {token} {'PASS' if ok else 'FAIL'}")
    if ok:
        print(f"PASS {case}")
        return
    FAILURES.append(f"{case}: {detail}")
    print(f"FAIL {case}: {detail}")


def golden_pairs() -> None:
    digits = list(STDOUT[1].split())
    other = list(digits)
    other[1] = "iterations=2097152"
    check("a digit-run change folds equal",
          mask(" ".join(digits)) == mask(" ".join(other)),
          f"{mask(' '.join(digits))!r} against {mask(' '.join(other))!r}",
          rdct=("report_shape_fixtures::digit_difference",))

    spread = STDOUT[1].replace("real  time/iter", "real time/iter")
    check("a whitespace-run change folds equal",
          mask(STDOUT[1]) == mask(spread),
          f"{mask(STDOUT[1])!r} against {mask(spread)!r}")

    renamed = STDOUT[1].replace("real time/iter", "wall time/iter")
    check("a header rename folds different",
          mask(STDOUT[1]) != mask(renamed), "both folded to the same shape",
          rdct=("report_shape_fixtures::column_missing_or_renamed",))

    wider = STDOUT[1].replace("iterations=1048576", "iterations=10485760")
    check("a width-only change folds equal",
          mask(STDOUT[1]) == mask(wider),
          f"{mask(STDOUT[1])!r} against {mask(wider)!r}")

    eaten = STDOUT[1].replace("real time/iter (ns)=  660.5",
                              "real time/iter (ns)=11052.473")
    check("a wider value that eats the padding after an equals sign folds equal",
          mask(STDOUT[1]) == mask(eaten),
          f"{mask(STDOUT[1])!r} against {mask(eaten)!r}")

    other_build = STDOUT[0].replace("build=Release", "build=Sanitize")
    check("a build field naming another build folds equal",
          mask(STDOUT[0]) == mask(other_build),
          f"{mask(STDOUT[0])!r} against {mask(other_build)!r}")

    renamed_field = STDOUT[0].replace("build=Release", "built=Release")
    check("a renamed build field folds different",
          mask(STDOUT[0]) != mask(renamed_field), "both folded to the same shape")

    check("a cpu index with no space folds to the spaced form",
          mask("warning: cpu16 noisePercent 37.03 maxValue 4914")
          == mask("warning: cpu 16 noisePercent 37.03 maxValue 4914"),
          "the cpu index kept two shapes")

    # The fit column's value is the class the run chose, so a build that measures
    # differently may print another class for the same program.
    fitted = STDOUT[1] + "  BIG_O  time/iter N (    0.243)"
    other_class = STDOUT[1] + "  BIG_O  time/iter NlgN (    0.169)"
    check("a fitted complexity class the run chose differently folds equal",
          mask(fitted) == mask(other_class),
          f"{mask(fitted)!r} against {mask(other_class)!r}")

    quadratic = STDOUT[1] + "  BIG_O  time/iter N^2 (  104.5)"
    check("a quadratic curve and a linear one fold equal",
          mask(quadratic) == mask(fitted),
          f"{mask(quadratic)!r} against {mask(fitted)!r}")

    constant = STDOUT[1] + "  BIG_O  time/iter 1 (    7.500)"
    user_curve = STDOUT[1] + "  BIG_O  time/iter f(N) (    7.500)"
    check("the constant curve and a user curve fold equal",
          mask(constant) == mask(user_curve),
          f"{mask(constant)!r} against {mask(user_curve)!r}")

    wide = STDOUT[1] + "  BIG_O  time/iter N (999999.999)"
    check("a coefficient wide enough to eat the paren padding folds equal",
          mask(wide) == mask(fitted),
          f"{mask(wide)!r} against {mask(fitted)!r}")

    plain = STDOUT[1] + "  time/iter N (    0.243)"
    other_word = STDOUT[1] + "  time/iter NlgN (    0.243)"
    check("a class word on a line the fit column does not mark folds different",
          mask(plain) != mask(other_word), "both folded to the same shape")

    name = "bmNRows  BIG_O  time/iter N (0.250)"
    check("a benchmark name holding the class letters is not folded",
          mask(name).startswith("bmNRows BIG_O time/iter #"), mask(name))

    check("a missing aggregate line is a comparator finding",
          any("omits" in line for line in compare(list(STDOUT), [*STDOUT[:1], STDOUT[1],
                                                        AGGREGATE, STDOUT[2]])),
          "the comparator saw no difference")

    wider_counter = COUNTER_ROW.replace("bytes_per_second=1048576.0",
                                       "bytes_per_second=    1048576.02")
    check("a counter column whose value eats the field padding folds equal",
          mask(COUNTER_ROW) == mask(wider_counter),
          f"{mask(COUNTER_ROW)!r} against {mask(wider_counter)!r}")

    renamed_counter = COUNTER_ROW.replace("bytes_per_second", "items_per_second")
    check("a renamed counter column folds different",
          mask(COUNTER_ROW) != mask(renamed_counter),
          "both folded to the same shape")

    check("a counter statistic line classifies as a statistic line",
          "omits this statistic line" in " ".join(
              compare(list(STDOUT), [*STDOUT, COUNTER_STAT])),
          compare(list(STDOUT), [*STDOUT, COUNTER_STAT])[:1])

    # FR-011: the label is a field of the row shape, so the fold keeps it and
    # a block that leaves it out cannot describe a run that prints it.
    check("a row that carries a label folds different from one that does not",
          mask(LABEL_ROW) != mask(STDOUT[1]),
          f"{mask(LABEL_ROW)!r} against {mask(STDOUT[1])!r}")

    other_label = LABEL_ROW.replace("label=avx2", "label=sse")
    check("another label text folds different",
          mask(LABEL_ROW) != mask(other_label),
          f"{mask(LABEL_ROW)!r} against {mask(other_label)!r}")

    check("an aggregate that carries the shared label folds different",
          mask(LABEL_AGGREGATE) != mask(AGGREGATE),
          f"{mask(LABEL_AGGREGATE)!r} against {mask(AGGREGATE)!r}")

    check("a labeled row still classifies as a row line",
          "row line differs" in " ".join(compare([LABEL_ROW], [STDOUT[1]])),
          " ".join(compare([LABEL_ROW], [STDOUT[1]]))[:1])

    # 020 FR-025, FR-026: the counts of the disclosure line and of the noise
    # warning belong to the run, the mode words and the fixed wording do not.
    other_counts = (
        "  contexts=4  ctx1=SPIN/NO_PIN"
        "  ctx3=SPIN/NO_PIN"
    )
    check("another context count and index fold equal",
          mask(DISCLOSURE) == mask(other_counts),
          f"{mask(DISCLOSURE)!r} against {mask(other_counts)!r}")

    other_cpus = "  contexts=2  ctx0=SPIN/12/applied  ctx1=SPIN/70/applied"
    check("another pinned cpu index folds equal",
          mask(PINNED) == mask(other_cpus),
          f"{mask(PINNED)!r} against {mask(other_cpus)!r}")

    check("a flipped applied flag folds different",
          mask(PINNED) != mask(PINNED.replace("applied", "unapplied")),
          "both folded to the same shape")

    # FR-025: the flag belongs to the shape of the field, so a block that
    # prints one cannot describe a run whose slot named no cpu.
    flagless = "  contexts=2  ctx0=SPIN/NO_PIN"
    check("a present account flag folds different from an absent one",
          mask(flagless + "/applied") != mask(flagless),
          "both folded to the same shape")

    other_mode = DISCLOSURE.replace("SPIN", "BLOCK")
    check("another wait mode folds different",
          mask(DISCLOSURE) != mask(other_mode), "both folded to the same shape")

    renamed_placement = DISCLOSURE.replace("NO_PIN", "NONE")
    check("a renamed placement token folds different",
          mask(DISCLOSURE) != mask(renamed_placement),
          "both folded to the same shape")

    renamed_field = DISCLOSURE.replace("ctx0", "context0")
    check("a renamed context field folds different",
          mask(DISCLOSURE) != mask(renamed_field), "both folded to the same shape")

    other_warning = "warning: spinning contexts oversubscribed (5 spin, 24 cpus)"
    check("another spin and cpu count fold equal",
          mask(WARNING) == mask(other_warning),
          f"{mask(WARNING)!r} against {mask(other_warning)!r}")

    renamed_warning = WARNING.replace("oversubscribed", "over subscribed")
    check("a renamed noise warning token folds different",
          mask(WARNING) != mask(renamed_warning), "both folded to the same shape")

    # specs/034 FR-017, FR-018: the pre-check block's host-owned words fold
    # beside the run-owned values: the float edge words an unlucky window
    # prints, the governor a host runs, the kernel setting values and the irq
    # affinity list the host states, each beside the source token that keeps
    # its bytes.
    quiet = "gapsPerSecond: 259.19"
    unlucky = "gapsPerSecond: inf"
    check("a float edge word a kept-single-gap window prints folds equal",
          mask(quiet) == mask(unlucky),
          f"{mask(quiet)!r} against {mask(unlucky)!r}")

    check("a nan figure folds equal beside a figure",
          mask("totalPercent: 0.22") == mask("totalPercent: nan"),
          f"{mask('totalPercent: 0.22')!r} against {mask('totalPercent: nan')!r}")

    governor = ("governor: cpu 24 powersave "
                "(source: /sys devices system cpu scaling_governor)")
    other_governor = governor.replace("powersave", "performance")
    check("another governor a host runs folds equal",
          mask(governor) == mask(other_governor),
          f"{mask(governor)!r} against {mask(other_governor)!r}")

    absent_governor = governor.replace("powersave", "not available")
    check("an absent governor folds equal beside a stated one",
          mask(governor) == mask(absent_governor),
          f"{mask(governor)!r} against {mask(absent_governor)!r}")

    renamed_governor_source = governor.replace("scaling_governor", "scaling_driver")
    check("a renamed governor source folds different",
          mask(governor) != mask(renamed_governor_source),
          "both folded to the same shape")

    settings = ("host settings: isolcpus=not available nohz_full=not available "
                "rcu_nocbs=not available")
    stated = "host settings: isolcpus=2-3 nohz_full=1 rcu_nocbs=0-1"
    check("the kernel settings a host states fold equal beside absent ones",
          mask(settings) == mask(stated),
          f"{mask(settings)!r} against {mask(stated)!r}")

    renamed_setting = stated.replace("isolcpus", "isolcpus-set")
    check("a renamed kernel setting folds different",
          mask(stated) != mask(renamed_setting), "both folded to the same shape")

    affinity = ("irq affinity: cpu 24 " + ",".join(str(n) for n in range(1, 40))
                + " (source: /proc/irq)")
    short_affinity = "irq affinity: cpu 24 not available (source: /proc/irq)"
    check("an irq affinity list folds equal beside an absent one",
          mask(affinity) == mask(short_affinity),
          f"{mask(affinity)!r} against {mask(short_affinity)!r}")

    renamed_affinity_source = affinity.replace("/proc/irq", "/proc/irqs")
    check("a renamed affinity source folds different",
          mask(affinity) != mask(renamed_affinity_source),
          "both folded to the same shape")

    renamed_kind = "softirq TIMER delta: 3 (source: /proc/softirqs)"
    other_kind = "softirq TIMERS delta: 3 (source: /proc/softirqs)"
    check("a renamed softirq kind folds different",
          mask(renamed_kind) != mask(other_kind), "both folded to the same shape")

    interrupts = "interrupts delta: 156 (source: /proc/interrupts)"
    absent_interrupts = "interrupts delta: not available (source: /proc/interrupts)"
    check("an attribution delta figure folds equal beside an absent one",
          mask(interrupts) == mask(absent_interrupts),
          f"{mask(interrupts)!r} against {mask(absent_interrupts)!r}")

    renamed_interrupts_source = interrupts.replace("/proc/interrupts",
                                                   "/proc/misread")
    check("a renamed attribution source folds different",
          mask(interrupts) != mask(renamed_interrupts_source),
          "both folded to the same shape")

    softirq = "softirq TIMER delta: 3 (source: /proc/softirqs)"
    absent_softirq = "softirq TIMER delta: not available (source: /proc/softirqs)"
    check("an absent softirq delta folds equal beside a stated one",
          mask(softirq) == mask(absent_softirq),
          f"{mask(softirq)!r} against {mask(absent_softirq)!r}")

    schedstat = "switch delta: 5, schedule delta: 40 (source: /proc/schedstat)"
    absent_schedstat = ("switch delta: not available, schedule delta: 40 "
                        "(source: /proc/schedstat)")
    check("a schedstat delta figure folds equal beside an absent one",
          mask(schedstat) == mask(absent_schedstat),
          f"{mask(schedstat)!r} against {mask(absent_schedstat)!r}")

    renamed_schedstat_source = schedstat.replace("/proc/schedstat",
                                                 "/proc/misread")
    check("a renamed schedstat source folds different",
          mask(schedstat) != mask(renamed_schedstat_source),
          "both folded to the same shape")

    # specs/036 FR-023, R-14: the tracer figure line folds the figure
    # beside the not-available wording, the source words and the cpu
    # index keeping their bytes; the header and the disclosure lines
    # keep their bytes.
    tracer_figure = "tracer cpu 1 nmi: 12"
    absent_tracer = "tracer cpu 1 nmi: not available"
    check("a tracer figure folds equal beside an absent one",
          mask(tracer_figure) == mask(absent_tracer),
          f"{mask(tracer_figure)!r} against {mask(absent_tracer)!r}")

    renamed_tracer_source = tracer_figure.replace(" nmi:", " nmi-total:")
    check("a renamed tracer source folds different",
          mask(tracer_figure) != mask(renamed_tracer_source),
          "both folded to the same shape")

    # specs/048 FR-027: the three labels the detector engine adds behind the
    # standing five carry the same shape, so each folds the absent mark beside a
    # figure while its label keeps its bytes.
    for label in ("maxGapNs", "gapCount", "nmiCount"):
        stated_detector = f"tracer cpu 1 {label}: 5200"
        absent_detector = f"tracer cpu 1 {label}: not available"
        check(f"the detector figure of {label} folds equal beside an absent one",
              mask(stated_detector) == mask(absent_detector),
              f"{mask(stated_detector)!r} against {mask(absent_detector)!r}")
    check("a renamed detector label folds different",
          mask("tracer cpu 1 maxGapNs: 5200")
          != mask("tracer cpu 1 maxGap: 5200"),
          "both folded to the same shape")

    tracer_header = "tracer: engine osnoise cpus 1,9"
    other_header = "tracer: engine timerlat cpus 1,9"
    check("the tracer header line keeps its bytes",
          mask(tracer_header) != mask(other_header),
          "both folded to the same shape")

    tracer_disclosure = "tracer: not available"
    renamed_disclosure = "tracer: unavailable"
    check("the tracer disclosure line folds equal beside itself",
          mask(tracer_disclosure) == mask(tracer_disclosure),
          f"{mask(tracer_disclosure)!r} against the literal")
    check("a renamed tracer disclosure folds different",
          mask(tracer_disclosure) != mask(renamed_disclosure),
          "both folded to the same shape")

    # specs/035 FR-011, D-5: the placement field's node tail folds by the
    # standing digit rule with no fold of its own, so the bound and the
    # unbound shapes fold different, checked in both directions.
    bound = "  contexts=2  ctx0=SPIN/3@1@0/applied  ctx1=SPIN/7@1@0/applied"
    check("a bound context's node tail folds different from the standing pair",
          mask(PINNED) != mask(bound), "both folded to the same shape")
    check("the node tail fails a block that omits it, in both directions",
          "disclosure line differs"
          in " ".join(compare([bound], [PINNED]))
          and "disclosure line differs"
          in " ".join(compare([PINNED], [bound])),
          " ".join(compare([bound], [PINNED]))[:1])

    # specs/043 FR-019, FR-030: the method word keeps its bytes, so a run of
    # one method fails a block recorded from another, and the series and
    # period figures fold their digits the way the standing figures do. A rank
    # a cpu does not carry prints 0, the figure the pair below pins beside a
    # stated period.
    check("the method word of another method folds different",
          mask("method: fwq fwq fwq") != mask("method: ftq ftq ftq"),
          "both folded to the same shape")
    check("the method word of the standing method folds different",
          mask("method: fwq fwq fwq") != mask("method: tsc tsc tsc"),
          "both folded to the same shape")
    check("a period figure and its digits fold equal",
          mask("period1Ns: 1071063 2185596 2752512") == mask("period5Ns: 0 0 0"),
          f"{mask('period1Ns: 1071063 2185596 2752512')!r} against "
          f"{mask('period5Ns: 0 0 0')!r}")
    check("a period power and its digits fold equal",
          mask("period1Power: 1.00 1.00 1.00") == mask("period5Power: 0.32 0.07 0.16"),
          f"{mask('period1Power: 1.00 1.00 1.00')!r} against "
          f"{mask('period5Power: 0.32 0.07 0.16')!r}")
    check("a series figure and its digits fold equal",
          mask("meanValue: 65.37 66.70 61.52") == mask("meanValue: 0.00 0.00 0.00"),
          f"{mask('meanValue: 65.37 66.70 61.52')!r} against "
          f"{mask('meanValue: 0.00 0.00 0.00')!r}")
    check("a renamed series field folds different",
          mask("meanValue: 65.37") != mask("meanTime: 65.37"),
          "both folded to the same shape")

    # specs/048 FR-011, FR-015, T053: a host whose node answers no read and a
    # host whose interrupts file holds no non-maskable-interrupt row print the
    # absent mark in the figure position of the probe's two counter lines. Each
    # position folds beside a figure, and the key and the source token keep
    # their bytes.
    nmi_delta = "nmi delta: 0 (source: /proc/interrupts)"
    absent_nmi = "nmi delta: not available (source: /proc/interrupts)"
    check("the non-maskable-interrupt delta folds equal beside an absent one",
          mask(nmi_delta) == mask(absent_nmi),
          f"{mask(nmi_delta)!r} against {mask(absent_nmi)!r}")
    check("a renamed non-maskable-interrupt source folds different",
          mask(nmi_delta)
          != mask(nmi_delta.replace("/proc/interrupts", "/proc/misread")),
          "both folded to the same shape")
    smi_delta = "smi delta: 3 (source: /dev/cpu/12/msr)"
    absent_smi = "smi delta: not available (source: /dev/cpu/12/msr)"
    check("the system-management-interrupt delta folds equal beside an absent one",
          mask(smi_delta) == mask(absent_smi),
          f"{mask(smi_delta)!r} against {mask(absent_smi)!r}")
    check("a renamed node source folds different",
          mask(smi_delta) != mask(smi_delta.replace("/msr", "/msrx")),
          "both folded to the same shape")

    # The field line of the probe block carries one value per probe cpu, so the
    # mark of a host that read nothing folds beside a figure of a host that
    # read one. The key keeps its bytes, so a renamed key still fails.
    probe_head = "jitter probe: cpus 0"
    check("a probe field line of absent marks folds equal beside its figures",
          compare([probe_head, "nmiDelta: 0 0 0"],
                  [probe_head, "nmiDelta: not available not available "
                               "not available"]) == [],
          " ".join(compare([probe_head, "nmiDelta: 0 0 0"],
                           [probe_head, "nmiDelta: not available not available "
                                        "not available"]))[:1])
    check("a renamed probe field line still fails",
          any("omits" in line or "differs" in line
              for line in compare([probe_head, "nmiDelta: 0 0 0"],
                                  [probe_head, "smiDelta: 0 0 0"])),
          "the comparison answered nothing")

    # The disclosure a host prints when its source answered nothing stands on
    # one side alone, so the fold reads it out of both sides (048 FR-011).
    tail = "jitter: probe runs with interrupts enabled"
    check("a count disclosure on one side alone folds away",
          compare([probe_head, tail],
                  [probe_head, "jitter: NMI count not available", tail]) == [],
          " ".join(compare([probe_head, tail],
                           [probe_head, "jitter: NMI count not available",
                                        tail]))[:1])
    check("a disclosure word the fold does not own still fails",
          any("differs" in line or "omits" in line
              for line in compare([probe_head, tail],
                                  [probe_head, "jitter: NMI rate not available",
                                               tail])),
          "the comparison answered nothing")

    # The line class names the finding a shape change prints. The warning's
    # presence is a host condition the fold reads out, so each class stands
    # under its own name.
    check("a disclosure line classifies as a disclosure line",
          classify(mask(DISCLOSURE)) == "disclosure line",
          classify(mask(DISCLOSURE)))

    check("a noise warning classifies as a noise warning line",
          classify(mask(WARNING)) == "noise warning line",
          classify(mask(WARNING)))


def page_text(block: list[str]) -> str:
    body = "\n".join(block)
    return (
        "# speedgun-ng\n\nThe sample of one host's run:\n\n"
        "<!-- sg-sample-output: first_benchmark.expected#report -->\n"
        f"```text\n{body}\n```\n"
    )


def run_tool(root: Path, tool: Path,
             stdout: tuple[str, ...] = STDOUT) -> tuple[int, str]:
    binary = root / "fake.sh"
    binary.write_text("#!/bin/sh\ncat <<'EOF'\n" + "\n".join(stdout) + "\nEOF\n")
    binary.chmod(0o755)
    result = subprocess.run(
        [sys.executable, str(tool), "--binary", str(binary),
         "--readme", str(root / "README.md")],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout + result.stderr


def end_to_end(tool: Path) -> None:
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)

        # Each case names the block it plants and the stdout the fake binary
        # prints, so the pair the comparator sees stands in one line.
        counter_run = (STDOUT[0], COUNTER_ROW, STDOUT[2], COUNTER_STAT)
        label_run = (STDOUT[0], LABEL_ROW, LABEL_AGGREGATE, STDOUT[2])
        cases = (
            ("a block that matches the run in shape", True, list(STDOUT), STDOUT),
            ("a planted renamed column header", False,
             [STDOUT[0], STDOUT[1].replace("real time/iter", "wall time/iter"),
              STDOUT[2]], STDOUT),
            ("a planted missing row line", False, list(STDOUT[:2]), STDOUT),
            ("a planted extra aggregate line", False,
             [STDOUT[0], STDOUT[1], AGGREGATE, STDOUT[2]], STDOUT),
            ("a block that carries the counter columns of the run", True,
             [STDOUT[0], COUNTER_ROW, STDOUT[2], COUNTER_STAT], counter_run),
            # FR-006, SC-02: a run that opens counters cannot be described by
            # a block that omits them, so the built-in sample keeps its exact
            # bytes only for a program that opens none.
            ("a run with counters against a block without them", False,
             list(STDOUT), counter_run),
            # FR-011: the trailing label field belongs to the row shape on both
            # sides, so a block that carries it matches the run that prints it
            # and fails a run that prints none.
            ("a block that carries the label the run prints", True,
             [STDOUT[0], LABEL_ROW, LABEL_AGGREGATE, STDOUT[2]], label_run),
            ("a run that prints a label the block omits", False,
             [STDOUT[0], STDOUT[1], AGGREGATE, STDOUT[2]], label_run),
            ("a block that carries a label the run does not print", False,
             [STDOUT[0], LABEL_ROW, LABEL_AGGREGATE, STDOUT[2]],
             list(STDOUT)),
            # 020 FR-025, FR-026, SC-11: the disclosure line and the noise
            # warning ride the same line-for-line comparison, and a built-in
            # token planted wrong beside them still fails by its own name.
            ("a block that carries the disclosure line and the warning", True,
             list(THREAD_RUN), THREAD_RUN),
            ("a planted disclosure wait mode", False,
             [STDOUT[0], STDOUT[1], DISCLOSURE.replace("SPIN", "BLOCK"), WARNING],
             THREAD_RUN),
            ("a planted noise warning token", False,
             [STDOUT[0], STDOUT[1], DISCLOSURE,
              WARNING.replace("spinning contexts", "spinning threads")],
             THREAD_RUN),
            ("a run that prints a disclosure line the block omits", False,
             [STDOUT[0], STDOUT[1], WARNING], THREAD_RUN),
            # 020 FR-026, FR-027, 033 FR-042: the cpus the host gives the run
            # set whether the warning prints, so its presence stands on either
            # side while the fixed wording keeps its bytes.
            ("a block that carries a warning the run's host never printed", True,
             list(THREAD_RUN), (STDOUT[0], STDOUT[1], DISCLOSURE)),
            ("a run whose host printed a warning the block's host never printed",
             True, [STDOUT[0], STDOUT[1], DISCLOSURE], list(THREAD_RUN)),
            ("a planted renamed column header beside the disclosure line", False,
             [STDOUT[0], STDOUT[1].replace("real time/iter", "wall time/iter"),
              DISCLOSURE, WARNING], THREAD_RUN),
            # 033 FR-042: the cpus the host gives the run set the count of the
            # pre-check units, of the per-cpu host lines and of the values of
            # the probe fold block, so that count folds out of both sides while
            # every field name, line class and their order keeps its place.
            ("a block whose probe fold field holds one value beside a run that "
             "names three probe cpus", True, list(ONE_VALUE_RUN), PROBE_RUN),
            ("a run whose probe fold field holds one value beside a block that "
             "names three probe cpus", True, list(PROBE_RUN), ONE_VALUE_RUN),
            ("a run whose host left no candidate cpu and discloses it once",
             True, list(PROBE_RUN), NO_CANDIDATE_RUN),
            ("a run that discloses a skipped L3 group the block's host left",
             True, list(PROBE_RUN), SKIPPED_GROUP_RUN),
            ("a planted candidate unit dropped from the middle of the block",
             False, list(MIDDLE_CANDIDATE_BLOCK), MIDDLE_CANDIDATE_RUN),
            # specs/043 FR-011, FR-019: the calibration group prints one
            # column per probe cpu ahead of the batch, outside the fold
            # block, and the series lines print one column per probe cpu
            # inside it, so the count the host's cpus set folds out of both
            # sides while the field names and the method word keep their
            # bytes.
            ("a block whose calibration group names three probe cpus beside a "
             "run that names one", True, list(FWQ_RUN), list(FWQ_RUN_ONE)),
            ("a run whose calibration group names three probe cpus beside a "
             "block that names one", True, list(FWQ_RUN_ONE), list(FWQ_RUN)),
            ("a block recorded from one method beside a run of another", False,
             list(FWQ_RUN), list(FTQ_RUN)),
            ("a block recorded from another method beside a run of one", False,
             list(FTQ_RUN), list(FWQ_RUN)),
        )
        for case, want_pass, block, stdout in cases:
            root.joinpath("README.md").write_text(page_text(block))
            code, output = run_tool(root, tool, stdout)
            check(case, (code == 0) == want_pass,
                  f"exit {code}: {output.strip().splitlines()[:1]}")

        root.joinpath("README.md").write_text(
            page_text([STDOUT[0], COUNTER_ROW.replace("bytes_per_second",
                                                     "items_per_second"),
                       STDOUT[2], COUNTER_STAT]))
        code, output = run_tool(
            root, tool, (STDOUT[0], COUNTER_ROW, STDOUT[2], COUNTER_STAT))
        check("a block naming another counter name fails",
              code != 0, f"exit {code}: {output.strip().splitlines()[:1]}")

        sanitizer = (STDOUT[0].replace("build=Release", "build=Sanitize"),
                     *STDOUT[1:])
        root.joinpath("README.md").write_text(page_text(list(STDOUT)))
        code, output = run_tool(root, tool, sanitizer)
        check("a run from another build type passes",
              code == 0, f"exit {code}: {output.strip().splitlines()[:1]}")

        wide = (STDOUT[0],
                STDOUT[1].replace(
                    "real time/iter (ns)=  660.5  cpu time/iter (ns)=  659.4",
                    "real time/iter (ns)=11052.473  cpu time/iter (ns)=10843.136"),
                STDOUT[2])
        root.joinpath("README.md").write_text(page_text(list(STDOUT)))
        code, output = run_tool(root, tool, wide)
        check("a run whose wider values eat the field padding passes",
              code == 0, f"exit {code}: {output.strip().splitlines()[:1]}")


def main() -> int:
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    tool = repo / "tools" / "docs" / "report_shape.py"
    if not tool.is_file():
        print(f"red state: the report shape gate has no tool at {tool}")
        return 1
    golden_pairs()
    end_to_end(tool)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
