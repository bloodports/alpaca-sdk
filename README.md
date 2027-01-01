<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
    <img src="./assets/header-light.svg" width="400" alt="alpaca sdk">
  </picture>
</p>

# Alpaca for Blood

A native [Blood](https://github.com/anomalyco/blood) SDK for Alpaca Trading, Market Data and Broker. Build requests locally, use typed wire records, page through historical data and consume WebSocket or SSE events. The SDK has no foreign-language runtime dependency.

**Experimental · SDK v0.1.2 in development · Blood 0.0.30** · [Unreleased changes](CHANGELOG.md#unreleased) · [Published v0.1.1](https://github.com/bloodports/alpaca-sdk/releases/tag/v0.1.1)

Use the SDK for offline development and evaluation. Blood is pre-alpha and its TLS and cryptography are unaudited. Testing uses synthetic data only. **Do not use this SDK in production, with real funds or with sensitive customer data.**

This independent [bloodports](https://bloodports.org) project has no affiliation with or endorsement from Alpaca or the Blood language project.

[Operation index](docs/operations.md) · [Coverage and limitations](docs/COVERAGE.md) · [Examples](examples/) · [Benchmarks](benchmarks/README.md) · [Security](SECURITY.md) · [Artwork](assets/README.md)

## Install

Use Blood **0.0.30**, Git and curl. Linux x86-64 requires Clang 16 or later. On arm64 use Clang 18+ or Apple Clang 17+. The installer verifies the official compiler archive on Linux x86-64 (AVX2), Linux arm64 and macOS arm64. Python 3.11+ is needed only for maintenance and CI.

### Try the offline demo

These commands use the v0.1.2 development branch. For the published package on Blood 0.0.29, see the [v0.1.1 installation instructions](https://github.com/bloodports/alpaca-sdk/tree/v0.1.1#install).

```sh
git clone --branch release/0.1.2 --depth 1 https://github.com/bloodports/alpaca-sdk.git
cd alpaca-sdk
scripts/install-blood
export PATH="$HOME/.local/blood-0.0.30:$PATH"
blood pkg fetch
blood run demo.main --frozen
```

Installation downloads the compiler and the locked packages. The demo itself runs offline and prints `Verified synthetic market data, request builders and stream replay.`

### Use the SDK in your application

From a checkout, run `scripts/new-consumer "$HOME/my-alpaca-app"` to create a new directory with the SDK, example app, workspace, lockfile and notices. Run `blood run demo.main --frozen` there. Replace `app/main.blood` with the example below to try a single lookup.

To use the Git dependency with Blood 0.0.30, save this standalone `package.blood` in a new directory. Blood fetches the `alpaca` package from the repository’s `sdk` directory. The demo also declares `http` directly because it uses the HTTP stub.

```blood
Package {
    name: "demo"
    toolchain: "0.0.30"
    deps: [
        Dep {
            name: "alpaca"
            source: .Git {
                url: "https://github.com/bloodports/alpaca-sdk.git"
                branch: "release/0.1.2"
                path: "sdk"
            }
            caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler]
        }
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    ]
    grants: [
        Grant { via: ["alpaca", "http.tls"], source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
        Grant { via: ["http", "schedule"], source: .Blood, caps: [.Clock] }
        Grant { via: ["http", "tls"], source: .Blood, caps: [.Fs] }
        Grant { via: ["http", "tls.io"], source: .Blood, caps: [.Fs, .Net] }
    ]
}
```

In an existing workspace, put the toolchain pin and grants in `workspace.blood`. Merge grants by target. See the [Blood package guide](https://github.com/anomalyco/blood/blob/v0.0.30/docs/guide/packages.md).

### First trade lookup, entirely offline

Save this as `main.blood` next to the standalone manifest. The stub supplies one synthetic trade with a 64-bit ID and a price with trailing zeros.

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

For the standalone Git dependency, run the following from the new directory. Commit the resulting `package.lock` to pin the resolved revisions. The program finishes silently when both assertions pass.

```sh
blood pkg lock
blood pkg fetch
blood run demo.main --frozen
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

The offline pair is `http.Client.Stub` with `alpaca.transport.Offline`. For experimental native HTTP, provide `http.Client.Live`, `alpaca.transport.System` and a `tls.Tls` implementation on Blood 0.0.30. Callers may supply their own HTTP, authentication and timing layers. Keep verification enabled and disable provider-level automatic redirects and retries. [Security guidance](SECURITY.md) explains the trust boundary.

Calls fail with `alpaca.core.Error`. A `.Remote` failure carries status, optional numeric code, request ID and rate metadata, without echoing the body. Cancellation, timeout, malformed data and wrong environments are distinct failures. The default is two retries on transient **GET** failures with exponential delay, jitter and server hints. A mutation is attempted once. If an order submission has an ambiguous outcome, keep its original client order ID. Call `client.reconcile_order(id)?` for Trading or `account.reconcile_order(id)?` for a managed Broker account. Each makes one GET with no retries, checks the returned ID and requires a status. A 404 leaves the outcome unresolved. Never use it as a signal to resubmit.

## Streaming

`alpaca.streaming.Session` tracks desired subscriptions through login, unsubscribe and reconnect. Use `Session.change` for data channels and `listen` for Trading updates. Options force MessagePack. Other feeds accept JSON or MessagePack. `Event.message(feed)` projects known payloads onto typed models. US equity projections include corrections, cancellations, trading status, price bands and imbalances. Unknown payloads remain accessible. The synchronous sink can stop delivery, and oversized batches fail with `.Backpressure`. Sink errors return to the caller without automatic replay. SSE reconnects honor server retry intervals and transient HTTP rate limits.

For US stock feeds, [`decode_stock_frame(encoding, bytes, capacity)`](examples/stream.blood) returns trades with their symbols in wire order. MessagePack trades decode directly into `StockTrade`. Other events, including corrections and cancels, keep their original payloads in `.Other`. To inspect unmodeled trade fields, use `decode_frame`.

With your own socket driver, call `Session.receive_stocks(bytes)?` and send any returned `reply`. It shares authentication, subscription state and replay detection with `Session.receive`. The built-in `Session.run` continues to use the generic `Sink`.

Use `Credentials` for a WebSocket login frame. Market Data also accepts `UpgradeHeaders` with an HTTP credential provider. It sends authentication only in the opening handshake. Use `Replay` or `Chunks` for fixtures. The experimental `NativeSocket` and `NativeEvents` layers use Blood's WebSocket and HTTP streaming transports. For SSE, call the builder’s `events()?` and use its `decode_event(item)?` inside a sink. `Events.checkpoint()` reports the last cursor after successful delivery. Bounded time queries preserve both endpoints on reconnect. On a slow-reader warning, the stream stops before the next record and attempts bounded replay. Without a starting point or remaining retries, it reports `.Backpressure`. Reconnects cannot guarantee complete history or exactly-once delivery. See [protocol examples and tests](sdk/streaming/stream_tests.blood) and [native wiring](sdk/streaming/adapters_tests.blood).

### Recover an order after a disconnect

The [offline example](examples/recovery.blood) simulates an order filling between two connections. Add `alpaca.streaming.ReconcileOrder(client, id)` alongside your `Sink` and implement `alpaca.streaming.OrderRecovery`. Use the same account and environment for HTTP and the Trading socket.

On a healthy stream there is no lookup. After a gap the wrapper waits for a fresh `trade_updates` confirmation, then makes one GET. The `recovered` callback receives the snapshot or lookup error separately from real stream events. Return `true` to keep listening or `false` to finish. The snapshot cannot reconstruct missed executions. The SDK never submits or replaces an order during recovery.

The native driver allows ten seconds for confirmation. If Alpaca omits the requested stream from its reply, the SDK returns `.SubscriptionRejected`. Manual drivers can check `Event.trade_subscription` for a resumed subscription and choose when to reconcile. See [recovery behavior and limits](docs/COVERAGE.md#order-recovery).

## Verify

Run these checks from the SDK checkout after fetching its dependencies.

```sh
scripts/ci
blood test --release --frozen
```

After the one-time dependency fetch, the gate runs offline. It checks generated output and whitespace, verifies the lock, runs Blood check and lint, builds the demo and benchmark, runs the demo and executes native tests. Blood 0.0.30 has no source formatter. [Blood CI](https://github.com/bloodports/alpaca-sdk/actions/workflows/ci.yml) runs on Blacksmith Linux x86-64 for pushes and PRs. Manual dispatch can add Linux arm64 and macOS arm64. The recorded local verification covers Linux x86-64.

## Offline performance

[Blacksmith run 53135241545](https://github.com/bloodports/alpaca-sdk/actions/runs/53135241545) measured the [v0.1.2 candidate at `117390c`](https://github.com/bloodports/alpaca-sdk/commit/117390c10401d505f67b764db24acabe96d2a0c5) with Blood 0.0.30 on Linux x86-64. The official Python, TypeScript and Go SDKs and the community Rust SDK `apca` 0.31.0 processed the same synthetic inputs. Runtime tests used one logical AMD EPYC CPU. They exclude network and order execution time.

The **15-process comparison** measured **9.29 million orders built and serialized per second** and **8.29 million typed MessagePack trades decoded per second** in Blood. Those medians were 2.8% and 5.2% below v0.1.1 in separate jobs. The process ranges overlapped for all five Blood workloads. Median peak RSS held at 5.75 MiB and median startup was 0.436 ms.

[Extended results](benchmarks/extended/RESULTS.md) · [Changes and variability](benchmarks/README.md#release-comparison) · [Throughput graphic](assets/campaign/alpaca-benchmarks.png) · [Memory and startup graphic](assets/campaign/alpaca-memory-startup.png)

The **five-process comparison** below used the same binaries and fixtures, with 125 timed batches per workload. The first MessagePack row compares typed trade dispatch. The last row measures Blood’s general event decoder.

<!-- benchmark-table -->
| Workload | Blood | alpaca-py | TypeScript | Go | Rust |
|---|---:|---:|---:|---:|---:|
| JSON bars/s | 5,032,287 | 346,516 | 3,652,773 | 1,292,647 | 365,662 |
| Orders serialized/s | 9,234,543 | 113,780 | 3,421,088 | 1,462,966 | 325,189 |
| Paginated bars/s | 5,014,144 | 350,006 | 3,769,697 | 1,083,918 | 366,084 |
| MessagePack trades/s | 8,105,306 | 322,778 | 1,305,327 | 4,272,024 | 1,520,413 |
| MessagePack trades/s (generic Blood events) | 3,259,506 | — | — | — | — |
<!-- /benchmark-table -->

[Development builds](benchmarks/README.md#native-development-builds) used two logical CPUs with dependencies already downloaded. Across three trials Blood took a median of 1.43 s for a clean build, 26 ms for an unchanged rebuild and 160 ms after a one-line edit. The cache and executable occupied 58.10 MiB. [Build report](benchmarks/BUILDS.md) · [Build graphic](assets/campaign/alpaca-builds.png)

The SDKs differ in validation, representations and allocation. See the [method](benchmarks/README.md#method), [batch p50 and p95](benchmarks/RESULTS.md) and [raw samples](benchmarks/results.json). To [repeat the comparison on Blacksmith](benchmarks/README.md#run-on-github), choose **both** process counts and enable the build trials.

## Project

[MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Third-party notices](THIRD_PARTY_NOTICES)

The official OpenAPI documents and current [Alpaca documentation](https://docs.alpaca.markets/) govern wire behavior. [alpaca-py](https://github.com/alpacahq/alpaca-py) was the primary behavioral reference. The official TypeScript, Go, Java and C# clients informed client design, transport, generated APIs and gap checks. The [artwork guide](assets/README.md) includes the warrior emblem, logos for both themes, [social preview](assets/social-preview.png) and [square graphic](assets/campaign/alpaca-sdk-1080x1080.png).
