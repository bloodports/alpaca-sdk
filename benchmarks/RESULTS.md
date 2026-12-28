# Offline measurements

Each latency is for the entire batch. Throughput uses the median batch time.

| SDK | Batch | Items | p50 ms | p95 ms | Items/s |
|---|---|---:|---:|---:|---:|
| Blood | json | 2,048 | 1.429 | 2.442 | 1,433,091 |
| Blood | request | 256 | 0.069 | 0.218 | 3,736,081 |
| Blood | pages | 16,384 | 13.053 | 18.817 | 1,255,199 |
| Blood | stream | 1,024 | 1.427 | 3.105 | 717,802 |
| alpaca-py | json | 2,048 | 10.267 | 48.334 | 199,475 |
| alpaca-py | request | 256 | 3.843 | 6.426 | 66,617 |
| alpaca-py | pages | 16,384 | 84.233 | 245.398 | 194,509 |
| alpaca-py | stream | 1,024 | 5.734 | 9.892 | 178,587 |
| TypeScript | json | 2,048 | 1.232 | 2.489 | 1,662,784 |
| TypeScript | request | 256 | 0.125 | 0.831 | 2,054,839 |
| TypeScript | pages | 16,384 | 10.734 | 17.155 | 1,526,351 |
| TypeScript | stream | 1,024 | 2.232 | 15.816 | 458,714 |
| Go | json | 2,048 | 3.897 | 6.718 | 525,554 |
| Go | request | 256 | 0.382 | 1.366 | 669,292 |
| Go | pages | 16,384 | 33.734 | 61.381 | 485,688 |
| Go | stream | 1,024 | 0.499 | 1.394 | 2,052,117 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 2.021 | 4.63 |
| alpaca-py | 1275.281 | 84.05 |
| TypeScript | 133.044 | 62.43 |
| Go | 5.675 | 12.41 |

See [method and limitations](README.md) and [raw samples](results.json).
