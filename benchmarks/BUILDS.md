# Native development builds

Each SDK ran 3 times on 2 logical CPUs (AMD EPYC). Medians include compiler and linker startup. Dependencies were already downloaded.

| SDK | Clean (s) | Unchanged (s) | Edit (s) | Cache + output (MiB) | Binary (MiB) |
|---|---:|---:|---:|---:|---:|
| Blood | 1.360 | 0.025 | 0.154 | 58.01 | 1.23 |
| Go | 9.156 | 0.036 | 0.232 | 117.58 | 9.20 |
| Rust | 18.272 | 0.074 | 0.367 | 532.97 | 34.51 |

Each trial builds the SDK benchmark consumer from an empty compiler cache, rebuilds it unchanged, then changes a client order ID literal and rebuilds. All three outputs are executed and checked offline. Disk usage includes the final executable. The clean Go step uses `-a` and verifies locally compiled package archives. Profiles differ across toolchains. Python and TypeScript use runtime scripts.

blood 0.0.29 (#60aab0c7, store vintage #0a10e4f8) · Ubuntu clang version 18.1.3 (1ubuntu1) · go version go1.26.10 linux/amd64 · rustc 1.94.0 (4a4ef493e 2026-03-02)
