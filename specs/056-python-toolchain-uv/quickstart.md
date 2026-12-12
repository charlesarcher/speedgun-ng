# Quickstart: Python Toolchain: uv

```sh
uv sync --locked
.venv/bin/python -c "import yaml, jsonschema"
cmake --preset=ci-rocky
cmake --build build -j
ctest --test-dir build -j 10 --output-on-failure
```

A missing `.venv` stops the configure with "run uv sync". The five
`dbc_matrix` entries configure scratch trees with the outer `RDCT_PYTHON`.
