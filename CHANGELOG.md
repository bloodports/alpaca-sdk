# Changelog

## 0.1.2 — Experimental

[Release notes and migration](docs/releases/v0.1.2.md)

* Move the compiler and all eight first-party dependency pins to Blood 0.0.30. On Linux arm64 and macOS arm64, use Clang 18+ or Apple Clang 17+. The Linux x86-64 minimum stays at Clang 16.
* Add `Client.reconcile_order` and `ManagedAccount.reconcile_order`. Both issue a single GET, verify the exact client order ID and require a nonblank status. An ambiguous response or a missing order never triggers another submission.
* Add the opt-in `ReconcileOrder` sink wrapper for Trading. A confirmed resubscription triggers one snapshot per watched client order ID. The application receives a typed result separately from stream events.
* Bound native Trading subscription confirmation to ten seconds after sending the listen request. A response that omits the requested stream now fails with `.SubscriptionRejected`. Include this variant in exhaustive matches on `alpaca.core.Error`.
* Refresh the Java and C# comparison pins. Verify that a future stock message after reconnect leaves the next trade and duplicate detection intact. All three OpenAPI and 20 guide checksums are unchanged.
* Refresh the [Blacksmith benchmarks](benchmarks/README.md#release-comparison) and all three graphics on Blood 0.0.30. Include both sample sizes, native build trials and process ranges alongside v0.1.1.

## 0.1.1 — Experimental

[Release notes and migration](docs/releases/v0.1.1.md)

* Pin Blood 0.0.29. Declare the source of each transitive capability grant. Native HTTP and WebSocket applications must now supply a TLS service. MessagePack readers now use the new constructor with the same frame limits.
* Inline the private order amount and price wrapper. The SDK still validates positive decimals and preserves the original digits on the wire.
* Stop processing an SSE chunk at Alpaca’s slow-reader notice. Retry from a known cursor or an explicit starting point within the existing retry budget. Return `.Backpressure` when recovery would skip the missing events. Treat an internal server error notice as a disconnect.
* Reject invalid Trading and Broker position-close sizes locally, including blank values, combined quantity and percentage, percentages above 100 and more than nine decimal places.
* Require unsigned decimal rate-limit headers. Test malformed wait hints, cancellations and header and body timeouts without retrying mutations.
* Refresh Python, TypeScript and Java comparison pins. All three OpenAPI snapshots and the 20 guide checksums remain unchanged.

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
