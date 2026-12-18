# Requirements Registry

Parent: root `AGENTS.md` and `.specify/memory/constitution.md`.

## Hard rules

- Query the RDCT database before reading raw requirement YAML.
- Store one file for each category at the program tier. The microarchitecture tier spans 26 files across seven areas.
- Keep one `shall` in each statement. Use the forge EARS templates.
- Keep IDs global and immutable. A split keeps the parent ID and adds a dotted suffix.
- Name a verifier for each requirement. A test method names test IDs. A non-test method names an existing artifact.
- Do not record old FR identities; the store is standalone.
- Do not edit merged specs.

## Commands

```bash
tools/rdct/rdct validate
tools/rdct/rdct hierarchy
tools/rdct/rdct usecases
tools/rdct/rdct baseline --check
```
