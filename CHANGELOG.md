# Changelog

## Unreleased

## 0.1.0 — Experimental

[Release notes and installation](docs/releases/v0.1.0.md)

### SDK

* Introduce the native `alpaca` package for Blood 0.0.26 with eight locked first-party packages.
* Cover all 287 operations in the pinned Trading, Market Data and Broker specifications. Include 606 generated records, 51 pagers, a searchable operation index and an explicit list of coverage limitations.
* Provide environment-specific clients, key and token authentication, exact amounts, typed errors, request IDs and bounded retries for transient GET failures.
* Build equity, crypto, options, bracket, OCO, OTO, IPO, fixed-income and paper event contract orders locally. Include account-scoped Broker operations, funding requests, journals and document handling.
* Add historical and latest market data, typed bar pagination, snapshots, news and corporate actions. Preserve numeric text when decoding bars.
* Support 20 WebSocket feed variants, JSON and MessagePack, typed US stock trade dispatch, subscription management, bounded replay and 15 SSE routes.

### Development and verification

* Include offline examples, synthetic contract tests, property tests and mock streaming providers. Run Linux x86-64 CI by default with an optional Linux arm64 and macOS arm64 matrix.
* Compare throughput, memory and startup across five SDKs. Record three native build profiles, cache footprints and reproducible benchmark graphics.

### Known limitations

* Tests use synthetic data. Account permissions, live interoperability and all server-side business rules remain unverified. Some wire fields use open JSON.
* Blood’s TLS and cryptography are pre-alpha and unaudited. Do not use the SDK in production or with real funds.
