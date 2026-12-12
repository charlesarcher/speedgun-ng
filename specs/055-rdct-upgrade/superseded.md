# Superseded master obligations

- master_id: SG-CNT-COLLECTION-061
  unit: 0
  text: 'The provider shall no longer read a counter frequency, no longer read the CPUID nominal-frequency leaf, and no longer populate a frequency or a scaled flag for this entry, and the change shall be recorded as superseding the calibration and publication obligations of the requirement of 007 for this counter.'
  reason: the superseded row SG-CNT-COLLECTION-061 carries the full master text and the D-16 ruling
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-095
  unit: 1
  text: "The new counter shall be a leaf entry in the existing clock provider's machine root, and the new API shall be a free function."
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 0
  text: '`recorder::sample()` shall remain `noexcept`, allocation-free, and lock-free after the counters collection, and a registered test shall assert all three with no recorded constant, because a CI runner can decide them (007 the requirement, Principle VII).'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 1
  text: 'Its release-build median cost on the reference host shall stay within 5 percent of the figure measured at the pre-fix head, measured as the median over 64 repeats of 1000 actions at a fixed iteration count on a pinned processor, and that bound shall be a recorded measurement with no CTest test asserting it.'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 2
  text: "The plan shall measure each gated plan's median at `6aafd2d` and again after the correction, on the reference host, under one run method across both measurements, and shall record both figures and that run method."
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 3
  text: 'Each measurement shall be the median over repeated runs at a fixed iteration count on a pinned processor, because a single run on a shared host moves further than that tolerance.'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 4
  text: 'The measurement shall cover the disclosure column the requirement adds as well.'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-METRICS-034
  unit: 1
  text: 'The stepping shall be carried in the private identifier the loader builds: no public header changes, the counters archive `SOVERSION` stays 2 and the harness `SOVERSION` stays 6.'
  reason: superseded row SG-CNT-METRICS-034 carries the full master text; CMakeLists.txt now states counters SOVERSION 9 and harness SOVERSION 22, with specs/053-file-level-cleanup FR-012 and D-4 recording the move
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-PROBE-033
  unit: 1
  text: '`kSchemaVersion` shall move from 1.14 to 1.15 (`source/harness/json_report.cpp:49`), `docs/schema/report-v1.json` shall carry the record in its `x-order` and `properties`, and no key of the record shall stand in `required`.'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-PROBE-035
  unit: 0
  text: 'The source shall travel over one exported free function (`objectLimitSource`), and no existing exported layout shall move, so the counters archive `SOVERSION` rises from 6 to 7 for that one accessor and the harness `SOVERSION` stays 21 (D-3).'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-PROBE-035
  unit: 1
  text: 'The record of the branch shall state the check of both `SOVERSION` figures against the base values in `Spec identity and run-time binding`, and the commit body shall name the reason one accessor moved the archive number.'
  reason: the superseded ledger carries the full master text
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.


- master_id: SG-CNT-COLLECTION-104
  unit: 1
  text: '`recorder::sample()` shall assert all three with no recorded constant, because a CI runner can decide them (007 the requirement, Principle VII).'
  reason: the superseded ledger carries this master clause
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 3
  text: 'Its release-build median cost on the reference host shall be a recorded measurement with no CTest test asserting it.'
  reason: the superseded ledger carries this master clause
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-COLLECTION-104
  unit: 5
  text: 'The plan shall record both figures and that run method.'
  reason: the superseded ledger carries this master clause
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-PROBE-035
  unit: 1
  text: 'The source shall move, so the counters archive `SOVERSION` rises from 6 to 7 for that one accessor and the harness `SOVERSION` stays 21 (D-3).'
  reason: the superseded ledger carries this master clause
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.

- master_id: SG-CNT-PROBE-035
  unit: 3
  text: 'The record of the branch shall name the reason one accessor moved the archive number.'
  reason: the superseded ledger carries this master clause
  ruling: The 055 upgrade removed this clause; no current EARS requirement states it.
