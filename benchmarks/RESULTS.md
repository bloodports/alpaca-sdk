# Offline measurements

Each latency is for the entire batch. Throughput uses the median batch time.

| SDK | Batch | Items | p50 ms | p95 ms | Items/s |
|---|---|---:|---:|---:|---:|
| Blood | json | 2,048 | 1.368 | 2.364 | 1,497,273 |
| Blood | request | 256 | 0.064 | 0.118 | 3,999,063 |
| Blood | pages | 16,384 | 10.796 | 14.871 | 1,517,594 |
| Blood | stream | 1,024 | 1.302 | 2.055 | 786,613 |
| alpaca-py | json | 2,048 | 8.349 | 13.534 | 245,299 |
| alpaca-py | request | 256 | 3.375 | 4.996 | 75,850 |
| alpaca-py | pages | 16,384 | 71.290 | 141.170 | 229,821 |
| alpaca-py | stream | 1,024 | 4.836 | 6.483 | 211,734 |
| TypeScript | json | 2,048 | 1.199 | 2.015 | 1,708,473 |
| TypeScript | request | 256 | 0.130 | 0.486 | 1,964,199 |
| TypeScript | pages | 16,384 | 9.419 | 13.472 | 1,739,447 |
| TypeScript | stream | 1,024 | 1.955 | 9.480 | 523,837 |
| Go | json | 2,048 | 3.625 | 7.493 | 564,915 |
| Go | request | 256 | 0.418 | 0.722 | 612,664 |
| Go | pages | 16,384 | 32.358 | 52.534 | 506,341 |
| Go | stream | 1,024 | 0.544 | 1.404 | 1,883,520 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 1.455 | 4.97 |
| alpaca-py | 946.647 | 81.66 |
| TypeScript | 115.560 | 61.48 |
| Go | 5.417 | 12.59 |

See [method and limitations](README.md) and [raw samples](results.json).
