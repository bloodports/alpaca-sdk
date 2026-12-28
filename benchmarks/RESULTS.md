# Offline measurements

5 processes per SDK on one logical CPU (AMD EPYC). 5 warm-up and 25 timed batches per workload per process.

Latency covers a whole batch. Median rate uses the pooled p50. The range shows the slowest and fastest process medians. Overall rate divides total items by total timed seconds, including slow batches.

| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |
|---|---|---:|---:|---:|---:|---:|---:|
| Blood | json | 2,048 | 0.475 | 0.536 | 4,308,006 | 4,063,186–4,525,357 | 4,244,990 |
| Blood | request | 256 | 0.038 | 0.039 | 6,786,671 | 6,633,327–7,275,621 | 6,836,391 |
| Blood | pages | 16,384 | 3.745 | 3.929 | 4,374,906 | 4,225,617–4,496,325 | 4,360,758 |
| Blood | stream | 1,024 | 0.363 | 0.395 | 2,819,671 | 2,625,755–2,980,765 | 2,803,992 |
| Blood | typed_stream | 1,024 | 0.139 | 0.148 | 7,345,135 | 7,112,050–7,446,244 | 7,280,875 |
| alpaca-py | json | 2,048 | 6.965 | 8.257 | 294,024 | 282,664–303,385 | 256,129 |
| alpaca-py | request | 256 | 2.559 | 2.717 | 100,058 | 97,565–102,275 | 99,422 |
| alpaca-py | pages | 16,384 | 55.205 | 86.814 | 296,785 | 284,849–309,614 | 274,834 |
| alpaca-py | stream | 1,024 | 3.660 | 5.509 | 279,803 | 229,416–285,135 | 264,900 |
| TypeScript | json | 2,048 | 0.622 | 1.001 | 3,294,087 | 3,215,535–3,445,851 | 2,950,397 |
| TypeScript | request | 256 | 0.084 | 0.245 | 3,064,474 | 2,935,982–3,236,491 | 2,086,899 |
| TypeScript | pages | 16,384 | 5.093 | 5.385 | 3,216,717 | 3,186,965–3,336,423 | 3,218,804 |
| TypeScript | stream | 1,024 | 0.892 | 5.866 | 1,147,766 | 1,117,656–1,194,304 | 669,185 |
| Go | json | 2,048 | 1.844 | 3.189 | 1,110,750 | 1,034,901–1,162,207 | 973,341 |
| Go | request | 256 | 0.210 | 0.319 | 1,220,821 | 964,585–1,341,094 | 1,112,441 |
| Go | pages | 16,384 | 18.029 | 20.163 | 908,736 | 888,464–947,889 | 901,024 |
| Go | stream | 1,024 | 0.277 | 0.435 | 3,691,793 | 2,392,104–3,796,854 | 3,260,859 |
| Rust | json | 2,048 | 5.917 | 6.237 | 346,136 | 337,038–352,752 | 343,392 |
| Rust | request | 256 | 0.865 | 0.919 | 295,838 | 282,325–299,999 | 292,450 |
| Rust | pages | 16,384 | 48.303 | 51.080 | 339,194 | 334,357–346,594 | 338,842 |
| Rust | stream | 1,024 | 0.760 | 0.940 | 1,346,890 | 1,216,379–1,370,422 | 1,291,868 |

| SDK | Median startup ms | Median peak RSS MiB |
|---|---:|---:|
| Blood | 0.703 | 5.88 |
| alpaca-py | 444.578 | 90.47 |
| TypeScript | 51.638 | 84.57 |
| Go | 1.271 | 13.78 |
| Rust | 0.653 | 4.75 |

Synthetic fixtures only. These rates exclude network and order execution time.

Blood `stream` returns generic events. `typed_stream` returns US stock trades from the same frames. Compare the latter with the other SDKs’ trade dispatchers.

Rust uses the community apca 0.31.0 SDK with rustc 1.94.0 (4a4ef493e 2026-03-02). The harness adapts multi-symbol bars and MessagePack trades.

See [method and limitations](README.md) and [raw samples](results.json).
