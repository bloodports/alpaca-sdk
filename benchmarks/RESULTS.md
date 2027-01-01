# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.407 | 0.430 | 5,032,287 | 4,928,195–5,114,757 | 5,001,822 |
| Blood | request | 256 | 0.028 | 0.028 | 9,234,543 | 9,145,470–9,366,311 | 9,201,476 |
| Blood | pages | 16,384 | 3.268 | 3.367 | 5,014,144 | 4,927,468–5,104,735 | 5,000,731 |
| Blood | stream | 1,024 | 0.314 | 0.328 | 3,259,506 | 3,150,682–3,490,116 | 3,290,148 |
| Blood | typed_stream | 1,024 | 0.126 | 0.130 | 8,105,306 | 7,906,603–8,440,001 | 8,101,706 |
| alpaca-py | json | 2,048 | 5.910 | 7.003 | 346,516 | 340,968–360,134 | 318,954 |
| alpaca-py | request | 256 | 2.250 | 2.382 | 113,780 | 109,940–115,745 | 113,366 |
| alpaca-py | pages | 16,384 | 46.811 | 60.002 | 350,006 | 347,656–361,662 | 340,835 |
| alpaca-py | stream | 1,024 | 3.172 | 3.250 | 322,778 | 316,228–336,851 | 324,569 |
| TypeScript | json | 2,048 | 0.561 | 0.797 | 3,652,773 | 3,605,355–3,793,710 | 3,193,011 |
| TypeScript | request | 256 | 0.075 | 0.154 | 3,421,088 | 3,399,238–3,448,787 | 2,478,875 |
| TypeScript | pages | 16,384 | 4.346 | 4.421 | 3,769,697 | 3,729,625–3,842,761 | 3,775,795 |
| TypeScript | stream | 1,024 | 0.784 | 4.301 | 1,305,327 | 1,288,850–1,337,735 | 855,300 |
| Go | json | 2,048 | 1.584 | 2.607 | 1,292,647 | 1,277,676–1,332,095 | 1,162,607 |
| Go | request | 256 | 0.175 | 0.248 | 1,462,966 | 1,453,059–1,493,051 | 1,368,076 |
| Go | pages | 16,384 | 15.116 | 16.064 | 1,083,918 | 1,061,535–1,104,643 | 1,086,692 |
| Go | stream | 1,024 | 0.240 | 0.374 | 4,272,024 | 2,805,526–4,452,542 | 3,590,159 |
| Rust | json | 2,048 | 5.601 | 5.800 | 365,662 | 356,052–368,129 | 363,359 |
| Rust | request | 256 | 0.787 | 0.805 | 325,189 | 319,785–326,699 | 321,129 |
| Rust | pages | 16,384 | 44.755 | 45.608 | 366,084 | 364,743–369,224 | 365,379 |
| Rust | stream | 1,024 | 0.674 | 0.703 | 1,520,413 | 1,478,922–1,530,181 | 1,510,423 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.447 | 5.75 |
| alpaca-py | 283.930 | 90.48 |
| TypeScript | 42.226 | 84.69 |
| Go | 1.155 | 13.50 |
| Rust | 0.479 | 4.62 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

See [method and limitations](README.md) and [raw samples](results.json).
