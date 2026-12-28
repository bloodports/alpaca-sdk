# Offline comparison

[Measured results](RESULTS.md) · [All samples and host details](results.json) · [SDK commits](../docs/upstream.json)

The four runners process identical synthetic inputs. They do no HTTP, connect to no market feeds and never submit a request. The measurements describe local processing on a shared Linux x86-64 Cloud machine. They cannot predict execution quality, fill time, connection latency or performance in another environment.

## Reproduce

Use Blood 0.0.25 with Clang 19, Python 3.12, Node 24 with npm, GNU time, Git and a writable scratch directory. Complete the SDK’s one-time `blood pkg fetch` first. Exact versions are in the result file. From the repository root run the following.

```sh
export ALPACA_REFS="$(mktemp -d)"
benchmarks/setup         # network required for tools and pinned references
benchmarks/run           # local data only, rewrites results.json and RESULTS.md
python3 benchmarks/run.py --summary-only
```

The online step fetches the three commits into scratch. Python packages are pinned in `requirements.txt`, the TypeScript checkout supplies its npm lock, and the Go checkout supplies go.mod and go.sum. The source build of alpaca-py uses a dynamic version, so the commit is the identifier. The Go toolchain archive is checksum-verified. The offline build uses a Go overlay to expose the SDK's private message dispatcher to the harness without changing the reference checkout. Normal SDK users and CI do not need any comparison runners.

## Method

* Five fresh processes per SDK, rotating their order. Each workload discards five warm-up batches and measures 25 more. Each summary pools 125 samples. p50 is the median, p95 uses nearest rank. Items/s divides batch size by p50 seconds. All four runners use monotonic nanosecond clocks and the same workload order.
* One logical CPU via Linux affinity. Go and OpenBLAS each use one worker. Blood uses `blood build measure.main --release --frozen`, Go uses `go build`, TypeScript uses the official tsup build, and CPython runs the installed wheel. Fixture reads, result output and startup are outside the timed loops.
* Startup measures spawning through exiting an otherwise empty runner with its imports. This includes interpreter and module initialization. No filesystem caches were flushed. GNU time reports peak resident memory for the entire workload process in KiB. The summary uses the median of the five process measurements, including runtime and fixtures. Memory is not allocated bytes per operation.
* Outside the timed loops each SDK also decodes the first SYN candle and trade. The controller checks their timestamps, opening price, high, low, close, volume, trade count, VWAP, price, size, symbol, ID, exchange, conditions and tape against the fixture values. It accepts different UTC and decimal spellings. It checks every measured count and ID sum. It compares the seven common limit-order fields, normalizing quantities and prices with decimal arithmetic. Raw outputs retain different key orders, omitted fields, numeric representations and Go's additional null/default fields.

| Batch | Work in one sample |
|---|---|
| json | Decode the first 256-bar page eight times and count rows for four symbols. |
| request | Construct and serialize 256 equivalent day limit orders with a stable client ID. No transmission. |
| pages | Decode 64 successive 256-bar responses, validate each next token including the terminal null, and count 16,384 bars. No HTTP or page accumulation. |
| stream | Decode 16 copies of a MessagePack batch of 64 trades with timestamp extensions, dispatch trades by type and sum the IDs. |

`fixtures.py` materializes the checked-in first page and frame and the larger ignored NDJSON file. Their SHA-256 values are recorded. The raw file also records a digest of the SDK and Blood runner sources, workspace and lockfile. `python3 benchmarks/run.py --check` rechecks all recorded projections, run counts, fixture digests and summaries offline. It flags an older source digest without altering the recorded measurements. Blood uses the generated StockBarsResp, exact numbers, the validated order builder and normalized stream events. Python uses BarSet, LimitOrderRequest and DataStream._cast. TypeScript uses StockBarsRespFromJSON, orders.buildLimitOrder plus CreateOrderRequestToJSON, and mapTrade with its MessagePack dependency. Go uses encoding/json with marketdata.Bar, PlaceOrderRequest with decimal values and the SDK's own stream decoder and callback.

SDKs do different amounts of validation, allocation, date conversion and numerical coercion. Python and JavaScript use their SDKs' normal numeric paths here. The fixtures intentionally use ordinary values for cross-language agreement. Separate Blood tests cover exact numbers and IDs above JavaScript's safe integer limit. These comparisons do not establish general SDK parity.
