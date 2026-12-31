# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.382 | 0.403 | 5,354,416 | 5,116,265–5,498,725 | 5,306,470 |
| Blood | request | 256 | 0.027 | 0.028 | 9,642,548 | 9,064,193–9,927,098 | 9,590,532 |
| Blood | pages | 16,384 | 3.053 | 3.187 | 5,366,850 | 5,241,349–5,463,949 | 5,329,534 |
| Blood | stream | 1,024 | 0.286 | 0.324 | 3,584,091 | 3,516,037–3,709,500 | 3,560,075 |
| Blood | typed_stream | 1,024 | 0.118 | 0.128 | 8,702,229 | 8,048,480–8,975,764 | 8,629,181 |
| alpaca-py | json | 2,048 | 5.544 | 5.650 | 369,439 | 365,212–384,070 | 336,138 |
| alpaca-py | request | 256 | 2.175 | 2.238 | 117,675 | 115,211–121,525 | 118,274 |
| alpaca-py | pages | 16,384 | 44.370 | 60.944 | 369,256 | 365,495–384,121 | 357,107 |
| alpaca-py | stream | 1,024 | 3.029 | 3.074 | 338,098 | 335,225–351,354 | 341,727 |
| TypeScript | json | 2,048 | 0.527 | 0.745 | 3,883,267 | 3,777,350–4,047,903 | 3,422,749 |
| TypeScript | request | 256 | 0.070 | 0.173 | 3,677,580 | 3,540,508–3,732,431 | 2,569,790 |
| TypeScript | pages | 16,384 | 4.157 | 4.259 | 3,941,237 | 3,861,199–4,089,715 | 3,960,250 |
| TypeScript | stream | 1,024 | 0.748 | 3.394 | 1,368,735 | 1,317,482–1,428,819 | 925,907 |
| Go | json | 2,048 | 1.547 | 2.534 | 1,323,847 | 1,255,244–1,414,061 | 1,192,295 |
| Go | request | 256 | 0.173 | 0.265 | 1,480,667 | 1,295,737–1,607,333 | 1,363,618 |
| Go | pages | 16,384 | 14.546 | 15.610 | 1,126,381 | 1,109,729–1,172,341 | 1,130,678 |
| Go | stream | 1,024 | 0.230 | 0.356 | 4,454,866 | 2,920,383–4,566,108 | 4,154,021 |
| Rust | json | 2,048 | 5.104 | 5.349 | 401,228 | 383,461–407,648 | 398,757 |
| Rust | request | 256 | 0.728 | 0.771 | 351,442 | 332,595–353,997 | 346,845 |
| Rust | pages | 16,384 | 40.795 | 41.988 | 401,622 | 393,294–407,889 | 400,303 |
| Rust | stream | 1,024 | 0.637 | 0.666 | 1,606,988 | 1,551,066–1,643,050 | 1,604,681 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.443 | 5.75 |
| alpaca-py | 292.869 | 90.48 |
| TypeScript | 42.251 | 84.69 |
| Go | 1.138 | 13.62 |
| Rust | 0.550 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

See [method and limitations](README.md) and [raw samples](results.json).
