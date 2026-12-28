# Offline measurements

15 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.400 | 0.456 | 5,115,997 | 4,479,744–5,306,318 | 5,048,182 |
| Blood | request | 256 | 0.033 | 0.036 | 7,816,317 | 7,145,449–8,037,677 | 7,514,006 |
| Blood | pages | 16,384 | 3.251 | 3.654 | 5,039,117 | 4,484,062–5,276,809 | 4,979,623 |
| Blood | stream | 1,024 | 0.322 | 0.345 | 3,175,430 | 2,966,061–3,401,135 | 3,156,278 |
| Blood | typed_stream | 1,024 | 0.130 | 0.138 | 7,881,531 | 7,584,342–8,283,918 | 7,878,098 |
| alpaca-py | json | 2,048 | 6.161 | 6.989 | 332,395 | 322,349–343,340 | 290,108 |
| alpaca-py | request | 256 | 2.431 | 2.536 | 105,309 | 103,009–109,549 | 104,952 |
| alpaca-py | pages | 16,384 | 48.472 | 66.304 | 338,007 | 318,124–341,595 | 321,595 |
| alpaca-py | stream | 1,024 | 3.324 | 3.425 | 308,078 | 300,602–311,987 | 306,454 |
| TypeScript | json | 2,048 | 0.592 | 0.840 | 3,457,859 | 3,352,222–3,613,102 | 3,189,600 |
| TypeScript | request | 256 | 0.077 | 0.196 | 3,305,102 | 3,176,139–3,489,307 | 2,300,748 |
| TypeScript | pages | 16,384 | 4.674 | 4.919 | 3,505,545 | 3,373,650–3,562,020 | 3,476,306 |
| TypeScript | stream | 1,024 | 0.821 | 4.729 | 1,246,584 | 894,650–1,300,623 | 769,146 |
| Go | json | 2,048 | 1.732 | 2.946 | 1,182,587 | 1,126,818–1,237,978 | 1,056,837 |
| Go | request | 256 | 0.191 | 0.276 | 1,338,219 | 1,192,001–1,403,940 | 1,235,091 |
| Go | pages | 16,384 | 16.757 | 18.574 | 977,746 | 945,246–1,046,795 | 968,194 |
| Go | stream | 1,024 | 0.258 | 0.406 | 3,972,595 | 2,544,611–4,097,311 | 3,581,126 |
| Rust | json | 2,048 | 5.658 | 5.872 | 361,938 | 348,801–371,198 | 361,176 |
| Rust | request | 256 | 0.812 | 0.839 | 315,236 | 307,713–325,058 | 314,733 |
| Rust | pages | 16,384 | 45.651 | 47.353 | 358,899 | 351,444–366,325 | 357,840 |
| Rust | stream | 1,024 | 0.701 | 0.731 | 1,460,941 | 1,407,467–1,511,452 | 1,453,172 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.498 | 5.88 |
| alpaca-py | 314.624 | 90.47 |
| TypeScript | 44.721 | 84.57 |
| Go | 1.193 | 13.75 |
| Rust | 0.623 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

blood 0.0.26 (#9278c48e, store vintage #33f2e756) · Ubuntu clang version 18.1.3 (1ubuntu1) · Python 3.12.14 · v24.22.3 · go version go1.26.10 linux/amd64

Commit `80a30cfee3d7c76d47fd72897ab32821d8e7fd34`
