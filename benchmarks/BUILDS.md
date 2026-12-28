# Native development builds

Each SDK ran 3 times on 2 logical CPUs (AMD EPYC). Medians include compiler and linker startup. Dependencies were already downloaded.

| SDK | Clean (s) | Unchanged (s) | Edit (s) | Cache + output (MiB) | Binary (MiB) |
|---|---:|---:|---:|---:|---:|
| Blood | 1.550 | 0.028 | 0.189 | 58.00 | 1.33 |
| Go | 9.793 | 0.044 | 0.267 | 117.58 | 9.20 |
| Rust | 20.469 | 0.064 | 0.363 | 532.97 | 34.51 |

Each trial builds the SDK benchmark consumer from an empty compiler cache, rebuilds it unchanged, then changes a client order ID literal and rebuilds. All three outputs are executed and checked offline. Disk usage includes the final executable. The clean Go step uses `-a` and verifies locally compiled package archives. Profiles differ across toolchains. Python and TypeScript use runtime scripts.

blood 0.0.26 (#9278c48e, store vintage #33f2e756) · Ubuntu clang version 18.1.3 (1ubuntu1) · go version go1.26.10 linux/amd64 · rustc 1.94.0 (4a4ef493e 2026-03-02)
