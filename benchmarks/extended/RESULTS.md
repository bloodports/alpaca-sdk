# Offline measurements

15 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.403 | 0.427 | 5,076,104 | 4,813,206–5,168,376 | 5,023,062 |
| Blood | request | 256 | 0.028 | 0.030 | 9,288,150 | 8,655,959–9,704,689 | 9,191,618 |
| Blood | pages | 16,384 | 3.230 | 3.422 | 5,072,466 | 4,776,564–5,147,591 | 5,026,702 |
| Blood | stream | 1,024 | 0.312 | 0.336 | 3,285,147 | 3,037,566–3,515,904 | 3,282,759 |
| Blood | typed_stream | 1,024 | 0.123 | 0.131 | 8,292,102 | 7,812,917–8,482,650 | 8,242,437 |
| alpaca-py | json | 2,048 | 5.756 | 6.157 | 355,781 | 334,421–363,266 | 328,629 |
| alpaca-py | request | 256 | 2.275 | 2.410 | 112,505 | 106,220–115,176 | 112,056 |
| alpaca-py | pages | 16,384 | 46.086 | 58.561 | 355,509 | 333,726–365,636 | 343,693 |
| alpaca-py | stream | 1,024 | 3.136 | 3.383 | 326,539 | 301,386–336,638 | 325,026 |
| TypeScript | json | 2,048 | 0.556 | 0.827 | 3,680,296 | 3,479,904–3,873,616 | 3,188,746 |
| TypeScript | request | 256 | 0.074 | 0.157 | 3,474,579 | 3,309,418–3,532,204 | 2,511,209 |
| TypeScript | pages | 16,384 | 4.263 | 4.494 | 3,843,583 | 3,645,951–3,881,323 | 3,819,447 |
| TypeScript | stream | 1,024 | 0.772 | 4.231 | 1,326,112 | 1,249,003–1,394,408 | 883,063 |
| Go | json | 2,048 | 1.566 | 2.583 | 1,308,019 | 1,242,345–1,337,647 | 1,176,155 |
| Go | request | 256 | 0.174 | 0.239 | 1,475,105 | 1,345,343–1,535,103 | 1,387,156 |
| Go | pages | 16,384 | 14.933 | 15.850 | 1,097,185 | 1,069,566–1,121,572 | 1,104,549 |
| Go | stream | 1,024 | 0.234 | 0.372 | 4,371,193 | 2,785,576–4,483,205 | 4,040,010 |
| Rust | json | 2,048 | 5.482 | 5.814 | 373,616 | 357,128–377,746 | 370,056 |
| Rust | request | 256 | 0.774 | 0.823 | 330,931 | 310,815–334,203 | 328,231 |
| Rust | pages | 16,384 | 43.868 | 46.345 | 373,485 | 355,103–376,526 | 370,403 |
| Rust | stream | 1,024 | 0.667 | 0.848 | 1,536,276 | 1,455,999–1,552,621 | 1,497,261 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.436 | 5.75 |
| alpaca-py | 271.526 | 90.47 |
| TypeScript | 41.600 | 84.57 |
| Go | 1.128 | 13.25 |
| Rust | 0.529 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

blood 0.0.30 (#b47e811c, store vintage #0a10e4f8) · Ubuntu clang version 18.1.3 (1ubuntu1) · Python 3.12.14 · v24.22.3 · go version go1.26.10 linux/amd64

Commit `117390c10401d505f67b764db24acabe96d2a0c5`
