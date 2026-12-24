# Design Rationale

Parent: root `AGENTS.md` and `.specify/memory/constitution.md`.

## Hard rules

- The requirements store under `datamodel/requirements/` is the single source of truth (SSOT) for requirements.
- Name the requirements that the design enforces in `enforced_by.requirements`.
- Do not write the word `shall` in design rationale.
- Keep the rationale causal. State why the design satisfies the requirement.
- Cite the design source.

## Commands

```bash
tools/rdct/rdct design DR-HARN-001
python3 tools/rdct/rdct_design.py
```
