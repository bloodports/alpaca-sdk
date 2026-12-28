<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
    <img src="./assets/header-light.svg" width="400" alt="alpaca sdk">
  </picture>
</p>

# Alpaca for Blood

A native [Blood](https://github.com/anomalyco/blood) SDK for Alpaca Trading, Market Data and Broker. Build requests locally, use typed wire records, page through historical data and consume WebSocket or SSE events. The SDK has no foreign-language runtime dependency.

**Experimental · private · unreleased.** Blood 0.0.26 is pre-alpha. Its TLS and cryptography are unaudited. This package has been tested offline only. Do not use it in production or with real funds. This independent [bloodports](https://bloodports.org) project has no affiliation with or endorsement from Alpaca or the Blood language project.

[Operation index](docs/operations.md) · [Coverage and limitations](docs/COVERAGE.md) · [Examples](examples/) · [Benchmarks](benchmarks/README.md) · [Security](SECURITY.md) · [Artwork](assets/README.md)

## Install

Use a local checkout while the project is private. The review branch is not published to a registry. You need Clang 16 or later, Git, curl and the pinned compiler. Python 3.11+ is used for maintenance and CI only.

```sh
# From this checkout, install the official checksum-pinned compiler and std-store.
scripts/install-blood
export PATH="$HOME/.local/blood-0.0.26:$PATH"
blood pkg fetch
blood run demo.main --frozen
```

For a separate app, run `scripts/new-consumer "$HOME/my-alpaca-app"` from this checkout. It creates a **new** directory containing the SDK, the example app, the pinned workspace and lockfile, and notices. In that directory run `blood run demo.main --frozen`. Replace the files under `app/` with your own. For an existing workspace, copy `sdk/` as a member and merge the dependency and transitive grants shown in [the example manifest](examples/package.blood) and [workspace](workspace.blood). Keep the package at Blood 0.0.26 and lock dependencies before building.

### First trade lookup, entirely offline

Use this as `app/main.blood`. The stub answers locally. No credentials, account or open market are needed.

```blood
namespace demo

pub fn main() fails { alpaca.core.Error } {
    provide { http.Client.Stub(.empty()), alpaca.auth.Keys("mock", "only"), alpaca.transport.Offline } {
        http.ClientStubCtrl.on_get("/v2/stocks/SYN/trades/latest", 200,
            r#"{"trade":{"i":9007199254740993,"p":123.4500}}"#)
        let trade = alpaca.Client.data().latest_trade("SYN")?
        assert trade.i == .Some(9007199254740993)
        assert trade.p is .Some(price) && price.text == "123.4500"
    }
}
```

Blood resolves public definitions by namespace. The numeric price stays a JSON number with its original digits. Monetary strings, fractional quantities, 64-bit trade IDs, nanosecond timestamps and opaque tokens need no conversion to binary floating point.

## API surface

| Family | Operations | Includes |
|---|---:|---|
| Trading | 58 | Accounts, assets, orders, replacements, cancellations, positions, options, watchlists, portfolio history, clocks and calendars |
| Market Data | 64 | Historical and latest equities, crypto, options, international equities, fixed income, indices, event contracts, snapshots, news and corporate actions |
| Broker | 165 | Onboarding, documents, funding, transfers, journals, activities, trading, rebalancing, reporting and events |

The [pinned specifications](docs/upstream.json) define **287 operations**, including 15 SSE routes. Each has a builder and an offline contract test. Broker documents expose their documented redirect. Opt-in `Document.download` requires a trusted HTTPS host and does not forward Broker credentials. The SDK exposes **606 generated records**, **51 endpoint-aware pagers** and **20 WebSocket feed variants**. These counts describe wire coverage. Some fields remain open JSON, and the SDK does not validate every server-side business rule. See the [operation matrix](docs/coverage.json) and [capability matrix](docs/capabilities.json).

* Start with [historical data and latest trades](examples/market_data.blood), [offline order and Broker construction](examples/requests.blood), [WebSocket replay](examples/stream.blood), or [Broker SSE delivery](examples/events.blood).
* `alpaca.Client.paper()`, `.data()` and `.broker_sandbox()` select common hosts. The default client is paper. Explicit `environment` choices are `.Paper`, `.Live`, `.Data`, `.DataSandbox`, `.BrokerSandbox` and `.BrokerLive`. A mismatched family fails before credentials are attached. Paper Trading uses the regular data host for quotes. Data sandbox is for Broker sandbox.
* The [client methods](sdk/convenience.blood) include asset and position lookups, order lifecycle, historical and latest data, snapshots, option chains and news. Use `alpaca.Client.broker_sandbox().for_account(id)?` to [scope Broker calls](sdk/managed.blood) to an account without storing its credentials. `open_orders()?` returns the first response. For Trading order history, use `alpaca.trading.wire.GetAllOrders {}.pages(maximum)?`. See the [offline client tests](sdk/client_tests.blood).
* All builders in `alpaca.trading.wire`, `alpaca.market_data.wire` and `alpaca.broker.wire` expose `request()?` for inspection before I/O. For HTTP, use `execute(client)?` or `client.send(request)?` to keep status, bytes, headers, rate limits and request ID. For supported lists, call `pages(maximum)?` and pull one response at a time with `next(client)?`.
* Use `typed_pages(maximum)?` on `alpaca.market_data.Bars`. It returns one typed symbol map per call for US and international stocks, crypto, options, indices or event contracts. The cursor advances only after decoding succeeds. International stocks and event contracts require a start date.
* For high-level orders, `alpaca.trading.Order` separates quantity from notional and represents limit, stop and trailing prices as strings. `with_exit` builds brackets and OTO, `Oco` builds paired exits, and `Spread` supports two to four unique option legs. `OptionOrder` includes stop and stop-limit orders. `EventOrder` is paper-only and checks the price range and GTD expiry. Broker helpers cover IPO indications, fixed-income par quantities, and per-contract commissions. [More examples](sdk/advanced_tests.blood) include exact price comparisons and asset-specific checks.

## Authentication, transport and errors

Inject `alpaca.auth.Keys` for APCA headers, `Basic` for Broker credentials or `Bearer` for an existing access token. The optional `alpaca.auth.exchange` supports client-secret POST and a caller-signed JWT assertion for Broker and Market Data. Reuse the returned token until near expiry. The SDK does not store keys or sign JWTs. Keep credentials in server-side services. Never log prepared requests, stream login frames, signed URLs or raw account data.

The offline pair is `http.Client.Stub` with `alpaca.transport.Offline`. For experimental native HTTP, the corresponding host layers are `http.Client.Host` and `alpaca.transport.System`. Callers may supply their own HTTP, authentication and timing layers. Keep verification enabled and disable provider-level automatic redirects and retries. [Security guidance](SECURITY.md) explains the trust boundary.

Calls fail with `alpaca.core.Error`. A `.Remote` failure carries status, optional numeric code, request ID and rate metadata, without echoing the body. Cancellation, timeout, malformed data and wrong environments are distinct failures. The default is two retries on transient **GET** failures with exponential delay, jitter and server hints. A mutation is attempted once. If its outcome is ambiguous, reconcile by client order ID before taking further action.

## Streaming

`alpaca.streaming.Session` tracks desired subscriptions through login, unsubscribe and reconnect. Use `Session.change` for data channels and `listen` for Trading updates. Options force MessagePack. Other feeds accept JSON or MessagePack. `Event.message(feed)` projects known payloads onto typed models. US equity projections include corrections, cancellations, trading status, price bands and imbalances. Unknown payloads remain accessible. The synchronous sink can stop delivery, and oversized batches fail with `.Backpressure`. Sink errors return to the caller without automatic replay. SSE reconnects honor server retry intervals and transient HTTP rate limits.

For US stock feeds, [`decode_stock_frame(encoding, bytes, capacity)`](examples/stream.blood) returns trades with their symbols in wire order. MessagePack trades decode directly into `StockTrade`. Other events, including corrections and cancels, keep their original payloads in `.Other`. To inspect unmodeled trade fields, use `decode_frame`.

With your own socket driver, call `Session.receive_stocks(bytes)?` and send any returned `reply`. It shares authentication, subscription state and replay detection with `Session.receive`. The built-in `Session.run` continues to use the generic `Sink`.

Use `Credentials` for a WebSocket login frame. Market Data also accepts `UpgradeHeaders` with an HTTP credential provider. It sends authentication only in the opening handshake. Use `Replay` or `Chunks` for fixtures. The experimental `NativeSocket` and `NativeEvents` layers use Blood's WebSocket and HTTP streaming transports. For SSE, call the builder’s `events()?` and use its `decode_event(item)?` inside a sink. `Events.checkpoint()` reports the last cursor after successful delivery. Bounded time queries preserve both endpoints on reconnect. Reconnects cannot guarantee complete history or exactly-once delivery. See [protocol examples and tests](sdk/streaming/stream_tests.blood) and [native wiring](sdk/streaming/adapters_tests.blood).

## Verify

```sh
scripts/ci
blood test --release --frozen
```

After the one-time dependency fetch, the gate runs offline. It checks generated output and whitespace, verifies the lock, runs Blood check and lint, builds the demo and benchmark, runs the demo and executes native tests. Blood 0.0.26 has no source formatter. [Blood CI](https://github.com/bloodports/alpaca-sdk/actions/workflows/ci.yml) runs on Blacksmith Linux x86-64 for pushes and PRs. Manual dispatch can add Linux arm64 and macOS arm64. The recorded local verification covers Linux x86-64.

## Offline performance

To measure a branch, open [SDK benchmarks](https://github.com/bloodports/alpaca-sdk/actions/workflows/benchmark.yml) and select **Run workflow**. Choose 5 or 15 processes per SDK, or select **both** to run both sizes on one runner. Optionally include three isolated development build trials per native SDK. The Blacksmith job reports latency, throughput, variation across processes, startup and peak memory. Download the raw JSON and Markdown report from the run. The checked-in comparison below stays unchanged.

The [offline benchmark](benchmarks/README.md) compares Blood to the official Python, TypeScript and Go SDKs and the community Rust SDK `apca` 0.31.0 on identical synthetic inputs. The table reports median throughput from [Blacksmith run 52377058500](https://github.com/bloodports/alpaca-sdk/actions/runs/52377058500) on one logical AMD EPYC CPU. Each SDK ran in five fresh processes with 125 measured batches per workload. The trade comparison uses Blood’s typed US stock decoder. The last row shows the same frames decoded into generic events.

<!-- benchmark-table -->
| Workload | Blood | alpaca-py | TypeScript | Go | Rust |
|---|---:|---:|---:|---:|---:|
| JSON bars/s | 4,984,363 | 324,415 | 3,298,326 | 1,145,425 | 351,558 |
| Orders serialized/s | 7,521,890 | 103,599 | 3,172,557 | 1,242,061 | 301,630 |
| Paginated bars/s | 4,970,911 | 334,091 | 3,345,259 | 943,116 | 347,100 |
| MessagePack trades/s | 7,726,552 | 303,829 | 1,194,593 | 3,742,471 | 1,419,008 |
| MessagePack trades/s (generic Blood events) | 3,122,151 | — | — | — | — |
<!-- /benchmark-table -->

The [15-process run](benchmarks/extended/RESULTS.md) measured 7.88 million trades/s for typed Blood events, 3.97 million for Go and 1.46 million for Rust. Blood recorded 5.88 MiB median peak RSS and 0.498 ms median startup. [Compare with Blood 0.0.25](benchmarks/README.md#blood-0026-refresh) · [Compare process ranges](benchmarks/README.md#typed-stock-dispatch) · [Throughput graphic](assets/campaign/alpaca-benchmarks.png) · [Memory and startup graphic](assets/campaign/alpaca-memory-startup.png)

[Development builds](benchmarks/README.md#native-development-builds) measure clean builds, unchanged rebuilds and a one-line edit with dependencies already downloaded. Blood took a median of 1.55 s clean, 28 ms unchanged and 189 ms after the edit, with 58.00 MiB of cache and output. The [build report](benchmarks/BUILDS.md) and [graphic](assets/campaign/alpaca-builds.png) compare Blood, Go and Rust on two logical CPUs and include cache and output sizes.

These runners differ in validation, representations and allocation. Network conditions and order execution are outside the measurement. [Batch p50/p95, startup and memory](benchmarks/RESULTS.md) · [Raw samples](benchmarks/results.json)

## Project

[MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Third-party notices](THIRD_PARTY_NOTICES)

The official OpenAPI documents and current [Alpaca documentation](https://docs.alpaca.markets/) govern wire behavior. [alpaca-py](https://github.com/alpacahq/alpaca-py) was the primary behavioral reference. The official TypeScript, Go, Java and C# clients informed client design, transport, generated APIs and gap checks. The [artwork guide](assets/README.md) includes the warrior emblem, logos for both themes, [social preview](assets/social-preview.png) and [square graphic](assets/campaign/alpaca-sdk-1080x1080.png).
