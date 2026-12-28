# Native development builds

Each SDK ran 3 times on 2 logical CPUs (AMD EPYC). Medians include compiler and linker startup. Dependencies were already downloaded.

| SDK | Clean (s) | Unchanged (s) | Edit (s) | Cache + output (MiB) | Binary (MiB) |
|---|---:|---:|---:|---:|---:|
| Blood | 5.104 | 0.038 | 0.262 | 99.31 | 1.40 |
| Go | 13.980 | 0.053 | 0.400 | 117.58 | 9.20 |
| Rust | 28.667 | 0.106 | 0.446 | 532.97 | 34.51 |

Each trial builds the SDK benchmark consumer from an empty compiler cache, rebuilds it unchanged, then changes a client order ID literal and rebuilds. All three outputs are executed and checked offline. Disk usage includes the final executable. The clean Go step uses `-a` and verifies locally compiled package archives. Profiles differ across toolchains. Python and TypeScript use runtime scripts.

blood 0.0.25 (store vintage #e480e909) · Ubuntu clang version 18.1.3 (1ubuntu1) · go version go1.26.10 linux/amd64 · rustc 1.94.0 (4a4ef493e 2026-03-02)
