# Contract: RDCT Database

The database lives at `build/generated/rdct/rdct.db`.

The schema version lives in `rdct_meta`.
The source hash covers the requirement YAML, use-case YAML, design manifests, design rationale, test inventory, and record resolutions.
The database is rebuilt by `cmake --build build --target rdct_db`.
The database is not tracked.
