# Offline comparison

[Measured results](RESULTS.md) · [All samples and host details](results.json) · [SDK and compiler revisions](../docs/upstream.json)

Five SDKs process identical synthetic inputs on Linux x86-64. No HTTP, feed connections or order submissions occur during measurement. These numbers describe specific SDKs, adapters and compiler profiles. Live execution quality and network latency are outside the comparison.

[Blacksmith run 53135241545](https://github.com/bloodports/alpaca-sdk/actions/runs/53135241545) measured the v0.1.2 candidate at [`117390c`](https://github.com/bloodports/alpaca-sdk/commit/117390c10401d505f67b764db24acabe96d2a0c5) on January 1, 2027. Both runtime sample sizes and the build trials ran on the same Linux x86-64 runner.

| Sample | Report | Raw data | Graphics |
|---|---|---|---|
| 5 processes per SDK | [Standard](RESULTS.md) | [2,625 batches](results.json) | [README table](../README.md#offline-performance) |
| 15 processes per SDK | [Extended](extended/RESULTS.md) | [7,875 batches](extended/results.json) | [Throughput](../assets/campaign/alpaca-benchmarks.png) · [Memory and startup](../assets/campaign/alpaca-memory-startup.png) |
| 3 trials per native SDK | [Builds](BUILDS.md) | [9 trials](builds.json) | [Builds and disk usage](../assets/campaign/alpaca-builds.png) |

## Release comparison

The [v0.1.0](https://github.com/bloodports/alpaca-sdk/tree/v0.1.0/benchmarks), [v0.1.1](https://github.com/bloodports/alpaca-sdk/tree/v0.1.1/benchmarks) and v0.1.2 candidate runs used identical synthetic fixtures. Runtime rows use 15 fresh processes per SDK. Build rows use three trials. The final column compares the candidate with v0.1.1 using unrounded measurements. Higher rates and lower times, memory and disk use are preferable.

| Blood workload | v0.1.0 · Blood 0.0.26 | v0.1.1 · Blood 0.0.29 | v0.1.2 candidate · Blood 0.0.30 | vs v0.1.1 |
|---|---:|---:|---:|---:|
| JSON bars/s | 5,115,997 | 5,262,739 | 5,076,104 | -3.5% |
| Orders serialized/s | 7,816,317 | 9,559,016 | 9,288,150 | -2.8% |
| Paginated bars/s | 5,039,117 | 5,231,070 | 5,072,466 | -3.0% |
| Typed trades/s | 7,881,531 | 8,746,156 | 8,292,102 | -5.2% |
| Generic trades/s | 3,175,430 | 3,473,388 | 3,285,147 | -5.4% |
| Startup (ms) | 0.498 | 0.462 | 0.436 | -5.5% |
| Peak RSS (MiB) | 5.88 | 5.75 | 5.75 | 0.0% |
| Clean build (s) | 1.550 | 1.360 | 1.431 | +5.2% |
| Unchanged (ms) | 27.6 | 24.5 | 26.2 | +7.1% |
| One-line edit (ms) | 189.0 | 153.8 | 160.3 | +4.3% |
| Cache + output (MiB) | 58.00 | 58.01 | 58.10 | +0.1% |

### How much did the runs vary?

Blood’s throughput medians fell by 2.8% to 5.4% compared with v0.1.1. The benchmark code and fixture hashes matched v0.1.1. The four comparison SDKs and their runtimes also kept the same versions. Of the 16 throughput measurements for those SDKs, 15 also decreased. The jobs ran separately, so these figures cannot isolate the effect of the SDK or compiler changes.

The table shows the lowest and highest **process medians** in millions of items per second across 15 processes per job. The ranges overlap for every workload. The observed spread alone cannot establish whether performance changed.

| Workload | [v0.1.1](https://github.com/bloodports/alpaca-sdk/blob/v0.1.1/benchmarks/extended/RESULTS.md) | [v0.1.2 candidate](extended/RESULTS.md) |
|---|---:|---:|
| JSON bars/s | 4.92–5.43 | 4.81–5.17 |
| Orders serialized/s | 9.02–9.89 | 8.66–9.70 |
| Paginated bars/s | 4.89–5.37 | 4.78–5.15 |
| Typed trades/s | 8.09–8.92 | 7.81–8.48 |
| Generic trades/s | 3.23–3.64 | 3.04–3.52 |

### Order construction

The v0.1.2 candidate built and serialized 9.23 million orders/s with five processes and 9.29 million with 15. Each process worked on the same fixed limit order, including decimal validation, JSON encoding and request validation. The output remained 125 bytes. No orders reached Alpaca.

The [earlier v0.1.1 candidate](https://github.com/bloodports/alpaca-sdk/actions/runs/52850512982) at `148b4ad` used Blood 0.0.28 and measured 6,316,776 orders/s. After upgrading to Blood 0.0.29 and inlining the private positive-decimal wrapper, the [v0.1.1 release benchmark](https://github.com/bloodports/alpaca-sdk/actions/runs/53056067665) at `130ae51` measured 9,559,016 orders/s (+51.3%).

### Paired check on one local CPU

To check whether the hosted differences repeated on a single machine, we ran the two Blood versions back-to-back on one logical AMD EPYC 9V74 CPU with Debian Clang 19.1.7. Each of two sessions ran 20 pairs of fresh processes, alternating which version started first. Both sessions produced identical executable hashes for each revision. These local samples are separate from the Blacksmith results and graphics.

| Throughput change from v0.1.1 | [First 20 pairs](paired/0.1.1-0.1.2-a.json) | [Second 20 pairs](paired/0.1.1-0.1.2-b.json) |
|---|---:|---:|
| JSON bars | −3.1% | −1.5% |
| Orders serialized | −0.8% | −2.5% |
| Paginated bars | −5.1% | +0.7% |
| Typed trades | −0.6% | −5.2% |
| Generic trades | +4.9% | +6.9% |

Each entry is the median of 20 percentage changes. Within each pair we divide the previous median batch time by the candidate median batch time, subtract one and multiply by 100. Positive values mean higher throughput. Every workload showed both increases and decreases across pairs. For example, typed trade throughput ranged from 37.7% lower to 61.6% higher. The wide spread limits how precisely we can estimate a change.

[Verify the saved pairs or repeat the experiment](#repeat-the-paired-check).

## Typed stock dispatch

The five-process and 15-process suites ran sequentially on one Blacksmith runner with the same binaries and inputs. Each process contributed 25 timed batches of 1,024 trades per path. Values are pooled median rates in millions of trades per second. Parentheses show the slowest and fastest process medians.

| Trade decoder | 5 processes | 15 processes |
|---|---:|---:|
| Blood typed | 8.11 (7.91–8.44) | 8.29 (7.81–8.48) |
| Blood generic | 3.26 (3.15–3.49) | 3.29 (3.04–3.52) |
| Go | 4.27 (2.81–4.45) | 4.37 (2.79–4.48) |
| Rust | 1.52 (1.48–1.53) | 1.54 (1.46–1.55) |
| TypeScript | 1.31 (1.29–1.34) | 1.33 (1.25–1.39) |
| Python | 0.32 (0.32–0.34) | 0.33 (0.30–0.34) |

Each Blood process runs both decoders. In the extended run, the typed path processed 2.52 times as many trades per second as the generic path. This comparison applies to US stock trades. Quotes, control messages and other channels still use the general decoder. Treat small differences between runs cautiously, especially when process ranges overlap.

## Native development builds

[Build report](BUILDS.md) · [Raw trials](builds.json) · [Build graphic](../assets/campaign/alpaca-builds.png)

The graphic shows medians. These ranges span all three trials.

| SDK | Clean (s) | Unchanged (ms) | One-line edit (ms) |
|---|---:|---:|---:|
| Blood | 1.33–1.43 | 24–29 | 145–215 |
| Go | 8.89–9.50 | 35–37 | 224–238 |
| Rust | 17.50–18.79 | 46–59 | 320–393 |

The build test measures what happens when a developer or agent builds the benchmark program against each SDK. It runs after the runtime comparison. It rotates the order of Blood, Go and Rust across three independent trials per SDK, each on up to two logical CPUs. Every trial uses a new directory and builds the same target three times.

1. **Clean** starts with an empty compiler cache. Dependency sources and toolchains are already available. The OS page cache is left alone.
2. **Unchanged** rebuilds the same program in place.
3. **Edit** changes one client order ID literal and rebuilds with the existing cache.

Times include the build command, compiler and linker. After every build the harness executes the binary offline and checks the serialized ID outside the timer. This detects a stale executable after an edit. Disk usage is the allocated space reported by GNU `du -s -B1` for the isolated cache and output tree after each step. The table shows the post-edit footprint, counting hard links once. The binary column shows the executable’s file length separately. Downloaded packages, shared tools and source checkouts are excluded.

| Consumer | Development command | Isolated storage |
|---|---|---|
| Blood | `blood build measure.main --dev --frozen` | `BLOOD_CACHE_DIR` and output binary |
| Go | `go build -mod=readonly` with the benchmark overlay and `-a` for clean builds only | `GOCACHE` and output binary |
| Rust | `cargo +1.94.0 build --frozen` | Cargo target directory, including debug output |

We discarded an earlier run in which the first Go build took about as long as a warm edit and wrote almost no compiler cache. To guard against shared build caches, the harness disables Go environment overrides and external cache programs, forces recompilation with `-a` on the first step, and records the local package archive count. All three trials recorded 214 package archives each. The check rejects a clean build with fewer than 100 archives.

Profiles, debug information and dependency graphs differ. This is a small consumer edit. Changing SDK interfaces or dependencies may invalidate much more work. The Python and Node runners load installed packages directly and have no corresponding native executable build. Their import costs appear in the startup comparison.

## Earlier decoder improvements

We compared [9ab48a9](https://github.com/bloodports/alpaca-sdk/actions/runs/52338636555) and [352aef8](https://github.com/bloodports/alpaca-sdk/actions/runs/52342746408) on separate Blacksmith runners with the same reported CPU, toolchains, benchmark code and fixture hashes. Each run used five processes per SDK. Rates are pooled medians.

| Blood workload | Before | After | Change |
|---|---:|---:|---:|
| JSON bars/s | 2,847,700 | 4,521,570 | +58.8% |
| Paginated bars/s | 2,795,965 | 4,527,667 | +61.9% |
| MessagePack trades/s | 1,312,331 | 3,120,467 | +137.8% |

The compact bar reader accepts numeric stock, crypto and option bars in any key order. It uses Blood’s string and number readers and falls back to derived decoding for other shapes. The benchmark measures stock bars only. MessagePack now goes directly from a bounded reader to the event payload. In that run Go led on streams at 4,262,564 trades/s. The Go callback received a typed trade, while the original Blood benchmark built a generic event with a JSON payload and formatted timestamp extensions as RFC 3339.

The unchanged order builder also measured 7.5% faster across runs. The changes can include runner variation. In the second run, the range of Blood process medians for both bar workloads was entirely above TypeScript’s, and the stream range was entirely below Go’s.

## Run on GitHub

Open [Actions → SDK benchmarks](https://github.com/bloodports/alpaca-sdk/actions/workflows/benchmark.yml), select **Run workflow**, pick a trusted branch and choose **5** (standard) or **15** (extended) fresh processes per SDK. Choose **both** to run the two suites in sequence on one runner using the same binaries. Enable **Include three isolated build trials per native SDK** to measure development builds as well. For the current candidate, run the following with the build trials enabled.

```sh
gh workflow run benchmark.yml --repo bloodports/alpaca-sdk --ref release/0.1.2 -f rounds=both -f builds=true
```

The manual job uses one `blacksmith-2vcpu-ubuntu-2404` runner. The organization must enable the [Blacksmith GitHub app](https://docs.blacksmith.sh/introduction/quickstart) for this repository. The job fetches the pinned compiler, runtimes, SDKs and dependencies before measuring. The timed workloads use only synthetic data. No Alpaca credentials are needed.

Read the **Summary** tab and download the `sdk-benchmarks-…` artifact within 30 days. It contains `RESULTS.md` and `results.json` with the commit, UTC timestamp, host, tool versions, checksums and all 2,625 or 7,875 timed batches. With `both`, the longer run is stored under `extended/`. The optional build step adds `BUILDS.md` and `builds.json`. The workflow has read-only repository permissions and leaves the baseline alone. Push and PR checks validate the saved benchmark and compile the Blood harness. They never run the timing suite.

Compare runs on the same runner class and check the CPU model. Each row reports the fastest and slowest process medians alongside the pooled rate. Wide ranges can make small differences inconclusive. Overall throughput includes every timed batch, so occasional stalls can lower it even when p50 stays flat. The runner can vary between jobs.

## Reproduce

Use a fresh scratch directory when reference pins change. To reproduce the recorded candidate, check out `117390c10401d505f67b764db24acabe96d2a0c5`. The raw files record the toolchains, SDK revisions and fixture hashes.

For this checkout use Blood 0.0.30 with Clang 18.1.3 (Blacksmith) or Clang 19 (local), Python 3.12, Node 24 with npm, rustup, pkg-config, OpenSSL development headers, GNU time and du, Git and a writable scratch directory. Complete the SDK’s one-time `blood pkg fetch` first. Exact versions are in the result file. From the repository root run the following.

```sh
export ALPACA_REFS="$(mktemp -d)"
benchmarks/setup         # network required for tools and pinned references
benchmarks/run --rounds 5 --output-dir build/benchmark
python3 benchmarks/run.py --check --output-dir build/benchmark
python3 benchmarks/build_times.py     # optional, three trials per native SDK
python3 benchmarks/build_times.py --check
```

Use `--rounds 15` for a longer run. To deliberately replace the checked-in baseline, run `benchmarks/run` without arguments. This updates the raw data, report and root README table. Use `python3 benchmarks/run.py --summary-only` to regenerate the tables from existing measurements.

The online step fetches the three commits into scratch. Python packages are pinned in `requirements.txt`, the TypeScript checkout supplies its npm lock, and the Go checkout supplies go.mod and go.sum. The source build of alpaca-py uses a dynamic version, so the commit is the identifier. The Go toolchain archive is checksum-verified. The offline build uses a Go overlay to expose the SDK's private message dispatcher to the harness without changing the reference checkout. The setup script installs rustc 1.94.0 via rustup and fetches the crates in `rust/Cargo.lock`. These runtimes are only needed for benchmarking.

### Repeat the paired check

The [paired runner](release_pairs.py) builds each revision in its own temporary directory and runs both release binaries on the same fixtures. To check the archived timings without compilers or network access, run the first command below. It also prints the full range for each session.

To take new measurements on Linux x86-64, use a clone with both revisions available. Install Blood 0.0.29 and 0.0.30 with the installer from each revision and populate their package caches with `blood pkg fetch`. The default compiler directories are `~/.local/blood-0.0.29` and `~/.local/blood-0.0.30`. Use `--compilers` to select a different parent directory. Run `benchmarks/fixtures.py` with the benchmark Python dependencies to prepare `build/pages.ndjson`.

```sh
python3 benchmarks/release_pairs.py --check benchmarks/paired/0.1.1-0.1.2-*.json
python3 benchmarks/release_pairs.py --measure v0.1.1 117390c10401d505f67b764db24acabe96d2a0c5
```

Use only trusted revisions. The measurement writes `build/release-pairs.json` by default. Set `--output` to a different file for each repeat.

## Method

* Five fresh processes per SDK by default, or 15 for extended runs, rotating their order. Each workload discards five warm-up batches and measures 25 more. Each summary pools 125 or 375 samples per SDK and workload. p50 is the median, p95 uses nearest rank. Median items/s divides batch size by p50 seconds. All five runners use monotonic nanosecond clocks and the same order for shared workloads. Blood runs the additional typed stream workload last.
* One logical CPU via Linux affinity. Go and OpenBLAS each use one worker. Blood uses `blood build measure.main --release --frozen`, Go uses `go build`, Rust uses `cargo +1.94.0 build --release --frozen`, TypeScript uses the official tsup build, and CPython runs the installed wheel. Fixture reads, result output and startup are outside the timed loops.
* Startup measures spawning through exiting an otherwise empty runner with its imports. This includes interpreter and module initialization. No filesystem caches were flushed. GNU time reports peak resident memory for the entire workload process in KiB. The summary uses the median across the process measurements, including runtime and fixtures. Memory is not allocated bytes per operation.
* Outside the timed loops each SDK also decodes the first SYN candle and trade. The controller checks their timestamps, opening price, high, low, close, volume, trade count, VWAP, price, size, symbol, ID, exchange, conditions and tape against the fixture values. It accepts different UTC and decimal spellings. It checks every measured count and ID sum. It compares the seven common limit-order fields, normalizing quantities and prices with decimal arithmetic. Raw outputs retain different key orders, omitted fields, numeric representations and Go's additional null/default fields.

| Batch | Work in one sample |
|---|---|
| json | Decode the first 256-bar page eight times and count rows for four symbols. |
| request | Construct and serialize 256 equivalent day limit orders with a stable client ID. No transmission. |
| pages | Decode 64 successive 256-bar responses, validate each next token including the terminal null, and count 16,384 bars. No HTTP or page accumulation. |
| stream | Decode 16 copies of a MessagePack batch of 64 trades with timestamp extensions, dispatch trades by type and sum the IDs. Blood uses its original generic event decoder. |
| typed_stream | Repeat the same workload in Blood with `decode_stock_frame`. The other four SDKs already dispatch mapped trades in `stream`. |

Each Blood process measures both stream paths. Before timing, the harness compares all modeled fields and symbols for all 64 trades between the two paths. The typed path reads US equity trades into the same owned `StockTrade` records returned by `Event.message`. It avoids building a JSON object for each ordinary trade. Both paths format timestamps as RFC 3339 and preserve numeric text. The timed loops exclude session login, replay detection and socket I/O.

`fixtures.py` materializes the checked-in first page and frame and the larger ignored NDJSON file. Their SHA-256 values are recorded. The raw file also records a digest of the SDK and Blood runner sources, workspace and lockfile. `python3 benchmarks/run.py --check` rechecks all recorded projections, run counts, fixture digests and summaries offline. It flags an older source digest without altering the recorded measurements. Blood uses the generated StockBarsResp, exact numbers, the validated order builder and both stream decoders. Python uses BarSet, LimitOrderRequest and DataStream._cast. TypeScript uses StockBarsRespFromJSON, orders.buildLimitOrder plus CreateOrderRequestToJSON, and mapTrade with its MessagePack dependency. Go uses encoding/json with marketdata.Bar, PlaceOrderRequest with decimal values and the SDK's own stream decoder and callback.

Rust uses [apca 0.31.0](https://docs.rs/apca/0.31.0/), a [community SDK](https://docs.alpaca.markets/us/docs/sdks-and-tools). The [adapter](rust/src/main.rs) wraps its single-symbol bar type with the trade count and the multi-symbol page envelope. It constructs orders with `CreateReqInit`. The benchmark frame carries binary timestamps, so the adapter decodes them with rmp-serde, constructs apca trades and retains exchange, tape and conditions alongside each trade. The Rust figures include this conversion. The controller checks the shared projection and the Rust runner verifies all 64 trade IDs and subsecond timestamps before timing.

SDKs do different amounts of validation, allocation, date conversion and numerical coercion. Python and JavaScript use their SDKs' normal numeric paths here. The fixtures intentionally use ordinary values for cross-language agreement. Separate Blood tests cover exact numbers and IDs above JavaScript's safe integer limit. These comparisons do not establish general SDK parity.

## Rust CPU target check

The Blacksmith graphics retain each toolchain’s defaults. [Blood 0.0.30 targets x86-64-v3](https://github.com/anomalyco/blood/blob/v0.0.30/docs/blood-defaults.md#cpu) on Linux x86-64, including AVX2. Rust 1.94.0 uses the x86-64 baseline with SSE2. Libraries can select faster instructions at runtime.

In a **separate local experiment** on one logical AMD EPYC 9V74 CPU, we rebuilt the same Rust runner and its crates with `-C target-cpu=x86-64-v3`. Ten pairs of processes alternated which build ran first. Each process used five warm-up and 25 timed batches per workload. Each percentage compares throughput within a pair using the two median batch times. Positive values favor v3.

| Rust workload | Median change | Pair range |
|---|---:|---:|
| JSON bars | −2.5% | −16.7% to +41.8% |
| Order encoding | −11.2% | −61.3% to +38.7% |
| Paginated bars | +2.7% | −2.2% to +25.7% |
| MessagePack trades | −12.3% | −37.3% to +38.9% |

Every workload showed both gains and losses. This noisy sample cannot establish a consistent benefit from changing the Rust target. The v3 profile also enables instructions beyond AVX2. These local samples stay separate from the hosted rankings.

[Raw pairs](rust-cpu.json) · [Runner](rust_cpu.py). After running the setup and fixture generation above on an x86-64-v3 Linux host, run `python3 benchmarks/rust_cpu.py`. It writes `build/rust-cpu.json` and prints the median and range for each workload.

## Check the archived reports and regenerate the graphics

Run these checks at the documentation revision that recorded the samples. They need no network access. The regular CI check covers the standard runtime report.

```sh
python3 benchmarks/run.py --check
python3 benchmarks/run.py --check --output-dir benchmarks/extended
python3 benchmarks/build_times.py --check --output-dir benchmarks
python3 benchmarks/rust_cpu.py --check --output benchmarks/rust-cpu.json
```

[The chart generator](cards.py) uses the extended runtime report and the three-trial build report. It reads raw samples and checks the displayed measures against the corresponding report rows. With Inkscape 1.4, Python fontTools 4.61.1 and IBM Plex Mono 2.3 installed, point it to the folder containing `IBMPlexMono-Regular.ttf` and `IBMPlexMono-SemiBold.ttf`.

```sh
python3 benchmarks/cards.py --fonts /path/to/IBM-Plex-Mono
```

The generator writes editable SVGs with outlined type and 1800 × 2250 PNGs to `build/cards/`. To use newer Blacksmith AMD EPYC artifacts, pass their extracted directories with `--runtime` and `--builds`. Review the units, labels and rounding before replacing files in `assets/campaign/`.
