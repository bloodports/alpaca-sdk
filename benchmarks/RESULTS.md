# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.453 | 0.494 | 4,521,570 | 4,347,512–4,613,101 | 4,460,564 |
| Blood | request | 256 | 0.036 | 0.038 | 7,023,705 | 6,793,875–7,228,371 | 6,995,208 |
| Blood | pages | 16,384 | 3.619 | 3.733 | 4,527,667 | 4,419,128–4,586,730 | 4,499,765 |
| Blood | stream | 1,024 | 0.328 | 0.393 | 3,120,467 | 2,666,660–3,187,717 | 3,027,047 |
| alpaca-py | json | 2,048 | 5.951 | 6.243 | 344,146 | 336,333–355,794 | 303,210 |
| alpaca-py | request | 256 | 2.299 | 2.359 | 111,338 | 108,854–113,043 | 111,355 |
| alpaca-py | pages | 16,384 | 47.394 | 64.729 | 345,694 | 340,219–349,747 | 330,802 |
| alpaca-py | stream | 1,024 | 3.221 | 3.336 | 317,957 | 308,366–320,170 | 314,888 |
| TypeScript | json | 2,048 | 0.573 | 0.801 | 3,575,450 | 3,531,041–3,701,441 | 3,185,338 |
| TypeScript | request | 256 | 0.076 | 0.180 | 3,362,537 | 3,337,984–3,460,909 | 2,324,729 |
| TypeScript | pages | 16,384 | 4.426 | 4.532 | 3,702,176 | 3,642,661–3,736,630 | 3,695,336 |
| TypeScript | stream | 1,024 | 0.802 | 4.495 | 1,277,327 | 1,215,227–1,324,262 | 822,920 |
| Go | json | 2,048 | 1.618 | 2.645 | 1,265,881 | 1,251,918–1,292,461 | 1,142,225 |
| Go | request | 256 | 0.182 | 0.245 | 1,407,746 | 1,391,561–1,458,199 | 1,332,017 |
| Go | pages | 16,384 | 15.676 | 17.428 | 1,045,189 | 1,018,097–1,076,506 | 1,046,802 |
| Go | stream | 1,024 | 0.240 | 0.378 | 4,262,564 | 4,188,002–4,307,118 | 3,938,614 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.543 | 5.88 |
| alpaca-py | 306.306 | 90.48 |
| TypeScript | 45.789 | 84.44 |
| Go | 1.240 | 13.71 |

Synthetic fixtures only. These rates exclude network and order execution time.

See [method and limitations](README.md) and [raw samples](results.json).
