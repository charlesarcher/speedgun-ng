# Plan: Python Toolchain: uv

## Build-fix route (owner-approved)

The owner approved 056 as a build fix under IX on 2026-12-08. The plan has no user scenarios, use cases, UML view, or new registry records because the feature changes only the Python build and CI toolchain. The `UV-1` to `UV-9` identifiers are planning labels.

## Technical Approach

1. `pyproject.toml` names `requires-python = ">=3.12"`, PyYAML, and jsonschema. A dev group carries codespell, clang-format, jinja2, and Pygments. `uv lock` writes `uv.lock`; `uv sync --locked` creates `.venv`.
2. In developer mode, `cmake/python.cmake` resolves `RDCT_PYTHON` from the cache first and `${CMAKE_SOURCE_DIR}/.venv/bin/python` second. It probes `import yaml, jsonschema` and fails with "run uv sync". The environment is required when developer mode, tests, docs, or the RDCT gate are on. `CMakeLists.txt` includes it after the developer-mode return, before `cmake/dbc_gate.cmake`, so a library-only configure never sees it and needs no Python interpreter.
3. The 055 `cmake/rdct.cmake` starts with `if(NOT PROJECT_IS_TOP_LEVEL) return() endif()`, uses `RDCT_PYTHON`, and registers `rdct_ears_form` in developer mode. The 056 commit lands first.
4. `test/CMakeLists.txt` gives the five `dbc_matrix` entries `ENVIRONMENT "RDCT_PYTHON=${RDCT_PYTHON}"`. `tools/dbc/semantics_matrix.sh` passes `-DRDCT_PYTHON` to each scratch configure and stops with `FAIL: RDCT_PYTHON is unset; set it or run through CTest` for a direct run.
5. `.github/workflows/ci.yml` installs uv, runs `uv sync --locked`, and puts `.venv/bin` on `PATH` in every job that runs Python. The apt/PyPI Python installs are removed. A `library-only` job poisons `python`, `python3`, `uv`, and `pip` on `PATH`, configures, builds, and installs with `speedgun-ng_DEVELOPER_MODE=OFF`, and asserts that developer mode fails with "run uv sync".
6. `docs/pages/building.md` and `AGENTS.md` name `uv sync` and `.venv/bin/python`. The README quick start and `example/quickstart.sh` stay library-only.
7. The constitution moves to 3.1.0 with the Python toolchain constraint and the `uv sync --locked` hard gate.

## Files

- `pyproject.toml`, `uv.lock`, `.gitignore`
- `cmake/python.cmake`, `CMakeLists.txt`
- `test/CMakeLists.txt`, `tools/dbc/semantics_matrix.sh`
- `.github/workflows/ci.yml`
- `README.md`, `docs/pages/building.md`, `AGENTS.md`, `example/quickstart.sh`
- `.specify/memory/constitution.md`
- `specs/056-python-toolchain-uv/`

## Verification

```sh
# clean shell, no .venv on PATH
cmake --preset=ci-rocky                 # fails with run uv sync
uv sync --locked
cmake --preset=ci-rocky                 # exit 0
cmake --build build -j                  # exit 0
ctest --test-dir build -j 10 --output-on-failure   # 207, 0 failures, 3 skips
```

The five `dbc_matrix` entries configure their own trees with the outer `RDCT_PYTHON`. CI runs the same commands after `uv sync --locked`.
