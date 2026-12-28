# Offline measurements

Each latency is for the entire batch. Throughput uses the median batch time.

| SDK | Batch | Items | p50 ms | p95 ms | Items/s |
|---|---|---:|---:|---:|---:|
| Blood | json | 2,048 | 1.346 | 2.648 | 1,521,548 |
| Blood | request | 256 | 0.071 | 0.192 | 3,627,398 |
| Blood | pages | 16,384 | 12.798 | 21.045 | 1,280,161 |
| Blood | stream | 1,024 | 1.449 | 3.117 | 706,679 |
| alpaca-py | json | 2,048 | 9.023 | 19.192 | 226,974 |
| alpaca-py | request | 256 | 3.767 | 10.240 | 67,963 |
| alpaca-py | pages | 16,384 | 82.173 | 214.263 | 199,383 |
| alpaca-py | stream | 1,024 | 5.396 | 8.310 | 189,779 |
| TypeScript | json | 2,048 | 1.505 | 3.241 | 1,361,120 |
| TypeScript | request | 256 | 0.150 | 1.048 | 1,703,578 |
| TypeScript | pages | 16,384 | 10.680 | 16.805 | 1,534,072 |
| TypeScript | stream | 1,024 | 2.146 | 10.357 | 477,091 |
| Go | json | 2,048 | 4.270 | 8.121 | 479,613 |
| Go | request | 256 | 0.434 | 1.190 | 590,214 |
| Go | pages | 16,384 | 32.648 | 53.000 | 501,833 |
| Go | stream | 1,024 | 0.440 | 0.975 | 2,329,337 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 1.657 | 4.66 |
| alpaca-py | 1240.643 | 83.98 |
| TypeScript | 139.386 | 62.36 |
| Go | 4.126 | 12.58 |

See [method and limitations](README.md) and [raw samples](results.json).
