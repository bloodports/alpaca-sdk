# Changelog

## Unreleased

* Upgrade Blood and all eight first-party packages to 0.0.26. Declare the HTTP stub dependency directly in the example app.
* Run the standard and extended benchmarks on one Blacksmith runner, refresh native build measurements and show the compiler version on each graphic.

* Compare the community Rust SDK `apca` on all offline workloads. Add optional clean and incremental build trials, cache and executable sizes, and three reproducible benchmark graphics.
* Add direct MessagePack dispatch for US stock trades via `decode_stock_frame` and `Session.receive_stocks`. Measure typed and generic dispatch separately on the same fixtures.
* Speed up stock, crypto and option bar decoding while preserving original number text and the standard JSON fallback.
* Build stream payloads directly from a bounded MessagePack reader and move events through dispatch without deep copies.
* Move CI to Blacksmith and add manual five-SDK benchmarks with downloadable samples, process ranges and overall throughput.
* Establish one native Blood package for Trading, Market Data and Broker, with pinned wire facts, generated records, operation builders, contract tests and a searchable index.
* Add explicit environment selection, credential layers, token exchange, bounded GET retries, exact decimal handling and seven paging strategies.
* Add typed bar pagination across six market products, common Trading and Market Data lookups and account-scoped Broker operations.
* Add local builders for order lifecycles, multi-leg options, bracket, OCO and OTO orders, crypto, paper event contracts, IPO indications, fixed income, Broker documents and transfers.
* Support JSON and MessagePack WebSocket sessions, feed-aware event decoding and resumable SSE with mock and experimental native drivers.
* Include offline examples, Linux CI, an optional platform matrix and local benchmarks.
* Adopt the [warrior alpaca](assets/README.md) as the project emblem with theme-aware README headers, icons and campaign artwork.
