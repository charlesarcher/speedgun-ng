# Mutation audit fixtures

Final seed: 20260101 (synthetic fixture, never a real audit).

## Historical seed 20260101 table (archived)

| Record | Case | File | Mutation | Result |
| --- | --- | --- | --- | --- |
| SG-FIX-A | case:fixtures.historical.missing_file | source/gone.cpp:3 | append x | killed |
| SG-FIX-B | case:fixtures.historical.line_range | source/exists.cpp:9999 | append x | killed |
| SG-FIX-C | case:fixtures.historical.survivor | source/exists.cpp:2 | append x | survivor |
