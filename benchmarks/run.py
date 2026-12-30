"""Linux benchmark controller: rotate processes, validate workloads and save all measured samples."""
import argparse
import hashlib
import json
import math
import os
import platform
import shutil
import statistics
import subprocess
import tempfile
import time
import tomllib
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
BENCHMARKS = ROOT / "benchmarks"
UNITS = {"json": 2048, "request": 256, "pages": 16384, "stream": 1024}
BLOOD_UNITS = {**UNITS, "typed_stream": UNITS["stream"]}


def rust_sdk():
    packages = tomllib.loads(Path("benchmarks/rust/Cargo.lock").read_text())["package"]
    sdk, = (p for p in packages if p["name"] == "apca")
    return {"version": sdk["version"], "checksum": sdk["checksum"]}


def call(*argv):
    return subprocess.check_output(argv, text=True).strip().splitlines()[0]


def child(argv, refs):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("APCA_", "ALPACA_"))}
    env.update(ALPACA_REFS=str(refs), GOMAXPROCS="1", OPENBLAS_NUM_THREADS="1")
    measuring = argv[-1] != "startup"
    if measuring:
        timer = shutil.which("time")
        if not timer:
            raise RuntimeError("GNU time required")
        argv = [timer, "-o", "build/rss-kib", "-f", "%M", *argv]
    with tempfile.TemporaryFile() as f:
        action = [(os.POSIX_SPAWN_DUP2, f.fileno(), 1)]
        before = time.perf_counter_ns()
        pid = os.posix_spawn(argv[0], argv, env, file_actions=action)
        _, status, usage = os.wait4(pid, 0)
        elapsed = time.perf_counter_ns() - before
        if status:
            raise RuntimeError((argv, status))
        f.seek(0)
        return f.read().decode().splitlines(), elapsed, int(Path("build/rss-kib").read_text()) if measuring else 0


def source_digest():
    paths = [p for p in Path("sdk").rglob("*.blood") if not p.name.endswith("_tests.blood")]
    paths.extend([Path("workspace.blood"), Path("package.lock"), *Path("benchmarks/blood").glob("*.blood")])
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(f"{path}\0{hashlib.sha256(path.read_bytes()).hexdigest()}\n".encode())
    return digest.hexdigest()


def compare(wire, projection):
    observed = json.loads(projection, parse_float=Decimal)
    assert observed["symbol"] == "SYN"
    for key in ("bar", "trade"):
        instant = datetime.fromisoformat(observed[key].pop("t").replace("Z", "+00:00"))
        assert instant == datetime(2026, 1, 2, 14, 30, tzinfo=timezone.utc), (key, instant)
    first = json.loads((BENCHMARKS / "fixtures/page.json").read_bytes(), parse_float=Decimal)["bars"]["SYN"][0]
    first.pop("t")
    assert observed["bar"] == first, observed["bar"]
    assert observed["trade"] == dict(i=1000, x="V", p=Decimal("118.25"), s=100, z="C", c=["@"]), observed["trade"]
    order = json.loads(wire, parse_float=Decimal)
    for name, value in dict(symbol="SYN", side="buy", type="limit", time_in_force="day",
                            client_order_id="bench").items():
        assert order[name] == value
    assert Decimal(order["qty"]) == 5 and Decimal(order["limit_price"]) == Decimal("123.45")
    assert not order.get("notional") and not order.get("extended_hours")


def validate(lines, name):
    wire, projection = lines[:2]
    compare(wire, projection)
    samples = {k: [] for k in (BLOOD_UNITS if name == "Blood" else UNITS)}
    checks = dict(json=2048, pages=16384, stream=16 * sum(range(1000, 1064)), request=len(wire) * 256)
    checks["typed_stream"] = checks["stream"]
    for line in lines[2:]:
        kind, ns, checksum = line.split()
        assert int(checksum) == checks[kind] and int(ns) > 0, line
        samples[kind].append(int(ns))
    assert all(len(v) == 25 for v in samples.values())
    return wire, projection, samples


