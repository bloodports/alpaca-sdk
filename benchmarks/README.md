# Offline comparison

[Measured results](RESULTS.md) · [All samples and host details](results.json) · [SDK commits](../docs/upstream.json)

The four runners process identical synthetic inputs. They do no HTTP, connect to no market feeds and never submit a request. The checked-in measurements describe local processing on a Blacksmith Linux x86-64 runner. They cannot predict execution quality, fill time, connection latency or performance in another environment.

## Typed stock dispatch

Two Blacksmith jobs measured the same commit (`a968c67`), toolchains and synthetic trade frames. The table shows median trades per second with the slowest and fastest process medians in parentheses. Each process contributed 25 timed batches of 1,024 trades per path.

| Processes per SDK | Blood typed | Blood generic | Go |
|---|---:|---:|---:|
| [5](https://github.com/bloodports/alpaca-sdk/actions/runs/52346983107) | 7.87M (7.46–8.33M) | 3.13M (3.06–3.19M) | 2.73M (2.56–4.14M) |
| [15](https://github.com/bloodports/alpaca-sdk/actions/runs/52347300253) | 8.24M (7.86–8.55M) | 3.22M (2.51–3.37M) | 4.30M (2.76–4.45M) |

The most consistent comparison is between Blood’s two paths in each process. The pooled typed rate was 2.52× the generic rate in the shorter run and 2.56× in the longer run. Go varied more between runs. Its higher median in the 15-process run puts Blood’s typed rate at 1.92× Go’s. Both jobs measure decoding and dispatch only. The new path applies to US stock trades. Quotes, control messages and other channels still use the general decoder.

See the [extended report](extended/RESULTS.md) and [extended samples](extended/results.json). To verify the archived measurements against their source, run `python3 benchmarks/run.py --check --output-dir benchmarks/extended` at this documentation commit. The regular CI check covers the five-process baseline.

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

Open [Actions → SDK benchmarks](https://github.com/bloodports/alpaca-sdk/actions/workflows/benchmark.yml), select **Run workflow**, pick a trusted branch and choose **5** (standard) or **15** (extended) fresh processes per SDK. The CLI equivalent is

```sh
gh workflow run benchmark.yml --repo bloodports/alpaca-sdk --ref main -f rounds=5
```

The manual job uses one `blacksmith-2vcpu-ubuntu-2404` runner. The organization must enable the [Blacksmith GitHub app](https://docs.blacksmith.sh/introduction/quickstart) for this repository. The job fetches the pinned compiler, runtimes, SDKs and dependencies before measuring. The timed workloads use only synthetic data. No Alpaca credentials are needed.

Read the **Summary** tab and download the `sdk-benchmarks-…` artifact within 30 days. It contains `RESULTS.md` and `results.json` with the commit, UTC timestamp, host, tool versions, checksums and all 2,125 or 6,375 timed batches. The workflow has read-only repository permissions and leaves the baseline alone. Push and PR checks validate the saved benchmark and compile the Blood harness. They never run the four-way timing suite.

Compare runs on the same runner class and check the CPU model. Each row reports the fastest and slowest process medians alongside the pooled rate. Wide ranges can make small differences inconclusive. Overall throughput includes every timed batch, so occasional stalls can lower it even when p50 stays flat. The runner can vary between jobs.

## Reproduce

Use Blood 0.0.25 with Clang 18.1.3 (Blacksmith) or Clang 19 (local), Python 3.12, Node 24 with npm, GNU time, Git and a writable scratch directory. Complete the SDK’s one-time `blood pkg fetch` first. Exact versions are in the result file. From the repository root run the following.

```sh
export ALPACA_REFS="$(mktemp -d)"
benchmarks/setup         # network required for tools and pinned references
benchmarks/run --rounds 5 --output-dir build/benchmark
python3 benchmarks/run.py --check --output-dir build/benchmark
```

Use `--rounds 15` for a longer run. To deliberately replace the checked-in baseline, run `benchmarks/run` without arguments. This updates the raw data, report and root README table. Use `python3 benchmarks/run.py --summary-only` to regenerate the tables from existing measurements.

The online step fetches the three commits into scratch. Python packages are pinned in `requirements.txt`, the TypeScript checkout supplies its npm lock, and the Go checkout supplies go.mod and go.sum. The source build of alpaca-py uses a dynamic version, so the commit is the identifier. The Go toolchain archive is checksum-verified. The offline build uses a Go overlay to expose the SDK's private message dispatcher to the harness without changing the reference checkout. Only the comparison workflow needs all four runtimes.

## Method

* Five fresh processes per SDK by default, or 15 for extended runs, rotating their order. Each workload discards five warm-up batches and measures 25 more. Each summary pools 125 or 375 samples per SDK and workload. p50 is the median, p95 uses nearest rank. Median items/s divides batch size by p50 seconds. All four runners use monotonic nanosecond clocks and the same order for shared workloads. Blood runs the additional typed stream workload last.
* One logical CPU via Linux affinity. Go and OpenBLAS each use one worker. Blood uses `blood build measure.main --release --frozen`, Go uses `go build`, TypeScript uses the official tsup build, and CPython runs the installed wheel. Fixture reads, result output and startup are outside the timed loops.
* Startup measures spawning through exiting an otherwise empty runner with its imports. This includes interpreter and module initialization. No filesystem caches were flushed. GNU time reports peak resident memory for the entire workload process in KiB. The summary uses the median across the process measurements, including runtime and fixtures. Memory is not allocated bytes per operation.
* Outside the timed loops each SDK also decodes the first SYN candle and trade. The controller checks their timestamps, opening price, high, low, close, volume, trade count, VWAP, price, size, symbol, ID, exchange, conditions and tape against the fixture values. It accepts different UTC and decimal spellings. It checks every measured count and ID sum. It compares the seven common limit-order fields, normalizing quantities and prices with decimal arithmetic. Raw outputs retain different key orders, omitted fields, numeric representations and Go's additional null/default fields.

| Batch | Work in one sample |
|---|---|
| json | Decode the first 256-bar page eight times and count rows for four symbols. |
| request | Construct and serialize 256 equivalent day limit orders with a stable client ID. No transmission. |
| pages | Decode 64 successive 256-bar responses, validate each next token including the terminal null, and count 16,384 bars. No HTTP or page accumulation. |
| stream | Decode 16 copies of a MessagePack batch of 64 trades with timestamp extensions, dispatch trades by type and sum the IDs. Blood uses its original generic event decoder. |
| typed_stream | Repeat the same workload in Blood with `decode_stock_frame`. The other three SDKs already dispatch mapped trades in `stream`. |

Each Blood process measures both stream paths. Before timing, the harness compares all modeled fields and symbols for all 64 trades between the two paths. The typed path reads US equity trades into the same owned `StockTrade` records returned by `Event.message`. It avoids building a JSON object for each ordinary trade. Both paths format timestamps as RFC 3339 and preserve numeric text. The timed loops exclude session login, replay detection and socket I/O.

`fixtures.py` materializes the checked-in first page and frame and the larger ignored NDJSON file. Their SHA-256 values are recorded. The raw file also records a digest of the SDK and Blood runner sources, workspace and lockfile. `python3 benchmarks/run.py --check` rechecks all recorded projections, run counts, fixture digests and summaries offline. It flags an older source digest without altering the recorded measurements. Blood uses the generated StockBarsResp, exact numbers, the validated order builder and both stream decoders. Python uses BarSet, LimitOrderRequest and DataStream._cast. TypeScript uses StockBarsRespFromJSON, orders.buildLimitOrder plus CreateOrderRequestToJSON, and mapTrade with its MessagePack dependency. Go uses encoding/json with marketdata.Bar, PlaceOrderRequest with decimal values and the SDK's own stream decoder and callback.

SDKs do different amounts of validation, allocation, date conversion and numerical coercion. Python and JavaScript use their SDKs' normal numeric paths here. The fixtures intentionally use ordinary values for cross-language agreement. Separate Blood tests cover exact numbers and IDs above JavaScript's safe integer limit. These comparisons do not establish general SDK parity.
