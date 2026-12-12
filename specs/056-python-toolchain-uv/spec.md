# Python Toolchain: uv

**Feature**: `056-python-toolchain-uv`
**Status**: Build/toolchain change; owner approval is not recorded in the constitution or a ledger
**Input**: The owner directive of 2026-12-07: replace ad hoc Python installs with a locked uv environment; keep PyYAML and jsonschema required; resolve the interpreter in CMake and CI; land this feature before 055 is rebased.

## Why

The RDCT registry, the documentation build, the prose gate, and the test gates are Python programs. Before this feature the build and CI reached a system `python3`, installed PyYAML and jsonschema with `pip3` or an apt package, and let CMake skip a test when jsonschema was absent. That made a missing dependency look like a passing build. This feature makes the Python environment part of the build contract.

## Requirements

| ID | Requirement |
|---|---|
| UV-1 | The repository shall declare its Python dependencies in `pyproject.toml` with a `requires-python` lower bound and shall pin them in `uv.lock`. |
| UV-2 | The environment shall install PyYAML, jsonschema, and the development tools with `uv sync --locked`. |
| UV-3 | CMake in developer mode shall resolve `RDCT_PYTHON` from the cache variable first and from `${CMAKE_SOURCE_DIR}/.venv/bin/python` second. The environment is required when developer mode, tests, docs, or the RDCT gate are on, and a library-only configure shall need no Python interpreter. |
| UV-4 | CMake in developer mode shall stop configure with the message "run uv sync" when the environment or a required module is absent. A library-only configure shall not run this probe. |
| UV-5 | The `rdct_ears_form` test shall be registered in every top-level developer-mode configure, without a jsonschema probe or a skip. |
| UV-6 | The `dbc_matrix` scratch trees shall receive `RDCT_PYTHON` from their CTest environment and pass it to their configure. |
| UV-7 | CI shall install uv, run `uv sync --locked`, and use the venv interpreter in every job that runs Python. |
| UV-8 | `docs/pages/building.md` and `AGENTS.md` shall name `uv sync` and `.venv/bin/python`; `README.md` and `example/quickstart.sh` shall stay library-only. |
| UV-9 | The constitution shall state the Python toolchain rule as version 3.1.0 and list `uv sync --locked` in Principle VIII. |
| UV-10 | A library-only configure shall complete with no Python interpreter on `PATH`, and a developer-mode configure shall fail with "run uv sync" in the same environment. |

## Success Criteria

- A clean shell with no venv on `PATH` stops a developer-mode configure with "run uv sync".
- The environment is required when developer mode, tests, docs, or the RDCT gate are on. A library-only configure needs no environment.
- After `uv sync --locked`, the developer-mode configure exits 0, the build exits 0, and CTest reports 0 failures.
- A library-only configure and install with `python`, `python3`, `uv`, and `pip` poisoned on `PATH` exit 0, and the same tree in developer mode fails with "run uv sync".
- The five `dbc_matrix` entries configure their scratch trees with the outer `RDCT_PYTHON`.
- CI green with uv installed and the venv interpreter used in every job.

## Build-fix route (owner-approved)

The owner approval of 056 as a build fix is not recorded in the constitution or a ledger. If the owner does not record it, add the UV-1 to UV-10 records to the registry. It changes the Python build and CI toolchain; it adds no product requirement records, use cases, or design views. The `UV-1` to `UV-9` identifiers are planning labels, not registry IDs. The RDCT store does not change.

## Out of Scope

No change to the C++ build, no new runtime dependency, and no change to the RDCT store.
