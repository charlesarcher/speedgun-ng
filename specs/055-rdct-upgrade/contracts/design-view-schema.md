# Contract: Design View Schema

The schema lives at `datamodel/schemas/design-view.schema.json`.

A view has `id`, `kind`, `source`, `provenance`, and `requirements`.
`kind` is `flow`, `timing`, `block`, or `state`.
`provenance` is `source` or `ref`.
The `.puml` source carries a `' Source:` or `' Ref:` line.
