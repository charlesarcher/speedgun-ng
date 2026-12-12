# Contract: Requirement Schema

The schema lives at `datamodel/schemas/requirement.schema.json`.

Required fields: `id`, `tier`, `area`, `component`, `type`, `ears_pattern`, `statement`, `verification`.

`source` requires `document` and `section`.
`verification` requires `method`, `criteria`, and `deciding`. `deciding` is `case:<ctest>::<case>`; `relationships.verified_by` holds that case first and at most two supporting `case:` entries. The record carries no stored `ears` block.
`review` is required for `approved`, `implemented`, and `verified`.
Unknown fields fail validation.
