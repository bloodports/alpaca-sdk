# Offline measurements

Each latency is for the entire batch. Throughput uses the median batch time.

| SDK | Batch | Items | p50 ms | p95 ms | Items/s |
|---|---|---:|---:|---:|---:|
| Blood | json | 2,048 | 1.495 | 2.742 | 1,370,223 |
| Blood | request | 256 | 0.068 | 0.272 | 3,779,156 |
| Blood | pages | 16,384 | 12.729 | 24.490 | 1,287,145 |
| Blood | stream | 1,024 | 1.302 | 2.772 | 786,493 |
| alpaca-py | json | 2,048 | 8.652 | 19.310 | 236,697 |
| alpaca-py | request | 256 | 3.541 | 6.452 | 72,293 |
| alpaca-py | pages | 16,384 | 72.210 | 144.953 | 226,893 |
| alpaca-py | stream | 1,024 | 5.384 | 10.958 | 190,200 |
| TypeScript | json | 2,048 | 1.411 | 3.034 | 1,451,779 |
| TypeScript | request | 256 | 0.126 | 0.745 | 2,036,498 |
| TypeScript | pages | 16,384 | 11.656 | 31.142 | 1,405,676 |
| TypeScript | stream | 1,024 | 2.464 | 10.458 | 415,519 |
| Go | json | 2,048 | 4.402 | 9.523 | 465,194 |
| Go | request | 256 | 0.419 | 1.367 | 611,507 |
| Go | pages | 16,384 | 33.838 | 48.204 | 484,188 |
| Go | stream | 1,024 | 0.429 | 1.265 | 2,385,756 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 1.361 | 4.60 |
| alpaca-py | 997.344 | 84.52 |
| TypeScript | 119.624 | 62.48 |
| Go | 3.455 | 12.54 |

See [method and limitations](README.md) and [raw samples](results.json).
