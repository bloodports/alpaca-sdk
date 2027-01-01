# Security and trading safety

The 0.1.x SDK is experimental. Blood 0.0.30's TLS and cryptography are **pre-alpha and unaudited**. Do not rely on this stack for production, real money, or sensitive customer documents. A passing mock test does not demonstrate server compatibility or transport security.

## Reporting

Use **Security → Report a vulnerability** on GitHub when available. Otherwise ask a maintainer for a confidential contact channel without posting details of the vulnerability. Keep technical details out of public issues, pull requests and workflow logs. Include a minimal synthetic reproducer, compiler version and commit. Remove all credentials, account identifiers, customer data, signed URLs, raw headers and trading records.

## Boundaries

* Keep keys in a server-side secret store. Never put them in browser code, example files, source control or shell history. Rotate exposed keys immediately. Use the right credentials for the selected environment.
* Treat prepared requests, auth frames, token bodies, document locations and raw responses as sensitive. Even a credential-free operation can contain private order details, customer data or an OAuth payload. Do not log these objects. A redacted display does not erase memory.
* The client selects fixed HTTPS and WSS API hosts. The separate `Document.download` helper requires a lowercase DNS hostname configured independently of the redirect. Never derive the trusted host from Location. Keep certificate and hostname verification enabled. Use a single-hop HTTP provider without implicit redirects or retries. A caller-provided layer can change those guarantees.
* Only GETs receive SDK retries. Timeout or disconnect after a mutation leaves its outcome unknown. Reconcile using a preserved client order ID, idempotency key and returned request ID before deciding what to do. Never assume a timeout means rejection.
* Rate limits are shared across users and connections. Bound page counts, read sizes, stream queues and processing time. Persist event cursors only after durable handling. Replay can include duplicates or gaps.
* Development and CI use synthetic data. Never use real accounts, external transactions, paper order placement, credentials, customer documents or network load tests to validate a patch.
