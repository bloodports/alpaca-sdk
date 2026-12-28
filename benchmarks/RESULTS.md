# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC 9V74 80-Core Processor). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 1.372 | 3.626 | 1,492,531 | 1,170,430–1,899,001 | 1,236,428 |
| Blood | request | 256 | 0.067 | 0.295 | 3,830,156 | 3,314,602–3,977,317 | 2,347,820 |
| Blood | pages | 16,384 | 10.760 | 18.287 | 1,522,703 | 1,311,059–1,674,457 | 1,305,983 |
| Blood | stream | 1,024 | 1.326 | 2.184 | 772,423 | 762,424–797,914 | 706,540 |
| alpaca-py | json | 2,048 | 8.005 | 21.891 | 255,850 | 204,348–288,525 | 184,421 |
| alpaca-py | request | 256 | 3.380 | 6.562 | 75,745 | 57,132–81,326 | 66,348 |
| alpaca-py | pages | 16,384 | 67.650 | 158.917 | 242,189 | 219,991–268,601 | 203,875 |
| alpaca-py | stream | 1,024 | 4.903 | 11.570 | 208,833 | 135,014–227,656 | 162,869 |
| TypeScript | json | 2,048 | 1.312 | 3.020 | 1,560,895 | 1,162,162–1,781,866 | 1,304,920 |
| TypeScript | request | 256 | 0.127 | 0.693 | 2,019,915 | 1,918,940–2,064,466 | 1,151,015 |
| TypeScript | pages | 16,384 | 9.885 | 17.795 | 1,657,481 | 1,357,171–1,882,555 | 1,387,805 |
| TypeScript | stream | 1,024 | 1.913 | 8.702 | 535,146 | 389,664–645,318 | 355,280 |
| Go | json | 2,048 | 3.340 | 5.596 | 613,214 | 533,225–733,118 | 556,114 |
| Go | request | 256 | 0.370 | 0.752 | 691,619 | 661,581–768,997 | 580,102 |
| Go | pages | 16,384 | 30.848 | 61.823 | 531,123 | 501,930–547,484 | 453,185 |
| Go | stream | 1,024 | 0.479 | 0.814 | 2,137,667 | 1,727,640–2,549,464 | 1,850,221 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 1.556 | 4.98 |
| alpaca-py | 925.060 | 81.62 |
| TypeScript | 130.213 | 61.48 |
| Go | 3.920 | 12.39 |

Synthetic fixtures only. These rates exclude network and order execution time.

See [method and limitations](README.md) and [raw samples](results.json).
