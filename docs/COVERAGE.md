# Coverage and compatibility

[All operations and source links](operations.md) · [Machine-readable operations](coverage.json) · [Capabilities, limits and gaps](capabilities.json) · [Upstream pins](upstream.json)

## What is counted

One operation is one HTTP method and templated path in one API family. An SSE operation is counted once. The 20 WebSocket feed variants and the documented AuthX exchange are tracked separately. No operation has been tested against a real account.

| Snapshot | Operations | HTTP excluding SSE | SSE | Missing |
|---|---:|---:|---:|---:|
| Trading 2.0.1 | 58 | 57 | 1 | 0 |
| Market Data 1.1 | 64 | 63 | 1 | 0 |
| Broker 1.1.1 | 165 | 152 | 13 | 0 |
| **Total** | **287** | **272** | **15** | **0** |

All 287 have a Blood request builder and a synthetic contract test. The two Broker document operations expose their documented 301 response, including its Location. The opt-in `alpaca.broker.Document.download` validates one configured HTTPS host, sends a separate request with no Broker credentials and refuses subsequent redirects. It returns both the Broker metadata and the file response. No pinned method/path is missing. Coverage of a method/path does not establish full validation of all field combinations or full behavioral parity with any other SDK.

* **241 JSON operations** have a typed decoder and an execution method. Open responses and some unions use `std.json.Value`. Some success codes may have additional variants. Use the raw response to examine the actual status and body.
* **24 successes without a modeled body**, **two image operations**, **one mixed JIT report** and **two redirects** return `alpaca.core.Response`. For a JIT `download_url` response, call `GetV1TransfersJitReports.decode(reply)`. Inline CSV and PDF stay as bytes. Treat signed URLs as credentials.
* **Two optional JSON operations** tolerate empty responses for creating a rebalancing run and removing an asset from a Broker watchlist. When present, their JSON is decoded as a portfolio run or watchlist, following alpaca-py.
* **15 SSE operations** expose `events()` and a typed `decode_event` method for each record. The corporate action, admin action and rebalancer decoders switch on the event type and preserve unknown variants as JSON. This includes the single-activity endpoint that the specification advertises as `text/event-stream`. Every route processes a synthetic heartbeat and data frame. Shared replay and cancellation behavior have additional representative offline tests. A clean end of a bounded query or single-activity response completes the reader. A partial record at EOF counts as an interruption.
* **51 pagers** support the Trading order ID cursor, 38 opaque envelope tokens, two numeric rebalancing offsets, four last-activity IDs, two ACATS `page_token_next` variants, two zero-based VASP directory searches and two array offsets. The deprecated Broker positions endpoint exposes a page number without a documented end marker. Pass it explicitly. Trading order pagination uses the last order ID and requires a compatible direction. Use `before_order_id` for descending order (the default) or `after_order_id` for ascending. Time windows cannot be combined with these cursors. Broker orders expose only time windows, which callers supply explicitly. A page cap raises `PageLimit` if more results would be needed. Cursor repetition raises `PageCycle`. Calling `next` never prefetches.

## Order recovery

