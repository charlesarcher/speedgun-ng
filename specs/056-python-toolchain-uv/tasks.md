# Tasks: Python Toolchain: uv

- [x] T001 Declare the Python dependencies and lock them. Files: `pyproject.toml`, `uv.lock`, `.gitignore`. Verify: `uv sync --locked` exits 0 and `.venv/bin/python -c "import yaml, jsonschema"` exits 0.
- [x] T002 Resolve the interpreter in developer mode. Files: `cmake/python.cmake`, `CMakeLists.txt`, `cmake/rdct.cmake`. Verify: a clean developer-mode configure stops with "run uv sync"; the requirement holds when developer mode, tests, docs, or the RDCT gate are on; a library-only configure with no Python on PATH exits 0; after sync the developer configure exits 0.
- [x] T003 Give the scratch matrix the interpreter. Files: `test/CMakeLists.txt`, `tools/dbc/semantics_matrix.sh`. Verify: the five `dbc_matrix` entries pass, each scratch configure receives `RDCT_PYTHON`, and a direct run with it unset stops.
- [x] T004 Move CI to uv. Files: `.github/workflows/ci.yml`. Verify: every job runs `uv sync --locked` and no job installs Python packages with apt or pip.
- [x] T005 Document the environment. Files: `docs/pages/building.md`, `AGENTS.md`, `README.md`, `example/quickstart.sh`. Verify: `docs/pages/building.md` and `AGENTS.md` name `uv sync` and `.venv/bin/python`; the README quick start and `example/quickstart.sh` are library-only.
- [x] T006 Amend the constitution. Files: `.specify/memory/constitution.md`. Verify: version 3.1.0, the Python toolchain constraint, the VIII gate, the report, and the lineage row.
- [x] T007 Verify the feature. Files: none. Verify: developer-mode failure without `.venv`, `uv sync --locked`, configure, build, CTest with 0 failures, and the library-only poisoned-PATH configure, build, and install.
- [x] T008 Add the library-only CI job. Files: `.github/workflows/ci.yml`. Verify: `library-only` passes with `python`, `python3`, `uv`, and `pip` poisoned, and its developer-mode step fails with "run uv sync".
