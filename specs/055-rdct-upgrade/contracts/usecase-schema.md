# Contract: Use Case Schema

The schema lives at `datamodel/schemas/usecase.schema.json`.

Required fields: `id`, `name`, `scope`, `actors`, `preconditions`, `trigger`, `main_flow`, `postconditions`, `relationships`. `level`, `status`, `provenance`, and `tags` are optional and absent from the current store.

`actors` requires `primary`.
`main_flow` steps require `step`, `actor`, and `action`.
`postconditions` requires `success` and `failure`.
`relationships` requires all six keys even when empty.