def measure(raw, refs, rounds):
    pins = json.loads(Path("docs/upstream.json").read_text())["references"]
    versions = {}
    for name in ("alpaca-py", "alpaca-trade-api-js", "alpaca-trade-api-go"):
        actual = call("git", "-C", refs / name, "rev-parse", "HEAD")
        assert actual == pins[name], (name, actual)
        versions[name] = actual
    versions["apca"] = pins["apca"]
    py = str(refs / "venv/bin/python")
    runners = {"Blood": [str(ROOT / "build/measure")], "alpaca-py": [py, "benchmarks/python_sdk.py"],
               "TypeScript": [shutil.which("node"), "benchmarks/typescript_sdk.cjs"],
               "Go": [str(ROOT / "build/go-bench")],
               "Rust": [str(ROOT / "build/rust/release/apca-bench")]}
    assert platform.system() == "Linux"
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    memory = Path("/sys/fs/cgroup/memory.max")
    host = dict(kernel=platform.release(), machine=platform.machine(), cpu=call("grep", "-m1", "model name", "/proc/cpuinfo").split(":")[-1].strip(),
                logical_cpu=cpu, memory_limit=memory.read_text().strip() if memory.is_file() else "unknown",
                blood=call("blood", "--version"), clang=call("clang", "--version"),
                go=call(refs / "go/bin/go", "version"), node=call("node", "--version"),
                rustc=call("rustc", "+1.94.0", "-V"), apca=rust_sdk(),
                python=call(py, "-V"), refs=versions)
    files = [Path("build/pages.ndjson"), *sorted(Path("benchmarks/fixtures").glob("*"))]
    files.extend(Path("benchmarks/rust") / p for p in ("Cargo.lock", "Cargo.toml", "src/main.rs"))
    result = dict(host=host, rounds=rounds, commit=os.environ.get("GITHUB_SHA"),
                  measured_at=datetime.now(timezone.utc).isoformat(), blood_source_sha256=source_digest(), blood_build="--release --frozen",
                  units_per_sample=BLOOD_UNITS, warmups=5, samples=25,
                  sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, runs=[])
    for i in range(rounds):
        names = list(runners)
        for name in names[i % len(names):] + names[:i % len(names)]:
            print(f"Run {i+1}/{rounds} {name}", flush=True)
            cmd = runners[name]
            _, startup, _ = child(cmd + ["startup"], refs)
            lines, _, rss = child(cmd, refs)
            wire, projection, samples = validate(lines, name)
            result["runs"].append(dict(run=i+1, sdk=name, startup_ns=startup,
                                       peak_rss_kib=rss, order=wire, projection=projection, elapsed_ns=samples))
    raw.write_text(json.dumps(result, indent=2) + "\n")


