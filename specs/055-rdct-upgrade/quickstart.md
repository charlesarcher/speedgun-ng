# Quickstart: RDCT Upgrade

## Build

```bash
cmake --preset=ci-rocky
cmake --build build
ctest --test-dir build --output-on-failure --output-junit "$PWD/build/ctest-junit.xml"
```

## Query

The generated artifacts are data files. The commands live in `tools/rdct/rdct`.

```bash
.venv/bin/python tools/rdct/rdct query --q "harness"
.venv/bin/python tools/rdct/rdct show SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct trace SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct tests SG-RDCT-REQ-001
```

## Validate

```bash
.venv/bin/python tools/rdct/rdct validate
.venv/bin/python tools/rdct/rdct hierarchy
.venv/bin/python tools/rdct/rdct usecases
.venv/bin/python tools/rdct/rdct baseline --check
.venv/bin/python tools/rdct/rdct freshness
.venv/bin/python tools/rdct/rdct verify-run --junit build/ctest-junit.xml
.venv/bin/python tools/rdct/rdct coverage --require 100 --junit build/ctest-junit.xml
.venv/bin/python tools/rdct/rdct inventory --regen
.venv/bin/python tools/rdct/rdct sample --count 50 --seed 20261208
```

## Matrix

```bash
.venv/bin/python tools/rdct/rdct matrix --format json
```
