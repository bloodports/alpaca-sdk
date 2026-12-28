# Offline measurements

Each latency is for the entire batch. Throughput uses the median batch time.

| SDK | Batch | Items | p50 ms | p95 ms | Items/s |
|---|---|---:|---:|---:|---:|
| Blood | json | 2,048 | 1.372 | 3.626 | 1,492,531 |
| Blood | request | 256 | 0.067 | 0.295 | 3,830,156 |
| Blood | pages | 16,384 | 10.760 | 18.287 | 1,522,703 |
| Blood | stream | 1,024 | 1.326 | 2.184 | 772,423 |
| alpaca-py | json | 2,048 | 8.005 | 21.891 | 255,850 |
| alpaca-py | request | 256 | 3.380 | 6.562 | 75,745 |
| alpaca-py | pages | 16,384 | 67.650 | 158.917 | 242,189 |
| alpaca-py | stream | 1,024 | 4.903 | 11.570 | 208,833 |
| TypeScript | json | 2,048 | 1.312 | 3.020 | 1,560,895 |
| TypeScript | request | 256 | 0.127 | 0.693 | 2,019,915 |
| TypeScript | pages | 16,384 | 9.885 | 17.795 | 1,657,481 |
| TypeScript | stream | 1,024 | 1.913 | 8.702 | 535,146 |
| Go | json | 2,048 | 3.340 | 5.596 | 613,214 |
| Go | request | 256 | 0.370 | 0.752 | 691,619 |
| Go | pages | 16,384 | 30.848 | 61.823 | 531,123 |
| Go | stream | 1,024 | 0.479 | 0.814 | 2,137,667 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 1.556 | 4.98 |
| alpaca-py | 925.060 | 81.62 |
| TypeScript | 130.213 | 61.48 |
| Go | 3.920 | 12.39 |

See [method and limitations](README.md) and [raw samples](results.json).
