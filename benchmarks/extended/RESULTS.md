# Offline measurements

15 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.420 | 0.448 | 4,870,612 | 4,642,938–5,038,949 | 4,821,753 |
| Blood | request | 256 | 0.033 | 0.035 | 7,652,527 | 7,462,469–7,915,649 | 7,587,605 |
| Blood | pages | 16,384 | 3.416 | 3.577 | 4,796,030 | 4,651,521–4,973,060 | 4,778,137 |
| Blood | stream | 1,024 | 0.318 | 0.403 | 3,220,956 | 2,508,955–3,365,178 | 3,160,303 |
| Blood | typed_stream | 1,024 | 0.124 | 0.132 | 8,240,520 | 7,864,521–8,547,865 | 8,196,684 |
| alpaca-py | json | 2,048 | 5.772 | 8.241 | 354,810 | 340,370–379,141 | 294,268 |
| alpaca-py | request | 256 | 2.262 | 2.556 | 113,163 | 108,605–119,188 | 111,459 |
| alpaca-py | pages | 16,384 | 46.185 | 76.278 | 354,745 | 345,709–372,165 | 331,619 |
| alpaca-py | stream | 1,024 | 3.146 | 3.273 | 325,502 | 316,234–344,657 | 324,496 |
| TypeScript | json | 2,048 | 0.551 | 0.863 | 3,715,678 | 3,446,547–3,965,058 | 3,323,042 |
| TypeScript | request | 256 | 0.073 | 0.227 | 3,493,545 | 2,586,224–3,625,395 | 2,212,551 |
| TypeScript | pages | 16,384 | 4.411 | 5.648 | 3,714,745 | 2,843,410–3,851,266 | 3,642,174 |
| TypeScript | stream | 1,024 | 0.786 | 4.993 | 1,302,751 | 1,198,799–1,353,184 | 776,588 |
| Go | json | 2,048 | 1.641 | 2.971 | 1,247,807 | 1,182,558–1,317,239 | 1,087,428 |
| Go | request | 256 | 0.185 | 0.267 | 1,386,046 | 1,279,898–1,469,086 | 1,285,252 |
| Go | pages | 16,384 | 15.784 | 18.021 | 1,037,996 | 977,415–1,097,614 | 1,029,127 |
| Go | stream | 1,024 | 0.238 | 0.373 | 4,301,111 | 2,763,027–4,446,490 | 4,049,782 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.579 | 5.88 |
| alpaca-py | 405.431 | 90.47 |
| TypeScript | 52.959 | 84.50 |
| Go | 1.406 | 13.74 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

blood 0.0.25 (store vintage #e480e909) · Ubuntu clang version 18.1.3 (1ubuntu1) · Python 3.12.14 · v24.22.3 · go version go1.26.10 linux/amd64

Commit `a968c679f9d55bc61be819b4cdf6885cb376c8a5`
