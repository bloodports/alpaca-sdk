# Offline comparison

[Measured results](RESULTS.md) · [All samples and host details](results.json) · [Historical SDK commits](https://github.com/bloodports/alpaca-sdk/blob/v0.1.0/docs/upstream.json) · [Current comparison pins](../docs/upstream.json)

Five SDKs process identical synthetic inputs on Linux x86-64. No HTTP, feed connections or order submissions occur during measurement. These numbers describe specific SDKs, adapters and compiler profiles. Live execution quality and network latency are outside the comparison.

* [Standard run](https://github.com/bloodports/alpaca-sdk/actions/runs/52377058500) · `80a30cf` · [5 processes per SDK](RESULTS.md) · [Raw samples](results.json) · [Native builds](BUILDS.md) · [Build samples](builds.json)
* [Extended run](https://github.com/bloodports/alpaca-sdk/actions/runs/52377058500) · `80a30cf` · [15 processes per SDK](extended/RESULTS.md) · [Raw samples](extended/results.json) · [Throughput graphic](../assets/campaign/alpaca-benchmarks.png) · [Memory and startup graphic](../assets/campaign/alpaca-memory-startup.png)

## Blood 0.0.26 refresh

The table compares the [previous snapshot](https://github.com/bloodports/alpaca-sdk/tree/aacff79/benchmarks) and this run. Runtime values use 15 processes per SDK. Build values use three trials. Fixture hashes match. The snapshots came from different jobs and include the first-party package updates, so a change cannot be attributed to the compiler alone. For example, the unchanged Go and Rust clean builds also fell from 13.98 to 9.79 seconds and 28.67 to 20.47 seconds respectively.

| Blood workload | 0.0.25 | 0.0.26 | Change |
|---|---:|---:|---:|
| JSON bars/s | 4,063,847 | 5,115,997 | +25.9% |
| Orders serialized/s | 6,367,367 | 7,816,317 | +22.8% |
| Paginated bars/s | 4,049,405 | 5,039,117 | +24.4% |
| Typed trades/s | 6,978,091 | 7,881,531 | +12.9% |
| Generic trades/s | 2,749,289 | 3,175,430 | +15.5% |
| Startup (ms) | 0.552 | 0.498 | -9.8% |
| Peak RSS (MiB) | 5.88 | 5.88 | +0.0% |
| Clean build (s) | 5.10 | 1.55 | -69.6% |
| Unchanged (ms) | 38.2 | 27.6 | -27.6% |
| One-line edit (ms) | 261.9 | 189.0 | -27.8% |
| Cache + output (MiB) | 99.31 | 58.00 | -41.6% |

## Typed stock dispatch

Both sample sizes ran sequentially on one Blacksmith runner with the same binaries and inputs. Each process contributed 25 timed batches of 1,024 trades per path. Values are pooled median rates in millions of trades per second. Parentheses show the slowest and fastest process medians.

| Trade decoder | 5 processes | 15 processes |
|---|---:|---:|
| Blood typed | 7.73 (7.38–8.03) | 7.88 (7.58–8.28) |
| Blood generic | 3.12 (2.98–3.24) | 3.18 (2.97–3.40) |
| Go | 3.74 (2.57–3.99) | 3.97 (2.54–4.10) |
| Rust | 1.42 (1.37–1.45) | 1.46 (1.41–1.51) |
| TypeScript | 1.19 (1.17–1.24) | 1.25 (0.89–1.30) |
| Python | 0.30 (0.29–0.31) | 0.31 (0.30–0.31) |

Each Blood process runs both decoders. In the extended run, the typed path processed 2.48 times as many trades per second as the generic path. This comparison applies to US stock trades. Quotes, control messages and other channels still use the general decoder. Treat small differences between runs cautiously, especially when process ranges overlap.

## Native development builds

[Build report](BUILDS.md) · [Raw trials](builds.json) · [Build graphic](../assets/campaign/alpaca-builds.png)

The graphic shows medians. These ranges span all three trials. The Blood and Go edit times overlap.

| SDK | Clean (s) | Unchanged (ms) | One-line edit (ms) |
|---|---:|---:|---:|
| Blood | 1.49–2.22 | 26–34 | 186–325 |
| Go | 9.74–11.10 | 40–44 | 259–315 |
| Rust | 19.77–21.94 | 50–92 | 348–679 |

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

Open [Actions → SDK benchmarks](https://github.com/bloodports/alpaca-sdk/actions/workflows/benchmark.yml), select **Run workflow**, pick a trusted branch and choose **5** (standard) or **15** (extended) fresh processes per SDK. Choose **both** to run the two suites in sequence on one runner using the same binaries. Enable **Include three isolated build trials per native SDK** to measure development builds as well. The CLI equivalent with builds enabled is

```sh
gh workflow run benchmark.yml --repo bloodports/alpaca-sdk --ref main -f rounds=both -f builds=true
```

The manual job uses one `blacksmith-2vcpu-ubuntu-2404` runner. The organization must enable the [Blacksmith GitHub app](https://docs.blacksmith.sh/introduction/quickstart) for this repository. The job fetches the pinned compiler, runtimes, SDKs and dependencies before measuring. The timed workloads use only synthetic data. No Alpaca credentials are needed.

Read the **Summary** tab and download the `sdk-benchmarks-…` artifact within 30 days. It contains `RESULTS.md` and `results.json` with the commit, UTC timestamp, host, tool versions, checksums and all 2,625 or 7,875 timed batches. With `both`, the longer run is stored under `extended/`. The optional build step adds `BUILDS.md` and `builds.json`. The workflow has read-only repository permissions and leaves the baseline alone. Push and PR checks validate the saved benchmark and compile the Blood harness. They never run the timing suite.

Compare runs on the same runner class and check the CPU model. Each row reports the fastest and slowest process medians alongside the pooled rate. Wide ranges can make small differences inconclusive. Overall throughput includes every timed batch, so occasional stalls can lower it even when p50 stays flat. The runner can vary between jobs.

## Reproduce

Use a fresh scratch directory when reference pins change. The historical Blacksmith reports above use Blood 0.0.26 and the SDK revisions recorded in their raw files.

For this checkout use Blood 0.0.29 with Clang 18.1.3 (Blacksmith) or Clang 19 (local), Python 3.12, Node 24 with npm, rustup, pkg-config, OpenSSL development headers, GNU time and du, Git and a writable scratch directory. Complete the SDK’s one-time `blood pkg fetch` first. Exact versions are in the result file. From the repository root run the following.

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

The Blacksmith graphics retain each toolchain’s defaults. [Blood 0.0.26 targets x86-64-v3](https://github.com/anomalyco/blood/blob/v0.0.26/docs/blood-defaults.md#cpu) on Linux x86-64, including AVX2. Rust 1.94.0 uses the x86-64 baseline with SSE2. Libraries can select faster instructions at runtime.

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
