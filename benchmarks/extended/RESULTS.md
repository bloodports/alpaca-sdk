# Offline measurements

15 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.389 | 0.417 | 5,262,739 | 4,917,497–5,425,122 | 5,232,309 |
| Blood | request | 256 | 0.027 | 0.029 | 9,559,016 | 9,015,989–9,892,191 | 9,312,232 |
| Blood | pages | 16,384 | 3.132 | 3.353 | 5,231,070 | 4,885,874–5,365,976 | 5,190,766 |
| Blood | stream | 1,024 | 0.295 | 0.316 | 3,473,388 | 3,232,987–3,637,475 | 3,454,755 |
| Blood | typed_stream | 1,024 | 0.117 | 0.126 | 8,746,156 | 8,091,152–8,921,104 | 8,662,197 |
| alpaca-py | json | 2,048 | 5.668 | 6.617 | 361,308 | 341,427–373,227 | 319,323 |
| alpaca-py | request | 256 | 2.218 | 2.355 | 115,414 | 108,370–117,831 | 114,638 |
| alpaca-py | pages | 16,384 | 45.120 | 63.087 | 363,120 | 344,192–378,588 | 346,685 |
| alpaca-py | stream | 1,024 | 3.065 | 3.196 | 334,061 | 320,545–363,406 | 333,950 |
| TypeScript | json | 2,048 | 0.533 | 0.816 | 3,840,010 | 3,636,183–4,047,103 | 3,306,544 |
| TypeScript | request | 256 | 0.072 | 0.196 | 3,555,309 | 3,500,232–3,748,883 | 2,433,432 |
| TypeScript | pages | 16,384 | 4.219 | 4.355 | 3,883,462 | 3,788,036–3,960,807 | 3,865,923 |
| TypeScript | stream | 1,024 | 0.758 | 4.604 | 1,350,736 | 1,294,953–1,394,392 | 843,345 |
| Go | json | 2,048 | 1.554 | 2.651 | 1,318,270 | 1,290,996–1,359,732 | 1,183,118 |
| Go | request | 256 | 0.172 | 0.243 | 1,487,308 | 1,401,281–1,571,265 | 1,388,259 |
| Go | pages | 16,384 | 14.976 | 15.938 | 1,094,025 | 1,035,678–1,130,328 | 1,101,824 |
| Go | stream | 1,024 | 0.232 | 0.358 | 4,413,964 | 2,889,513–4,546,605 | 4,022,608 |
| Rust | json | 2,048 | 5.187 | 5.400 | 394,849 | 383,378–401,577 | 392,757 |
| Rust | request | 256 | 0.749 | 0.782 | 341,920 | 329,678–350,848 | 340,816 |
| Rust | pages | 16,384 | 42.099 | 44.545 | 389,173 | 371,149–398,525 | 387,413 |
| Rust | stream | 1,024 | 0.651 | 0.693 | 1,572,670 | 1,468,943–1,610,379 | 1,565,010 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.462 | 5.75 |
| alpaca-py | 307.700 | 90.48 |
| TypeScript | 44.686 | 84.19 |
| Go | 1.194 | 13.43 |
| Rust | 0.607 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

blood 0.0.29 (#60aab0c7, store vintage #0a10e4f8) · Ubuntu clang version 18.1.3 (1ubuntu1) · Python 3.12.14 · v24.22.3 · go version go1.26.10 linux/amd64

Commit `130ae51bc47aedca09f502d6aab98866b4d7fa99`
