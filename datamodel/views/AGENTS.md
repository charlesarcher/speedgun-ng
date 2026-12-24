# Design Views

Parent: root `AGENTS.md` and `.specify/memory/constitution.md`.

## Hard rules

- Store views by kind under `datamodel/views/<component>/`.
- Add one `diagrams.yaml` manifest for each view directory.
- Add a `' Source:` or `' Ref:` line to each `.puml` file.
- Use shared styles and macros from `datamodel/puml_lib/`. Do not define inline styles.
- The requirements store under `datamodel/requirements/` is the single source of truth (SSOT) for requirements.
- Link each view to requirements through a design-rationale record or the traceability matrix.
- Keep the view source. Generate the SVG under `build/`.

## Commands

```bash
tools/rdct/rdct design view:datamodel/views/harness/harness-flow.puml
python3 tools/rdct/rdct_design.py
```