def summarize(raw, check):
    data = json.loads(raw.read_text())
    baseline = raw.parent == BENCHMARKS
    rounds = data.get("rounds", 5)  # Original baseline predates the rounds field.
    assert rounds in (5, 15) and (not baseline or rounds == 5)
    blood_units = data["units_per_sample"]
    # Reports before the dedicated stock dispatcher measured only generic events.
    assert blood_units in (UNITS, BLOOD_UNITS)
    assert data["samples"] == 25 and data["warmups"] == 5
    pins = json.loads(Path("docs/upstream.json").read_text())["references"]
    names = ["Blood", "alpaca-py", "TypeScript", "Go"]
    refs = ["alpaca-py", "alpaca-trade-api-js", "alpaca-trade-api-go"]
    if "apca" in data["host"]:
        names.append("Rust")
        refs.append("apca")
        assert data["host"]["apca"] == rust_sdk()
        assert data["host"]["rustc"].startswith("rustc 1.94.0 ")
        assert all("benchmarks/rust/" + p in data["sha256"] for p in ("Cargo.lock", "Cargo.toml", "src/main.rs"))
    # Preserve the measured Blacksmith snapshot when development pins advance.
    # Fresh and isolated workflow runs always validate against current references.
    if baseline and data.get("commit") == "80a30cfee3d7c76d47fd72897ab32821d8e7fd34":
        pins = {
            "alpaca-py": "d25b645fad5ca327d750e3c0bd63c0591f59ed46",
            "alpaca-trade-api-js": "1f570f400073c046a346d257075b2d1d53f6c41e",
            "alpaca-trade-api-go": "563c86e47110ece60daa45ebe8ddee3f042f02f5",
            "apca": "6d22d791b646b2be986d699f9d348d5eae881c0a"
        }
    assert data["host"]["refs"] == {key: pins[key] for key in refs}
    assert len(data["runs"]) == rounds * len(names)
    for run in data["runs"]:
        compare(run["order"], run["projection"])
        assert run["peak_rss_kib"] > 0 and run["startup_ns"] > 0
        expected = blood_units if run["sdk"] == "Blood" else UNITS
        assert run["elapsed_ns"].keys() == expected.keys()
        for kind in expected:
            samples = run["elapsed_ns"][kind]
            assert len(samples) == data["samples"] and all(isinstance(n, int) and n > 0 for n in samples)
    host = data["host"]
    rows = ["# Offline measurements", "",
            f'{rounds} processes per SDK on one logical CPU ({host["cpu"]}). '
            f'{data["warmups"]} warm-up and {data["samples"]} timed batches per workload per process.',
            "", "Latency covers a whole batch. Median rate uses the pooled p50. "
            "The range shows the slowest and fastest process medians. "
            "Overall rate divides total items by total timed seconds, including slow batches.", "",
            "| SDK | Batch | Items | p50 ms | p95 ms | Median items/s | Process range (items/s) | Overall items/s |",
            "|---|---|---:|---:|---:|---:|---:|---:|"]
    resources = ["| SDK | Median startup ms | Median peak RSS MiB |", "|---|---:|---:|"]
    rates = {kind: [] for kind in blood_units}
    for name in names:
        runs = [r for r in data["runs"] if r["sdk"] == name]
        assert sorted(r["run"] for r in runs) == list(range(1, rounds + 1))
        for kind, n in (blood_units if name == "Blood" else UNITS).items():
            values = sorted(ns for r in runs for ns in r["elapsed_ns"][kind])
            median = statistics.median(values)
            p95 = values[math.ceil(.95 * len(values))-1]
            rates[kind].append(f"{n*1e9/median:,.0f}")
            per_process = [n * 1e9 / statistics.median(r["elapsed_ns"][kind]) for r in runs]
            overall = n * len(values) * 1e9 / sum(values)
            rows.append(f"| {name} | {kind} | {n:,} | {median/1e6:.3f} | {p95/1e6:.3f} | "
                        f"{n*1e9/median:,.0f} | {min(per_process):,.0f}–{max(per_process):,.0f} | {overall:,.0f} |")
        startup = statistics.median(r["startup_ns"] for r in runs)
        rss = statistics.median(r["peak_rss_kib"] for r in runs)
        resources.append(f"| {name} | {startup/1e6:.3f} | {rss/1024:.2f} |")
    details = ["", "Synthetic fixtures only. These rates exclude network and order execution time."]
    if "typed_stream" in blood_units:
        details += ["", "Blood `stream` returns generic events. `typed_stream` returns US stock trades "
                    "from the same frames. Compare the latter with the other SDKs’ trade dispatchers."]
    if "Rust" in names:
        details += ["", f'Rust uses the community apca {host["apca"]["version"]} SDK with {host["rustc"]}. '
                    'The harness adapts multi-symbol bars and MessagePack trades.']
    if baseline:
        details += ["", "See [method and limitations](README.md) and [raw samples](results.json)."]
    else:
        details += ["", " · ".join(host[k] for k in ("blood", "clang", "python", "node", "go"))]
        if data.get("commit"):
            details += ["", f'Commit `{data["commit"]}`']
    report = "\n".join(rows + [""] + resources + details + [""])
    results = raw.with_name("RESULTS.md")
    if check:
        if report != results.read_text():
            raise SystemExit("Benchmark report is stale")
        for key, value in data["sha256"].items():
            if key.startswith("benchmarks/") and hashlib.sha256(Path(key).read_bytes()).hexdigest() != value:
                raise SystemExit(f"Stale fixture {key}")
        if source_digest() != data["blood_source_sha256"]:
            if not baseline:
                raise SystemExit("Benchmark source digest mismatch")
            print("Note: results describe an earlier SDK source snapshot.")
        print("Verified raw measurements, SDK projections, summaries and fixture digests")
    else:
        results.write_text(report)
        print(report)
    if not baseline:
        return
    labels = ["JSON bars/s", "Orders serialized/s", "Paginated bars/s", "MessagePack trades/s"]
    table = ["| Workload | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for label, kind in zip(labels, UNITS, strict=True):
        scores = rates[kind]
        if kind == "stream" and "typed_stream" in rates:
            scores = rates["typed_stream"] + scores[1:]
        table.append("| " + label + " | " + " | ".join(scores) + " |")
    if "typed_stream" in rates:
        table.append(f'| MessagePack trades/s (generic Blood events) | {rates["stream"][0]} |' + " — |" * (len(names) - 1))
    readme = ROOT / "README.md"
    start, end = "<!-- benchmark-table -->", "<!-- /benchmark-table -->"
    prefix, rest = readme.read_text().split(start)
    _, suffix = rest.split(end)
    updated = prefix + start + "\n" + "\n".join(table) + "\n" + end + suffix
    if check:
        if updated != readme.read_text():
            raise SystemExit("Benchmark tables are stale. Run python3 benchmarks/run.py --summary-only")
    else:
        readme.write_text(updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary-only", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=BENCHMARKS,
                        help="Write isolated reports without updating the checked-in tables")
    parser.add_argument("--rounds", type=int, choices=(5, 15), default=5)
    args = parser.parse_args()
    raw = args.output_dir.resolve() / "results.json"
    if not args.summary_only and not args.check:
        if args.rounds != 5 and raw.parent == BENCHMARKS:
            parser.error("Extended runs require a separate --output-dir")
        raw.parent.mkdir(parents=True, exist_ok=True)
        measure(raw, Path(os.environ["ALPACA_REFS"]).resolve(), args.rounds)
    summarize(raw, args.check)
