# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.411 | 0.448 | 4,984,363 | 4,759,238–5,136,668 | 4,937,513 |
| Blood | request | 256 | 0.034 | 0.037 | 7,521,890 | 7,215,943–7,922,998 | 7,493,626 |
| Blood | pages | 16,384 | 3.296 | 3.569 | 4,970,911 | 4,621,335–5,170,354 | 4,886,487 |
| Blood | stream | 1,024 | 0.328 | 0.377 | 3,122,151 | 2,976,061–3,241,471 | 3,075,527 |
| Blood | typed_stream | 1,024 | 0.133 | 0.176 | 7,726,552 | 7,380,606–8,032,633 | 7,466,652 |
| alpaca-py | json | 2,048 | 6.313 | 8.673 | 324,415 | 303,594–340,544 | 263,048 |
| alpaca-py | request | 256 | 2.471 | 2.616 | 103,599 | 98,802–107,511 | 103,216 |
| alpaca-py | pages | 16,384 | 49.040 | 71.590 | 334,091 | 308,585–339,756 | 312,186 |
| alpaca-py | stream | 1,024 | 3.370 | 3.571 | 303,829 | 288,205–311,524 | 300,197 |
| TypeScript | json | 2,048 | 0.621 | 0.843 | 3,298,326 | 3,178,170–3,496,283 | 3,109,454 |
| TypeScript | request | 256 | 0.081 | 0.229 | 3,172,557 | 3,072,233–3,239,317 | 2,170,522 |
| TypeScript | pages | 16,384 | 4.898 | 5.251 | 3,345,259 | 3,180,801–3,481,205 | 3,333,493 |
| TypeScript | stream | 1,024 | 0.857 | 4.704 | 1,194,593 | 1,168,960–1,240,194 | 791,092 |
| Go | json | 2,048 | 1.788 | 2.912 | 1,145,425 | 1,061,823–1,215,663 | 1,015,094 |
| Go | request | 256 | 0.206 | 0.308 | 1,242,061 | 1,002,424–1,393,827 | 1,147,199 |
| Go | pages | 16,384 | 17.372 | 19.201 | 943,116 | 885,630–997,198 | 934,315 |
| Go | stream | 1,024 | 0.274 | 0.410 | 3,742,471 | 2,565,689–3,987,461 | 3,232,562 |
| Rust | json | 2,048 | 5.825 | 6.607 | 351,558 | 347,523–365,506 | 348,796 |
| Rust | request | 256 | 0.849 | 0.876 | 301,630 | 295,984–317,554 | 300,857 |
| Rust | pages | 16,384 | 47.203 | 51.766 | 347,100 | 341,005–358,523 | 344,481 |
| Rust | stream | 1,024 | 0.722 | 0.751 | 1,419,008 | 1,374,914–1,449,702 | 1,414,690 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.570 | 5.75 |
| alpaca-py | 348.665 | 90.47 |
| TypeScript | 51.721 | 84.57 |
| Go | 1.235 | 13.63 |
| Rust | 0.650 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

See [method and limitations](README.md) and [raw samples](results.json).