The [offline recovery example](../examples/recovery.blood) uses the existing Trading GET by client order ID. The account-scoped Broker version is available for manual checks. Neither adds an endpoint to the count. The current [Trading WebSocket guide](https://docs.alpaca.markets/us/docs/websocket-streaming) distinguishes authorization from the list of accepted streams.

| Situation | SDK behavior |
| --- | --- |
| Uninterrupted connection, initial listen, duplicate acknowledgement or disabled stream | No lookup |
| Reconnect after a confirmed subscription | The first `listening` response containing `trade_updates` marks `Event.trade_subscription` as resumed. The optional sink wrapper makes a single GET if the consumer continues. |
| No acknowledgement or refused subscription | The native driver times out after 10 seconds and uses the remaining connection retry budget. A valid list missing the requested stream returns `.SubscriptionRejected` immediately. |
| New environment or a deliberate stop | A new watch starts without recovery. A mismatched watcher and socket environment fails before any REST lookup. |
| Failed lookup, including HTTP 404 or 429 | The observer gets the error and can continue listening or stop. HTTP cancellation propagates directly. A missing or mismatched client ID or blank status fails with `.Malformed`. |

The snapshot is the latest reported order, with its original quantities and timestamps. It cannot tell you which individual executions were missed. Lookups run synchronously and consume rate-limit capacity. Set an appropriate HTTP timeout. Use the same account for REST and the WebSocket. The SDK can verify environment and order ID, but cannot establish that two credential providers represent the same account.

## How to use a row

A row identifies the public builder, format, authentication options, declared success status and media types, query bounds, paging strategy and native test. The generated index links directly to the fields and methods. The stock bars route is `alpaca.market_data.wire.StockBars`. Required route and query fields have no default. Optional values use `.Some(value)` or `.None`. Use `field_type`, `field_as` and similar names where a wire key is a Blood keyword. The JSON and URL names remain unchanged.

Calling `request()` is local. `execute(client)` uses the caller's services. To keep the status, rate data, response headers and request ID, call `client.send(op.request()?)` and pass the response to the operation's `decode` method. An error response never includes a raw server message or response body in the SDK error.

The generator creates 606 named records. It models nullable or absent properties as `Option` on the typed projection and omits absent fields when serializing. To distinguish explicit null from absence or retain unknown fields, read `reply.json()?` and use `alpaca.core.field`. Unknown enum strings remain strings. To send an explicit null in a patch, construct a JSON object containing `.Null` and use its encoding as the local request body. Do not round-trip a typed record if unknown fields or explicit nulls must survive.

## Behavioral boundaries

The deployed server, account permissions and subscription determine which requests are acceptable. The SDK enforces nonempty path segments, escaping, header safety, required top-level members on structured request bodies, supported query bounds, selected order invariants and stream channel compatibility. It does not enforce every schema constraint, venue rule, buying-power check, entitlement, date range or server-side idempotency condition. The Trading and Broker activity records project both trade and non-trade properties. Cash and security journals share a record. Use the discriminator to interpret variant-specific fields. Unstructured properties and incompatible unions fall back to exact JSON. Broker funding details omit the top-level type, and do-not-exercise declares an open object. Both preserve the unprojected JSON. Inspect the normalized facts in [spec](../spec/) for the full field list.

* `Timeframe.parse` accepts the official short and long intervals. `4M` expands to `4Month`, which Market Data 1.1 explicitly allows even though the Python SDK excludes it. Minutes use `T` or `Min`.
* Five Broker responses omit their content declarations. The descriptions identify recipient bank and announcement objects and a binary logo. Two mutations have optional bodies in the reference client. The matrix flags these inferences with `response_inferred`. A new upstream schema stops generation for review.
* The Broker demo deposit and incoming-wire simulators reject production dispatch. Normal transfers support ACH with a relationship and outgoing wire with a bank ID. Trading orders with `event_outcome` require the paper environment in this snapshot.
* Position-close builders require a positive decimal with at most nine fractional digits when a size is present. Use either `qty` or `percentage` (maximum 100). Omitting both requests a full close. Blank values fail locally.
* `replace` accepts whole quantity edits. For an IPO notional edit, use `replace_ipo`. Other notional orders cannot be replaced. The SDK does not look up the existing order to infer its type or eligibility. The current API descriptions include Day and GTC option orders and single-leg stop types. Broker fixed-income quantities are par value.
* The Broker GETs for recipient banks and account transfers omit the `account_id` parameter declaration. The builders take it from the path template.
* The corporate action stream uses `stream.data`, including its own sandbox host. Trading paper credentials normally use the production data host. Broker sandbox data is separate.
* The Broker v1 event cursor prefers `event_ulid` and sends `since_ulid`. Newer streams use `event_id` with `since_id`. Corporate actions and rebalancer can supply SSE IDs. A finite time window must keep its original time bounds on reconnect, which can replay the entire window. Integer and ULID end bounds retain their matching cursor type. Use `Event.cursor` inside the sink or `Events.checkpoint()` after delivery. A bounded FIFO window remembers the last 256 distinct SSE identities. A WebSocket session uses its requested capacity as its duplicate window. A repeated identity does not refresh a slot. Activity streams use `ref_id` for duplicate detection. Consumers must persist processed identities and tolerate older replays.
* WebSocket messages are delivered synchronously with a per-frame event capacity and a 4 MiB decoder ceiling. Native WebSocket defaults also bound individual frames at 1 MiB. Unknown events remain available as JSON. Options require MessagePack. Paper Trading may send JSON in binary frames. MessagePack timestamps retain nanoseconds within the supported timestamp range. When the producer sends a binary float, the codec preserves its round-trip decimal representation. It cannot recover digits lost before transmission.
* Alpaca’s [SSE control comments](https://docs.alpaca.markets/us/docs/sse-events) apply to both native reads and chunk replay. A slow-reader warning stops delivery before any later record in that chunk. `Events.run` retries within budget from a checkpoint or explicit starting bound. A live subscription with no replay point fails with `.Backpressure`. An internal server error comment is a disconnect. Ordinary heartbeat comments remain harmless.
* The native stream drivers perform bounded reconnects on transient loss and timeouts. The WebSocket driver answers pings, issues an idle ping, and resubscribes. It has no historical backfill. Its stop signal is checked between reads, so an idle socket may take a read deadline to stop. SSE reads observe task cancellation. A 204 response stops delivery. Other successful responses must identify themselves as `text/event-stream`. Rejected SSE handshakes use the HTTP retry policy. A server's last SSE retry interval persists across reconnects. A sink failure exits either driver immediately, even if the callback reports its own timeout. Callers may inject alternative drivers.
* HTTP retries are limited to transient GET failures. The SDK honors both forms of Retry-After and avoids an early retry when the server's delay exceeds the configured ceiling. It does not coordinate a global quota across processes. The guide snapshots behind the limits table are pinned in [upstream.json](upstream.json).

## Evidence and gaps

The generator and its cases share the normalized facts. A stale-file check catches drift, but correlated generator errors remain possible. Independently written native tests exercise public clients, header isolation, timeout and retry behavior, bidirectional encodings, order validation, pagination, replay and cancellation. The external comparison additionally verifies representative order fields, candle values, trade fields, bar counts, page tokens and trade-ID sums. There are no live or account-backed test results.

Explicitly unsupported or unverified capabilities are listed in [capabilities.json](capabilities.json). They include account-backed compatibility, automatic redirect downloads, key management and signing, durable stream delivery, production transport assurance, and host platforms outside the review environment. The project does not provide an unauthenticated browser client or an automatic financial workflow.

A separate [OpenAPI audit and shape probe](../scripts/example-shapes.py) checked the actual Blood route templates, methods, query and header names, body presence and matrix success status codes against all 287 raw operations. It passed all 120 success examples present in the three pinned documents after replacing scalar values with synthetic values of the same JSON kind. It uses the operation-specific decoder in a temporary consumer workspace. The published documents do not supply examples for every route.
