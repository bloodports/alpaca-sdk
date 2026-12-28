# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.416 | 0.479 | 4,919,009 | 4,420,825–5,011,023 | 4,775,096 |
| Blood | request | 256 | 0.033 | 0.038 | 7,650,241 | 6,812,134–7,835,695 | 7,433,687 |
| Blood | pages | 16,384 | 3.433 | 3.793 | 4,773,012 | 4,352,398–4,926,619 | 4,696,223 |
| Blood | stream | 1,024 | 0.328 | 0.337 | 3,125,229 | 3,063,859–3,187,400 | 3,122,534 |
| Blood | typed_stream | 1,024 | 0.130 | 0.144 | 7,870,566 | 7,463,122–8,331,232 | 7,754,988 |
| alpaca-py | json | 2,048 | 6.196 | 8.980 | 330,542 | 321,728–334,225 | 275,452 |
| alpaca-py | request | 256 | 2.400 | 2.497 | 106,664 | 105,588–110,615 | 107,176 |
| alpaca-py | pages | 16,384 | 49.014 | 73.151 | 334,271 | 326,458–340,150 | 316,419 |
| alpaca-py | stream | 1,024 | 3.310 | 3.483 | 309,343 | 303,166–316,285 | 308,416 |
| TypeScript | json | 2,048 | 0.585 | 0.874 | 3,502,831 | 3,448,868–3,607,615 | 3,067,980 |
| TypeScript | request | 256 | 0.079 | 0.234 | 3,229,876 | 1,799,421–3,390,190 | 1,905,947 |
| TypeScript | pages | 16,384 | 4.725 | 4.977 | 3,467,602 | 3,353,170–3,537,277 | 3,435,579 |
| TypeScript | stream | 1,024 | 0.831 | 4.926 | 1,232,184 | 1,117,460–1,282,045 | 754,902 |
| Go | json | 2,048 | 1.744 | 3.031 | 1,173,995 | 1,129,669–1,215,741 | 1,042,721 |
| Go | request | 256 | 0.198 | 0.284 | 1,289,783 | 1,206,642–1,317,984 | 1,210,714 |
| Go | pages | 16,384 | 16.941 | 18.977 | 967,149 | 945,209–1,024,600 | 959,440 |
| Go | stream | 1,024 | 0.375 | 0.411 | 2,728,004 | 2,558,382–4,135,937 | 3,051,675 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.528 | 5.88 |
| alpaca-py | 354.049 | 90.45 |
| TypeScript | 49.384 | 84.61 |
| Go | 1.290 | 13.78 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

See [method and limitations](README.md) and [raw samples](results.json).
