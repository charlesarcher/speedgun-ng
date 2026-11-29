# Quickstart: File-Level Cleanup

**Prerequisites**
- Branch `053-file-level-cleanup` cut from `origin/master`; the working tree clean of modification (only the plan artifacts and the to-remove tracked files).
- `git`, `cmake` (>= 3.20), CTest, clang-format, codespell, doxygen, lcov, `git check-ignore`, a C++23 compiler.

## Commands

### Phase 1 — untrack captures and remove placeholders
```sh
git rm --cached harness_host_record_roots -r
git rm --cached harness_host_record_schema.json harness_host_record_stdout.txt harness_host_record_stderr.txt
git rm source/counters/.gitkeep source/counters/detail/.gitkeep source/counters/linux_pmu/.gitkeep
git status --short            # only the .gitignore-covered captures remain untracked
```

### Phase 2 — 14 module renames
```sh
git mv cmake/EmbedPmuEvents.cmake cmake/embed_pmu_events.cmake
# ... 13 more (full mapping in spec.md FR-005) ...
# then grep each old name in live files and rewrite the references
```

### Phase 3 — skeleton removal
```sh
git rm include/speedgun-ng/speedgun-ng.hpp source/speedgun-ng.cpp test/source/speedgun-ng_test.cpp
# remove the whole speedgun-ng_test block from test/CMakeLists.txt:33-39
#   (blank line, add_executable, target_link_libraries, target_compile_features,
#    blank line, add_test — leaving the "# ---- Tests ----" header and the DBC facility tests intact)
# strip source/speedgun-ng.cpp from the add_library(speedgun-ng_speedgun-ng) declaration at
#   CMakeLists.txt:115-118 (keep the target declaration, its ALIAS and everything below it)
# strip the stale comment at lines 7-13, the include at line 33, the ExportedClass construction
#   at line 52 and the guard at lines 54-56 in test/consumer/main.cpp
#   (keep the simulationStart() call at line 53, the entry point at line 60 and the
#    pmu-catalog block at lines 62-75)
# remove the speedgun-ng.hpp section in docs/pages/identifier-rename-map.md
# rewrite stale comments in cmake/variables.cmake, include/speedgun-ng/counters.hpp,
#   tools/dbc/dbc_doc_gate.py, tools/dbc/dbc_gate_common.py
# bump SOVERSION 8 -> 9 and VERSION 0.35.0 -> 0.36.0
```

### Phase 4 — verify
```sh
cmake --build build -j
ctest --test-dir build --output-on-failure
# the standing gates
codespell
clang-format --style=file --output-replacements-xml <files>   # 0 replacements
python3 tools/prose/prose_gate.py --check all --mode tree
bash test/time_source_gate.sh .
python3 tools/docs/example_drift.py .
# DBC gates
doxygen <scratch Doxyfile> && python3 tools/dbc/dbc_doc_gate.py ... && python3 tools/dbc/dbc_pair_gate.py ...
```

## Acceptance pass
- SC-001: `git ls-files harness_host_record_roots | wc -l` → 0
- SC-002: every `.cmake` under `cmake/` matches `^[a-z0-9][a-z0-9_]*\.cmake$`
- SC-003: no `.gitkeep` tracked
- SC-004: no tracked live file (outside `specs/`) references any old module name
- SC-005: `include/speedgun-ng/speedgun-ng.hpp` does not exist; no tracked live file mentions `ExportedClass`
- SC-006: build links, ctest passes with no `speedgun-ng_test` entry
- SC-007: the gates all exit 0
