# Native development builds

Each SDK ran 3 times on 2 logical CPUs (AMD EPYC). Medians include compiler and linker startup. Dependencies were already downloaded.

| SDK | Clean (s) | Unchanged (s) | Edit (s) | Cache + output (MiB) | Binary (MiB) |
|---|---:|---:|---:|---:|---:|
| Blood | 1.431 | 0.026 | 0.160 | 58.10 | 1.22 |
| Go | 8.900 | 0.036 | 0.228 | 117.58 | 9.20 |
| Rust | 17.684 | 0.051 | 0.356 | 532.97 | 34.51 |

Each trial builds the SDK benchmark consumer from an empty compiler cache, rebuilds it unchanged, then changes a client order ID literal and rebuilds. All three outputs are executed and checked offline. Disk usage includes the final executable. The clean Go step uses `-a` and verifies locally compiled package archives. Profiles differ across toolchains. Python and TypeScript use runtime scripts.

blood 0.0.30 (#b47e811c, store vintage #0a10e4f8) · Ubuntu clang version 18.1.3 (1ubuntu1) · go version go1.26.10 linux/amd64 · rustc 1.94.0 (4a4ef493e 2026-03-02)
