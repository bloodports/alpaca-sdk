# Contributing

Contributions are welcome through pull requests. For a protocol change, link the relevant Alpaca documentation and add a failing offline example or test. For a suspected vulnerability, follow the [security policy](SECURITY.md).

Use synthetic data. Keep upstream checkouts, real account responses, credentials and proprietary datasets out of the repository. Use a GitHub noreply address for commits if you want to keep your email address out of Git history.

## Local workflow

1. Install Blood 0.0.30, Clang 16+ on Linux x86-64 or Clang 18+ (Apple Clang 17+) on arm64 and Python 3.11 or later as described in the README. Run `blood pkg fetch` once to populate the package cache from the lockfile.
2. Make changes under `sdk/` or in the generator. A public type and its companion methods live in the same namespace. Keep host services injectable. Never wire a host network provider into a default example.
3. Run focused tests such as `blood test sdk/streaming/stream_tests.blood --frozen`. Use `scripts/ci` before review. The project property test fixes its own seed. A global `--seed` filters out ordinary tests on this release.
4. Include synthetic valid and invalid cases. Check exact strings, omitted versus null fields, unknown versions, mutation safety and cancellation. Include attribution and review the license first if proposing a port.
5. Keep commits small. Record user-facing changes under Unreleased and update the capability matrix, guide pins and examples when relevant.

## Updating contracts

The OpenAPI documents govern wire details. Compare their behavior to the current documentation and the SDK revisions in [upstream.json](docs/upstream.json). Download references into a scratch directory outside the checkout. Confirm each reviewed version and SHA-256 before updating the pins. Given files named `trading.json`, `broker.json` and `market-data.json`, run the following.

```sh
python3 scripts/snapshot.py "$SPEC_DIR"
python3 scripts/generate.py
scripts/ci
```

The first command rejects mismatched SHA-256 digests. The second runs offline from the checked-in wire facts and feed profiles. Never edit generated Blood files by hand. Review each diff, especially new hosts, media types, union shapes, required fields, pagination and idempotency assumptions. Change the inventory checks only when the upstream counts really change. Use the manual [SDK benchmarks](benchmarks/README.md#run-on-github) workflow for fresh timings. All workflows use Blacksmith. The separate Blood CI workflow adds Linux arm64 and macOS arm64 only on manual runs with the full matrix enabled.

For a second check independent of the generator's synthetic examples, run `python3 scripts/example-shapes.py "$SPEC_DIR"`. It verifies the pinned files, checks each route template, method, query and header name, request body presence and success status directly against the Blood declarations and coverage rows, replaces example scalar values with synthetic values of the same JSON kind, builds temporary decoder tests in an isolated consumer and removes the temporary workspace afterward. The current snapshot supplies 120 success examples. This probe checks record shapes, not business semantics.
