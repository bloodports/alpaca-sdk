# Offline measurements

15 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.504 | 0.538 | 4,063,847 | 3,835,134–4,228,644 | 4,056,396 |
| Blood | request | 256 | 0.040 | 0.042 | 6,367,367 | 6,185,368–6,668,056 | 6,373,575 |
| Blood | pages | 16,384 | 4.046 | 4.348 | 4,049,405 | 3,784,966–4,240,257 | 4,027,415 |
| Blood | stream | 1,024 | 0.372 | 0.438 | 2,749,289 | 2,307,767–2,895,199 | 2,707,723 |
| Blood | typed_stream | 1,024 | 0.147 | 0.155 | 6,978,091 | 6,591,440–7,245,608 | 6,961,911 |
| alpaca-py | json | 2,048 | 6.755 | 7.396 | 303,182 | 287,061–311,218 | 272,787 |
| alpaca-py | request | 256 | 2.675 | 2.860 | 95,704 | 89,914–100,682 | 95,179 |
| alpaca-py | pages | 16,384 | 54.196 | 70.805 | 302,310 | 291,269–309,743 | 290,741 |
| alpaca-py | stream | 1,024 | 3.736 | 4.054 | 274,092 | 250,591–279,554 | 270,170 |
| TypeScript | json | 2,048 | 0.665 | 0.899 | 3,080,074 | 2,978,433–3,342,484 | 2,860,877 |
| TypeScript | request | 256 | 0.087 | 0.207 | 2,936,285 | 2,576,282–3,018,192 | 2,094,023 |
| TypeScript | pages | 16,384 | 5.151 | 5.607 | 3,180,857 | 2,922,061–3,270,316 | 3,146,248 |
| TypeScript | stream | 1,024 | 0.905 | 4.957 | 1,132,003 | 1,067,486–1,175,234 | 739,441 |
| Go | json | 2,048 | 1.866 | 3.062 | 1,097,462 | 1,034,740–1,136,437 | 990,923 |
| Go | request | 256 | 0.206 | 0.286 | 1,243,884 | 1,192,439–1,323,456 | 1,170,697 |
| Go | pages | 16,384 | 18.351 | 20.488 | 892,801 | 858,106–939,357 | 891,658 |
| Go | stream | 1,024 | 0.303 | 0.473 | 3,377,053 | 2,189,227–3,731,928 | 2,882,828 |
| Rust | json | 2,048 | 6.375 | 6.591 | 321,240 | 313,048–329,188 | 319,387 |
| Rust | request | 256 | 0.901 | 0.962 | 284,008 | 265,941–291,852 | 282,379 |
| Rust | pages | 16,384 | 51.366 | 53.006 | 318,968 | 311,242–327,364 | 318,242 |
| Rust | stream | 1,024 | 0.787 | 0.829 | 1,301,895 | 1,242,584–1,338,237 | 1,292,620 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.552 | 5.88 |
| alpaca-py | 330.110 | 90.46 |
| TypeScript | 49.552 | 84.66 |
| Go | 1.280 | 13.69 |
| Rust | 0.648 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

blood 0.0.25 (store vintage #e480e909) · Ubuntu clang version 18.1.3 (1ubuntu1) · Python 3.12.14 · v24.22.3 · go version go1.26.10 linux/amd64

Commit `8a32f5f6e22df721b7279e1b030cd5ca137a7d5d`
