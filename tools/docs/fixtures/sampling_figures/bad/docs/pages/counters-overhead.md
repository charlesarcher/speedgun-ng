# Counters overhead

The sampling path and the gated core PMU group carry two gated runs each.

| Row | first | second | third | cost |
| --- | ---: | ---: | ---: | ---: |
| library sampling path | 29 t | 37 t | 44 t | 8.6 ns |
| library sampling path | 30 t | 38 t | 45 t | 8.8 ns |
| gated core PMU group | 203 t | 258 t | 275 t | 60.0 ns |
| gated core PMU group | 205 t | 274 t | 291 t | 63.4 ns |
