# Requirements Registry

Parent: root `AGENTS.md` and `.specify/memory/constitution.md`.

## Hard rules

- `datamodel/` is the single source of truth (SSOT) for requirements.
- No spec, plan, task, use case, code comment, test, ticket, or document is the SSOT for requirements.
- A requirement is a structured EARS record present in `datamodel/requirements/`. Presence in the store defines a requirement.
- Requirements track no state. A requirement record carries no status, lifecycle, draft, proposal, approval, review, or completion field. The store holds no approval or charter ledger.
- Proposal or draft requirement text lives outside `datamodel/` and is not a requirement.
- Spec Kit may generate requirement text. Every requirement MUST be recorded in this store as a structured EARS record before design, code, or tests cite it.
- The directory path `datamodel/requirements/<area>/<category>.yaml` assigns the area and category. Record `area` and `component` mirror the path, and the metadata category matches the file name.
- Category metadata carries a `brief` and `detail` description. `datamodel/requirements/taxonomy.yaml` carries the `brief` and `detail` for the four hierarchy levels and the eight areas. The database ingests these into the `hierarchy_levels`, `areas`, and `categories` tables, and the reports display them.
- RDCT (Requirements, Design, Code, Test) runs every feature. Traceability runs from each requirement record to its use cases, design views, code paths, and tests.
- Build and query the RDCT database for every requirement lookup. Do not read raw requirement YAML as a query surface. Every requirement names a deciding test case and up to two supporting cases in `relationships.verified_by`.
- Store one file for each category at the program tier. The microarchitecture tier spans 26 files across seven areas.
- Keep one `shall` in each statement. Use the checked-in EARS grammar.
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
