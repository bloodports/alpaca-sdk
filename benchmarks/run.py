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
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = ROOT / "benchmarks"
RAW = OUT / "results.json"
UNITS = {"json": 2048, "request": 256, "pages": 16384, "stream": 1024}
RUNS = 5


def call(*argv):
    return subprocess.check_output(argv, text=True).strip().splitlines()[0]


def child(argv):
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


def validate(lines):
    wire = lines[0]
    order = json.loads(wire, parse_float=Decimal)
    for name, value in dict(symbol="SYN", side="buy", type="limit", time_in_force="day",
                            client_order_id="bench").items():
        assert order[name] == value
    assert Decimal(order["qty"]) == 5 and Decimal(order["limit_price"]) == Decimal("123.45")
    assert not order.get("notional") and not order.get("extended_hours")
    samples = {k: [] for k in UNITS}
    checks = dict(json=2048, pages=16384, stream=16 * sum(range(1000, 1064)), request=len(wire) * 256)
    for line in lines[1:]:
        kind, ns, checksum = line.split()
        assert int(checksum) == checks[kind] and int(ns) > 0, line
        samples[kind].append(int(ns))
    assert all(len(v) == 25 for v in samples.values())
    return wire, samples


def measure():
    pins = json.loads(Path("docs/upstream.json").read_text())["references"]
    versions = {}
    for name in ("alpaca-py", "alpaca-trade-api-js", "alpaca-trade-api-go"):
        actual = call("git", "-C", refs / name, "rev-parse", "HEAD")
        assert actual == pins[name], (name, actual)
        versions[name] = actual
    py = str(refs / "venv/bin/python")
    runners = {"Blood": [str(ROOT / "build/measure")], "alpaca-py": [py, "benchmarks/python_sdk.py"],
               "TypeScript": [shutil.which("node"), "benchmarks/typescript_sdk.cjs"],
               "Go": [str(ROOT / "build/go-bench")]}
    assert platform.system() == "Linux"
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    host = dict(kernel=platform.release(), machine=platform.machine(), cpu=call("grep", "-m1", "model name", "/proc/cpuinfo").split(":")[-1].strip(),
                logical_cpu=cpu, memory_limit=Path("/sys/fs/cgroup/memory.max").read_text().strip(),
                blood=call("blood", "--version"), clang=call("clang", "--version"),
                go=call(refs / "go/bin/go", "version"), node=call("node", "--version"),
                python=call(py, "-V"), refs=versions)
    files = [Path("build/pages.ndjson"), *sorted(Path("benchmarks/fixtures").glob("*"))]
    result = dict(host=host, units_per_sample=UNITS, warmups=5, samples=25,
                  sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, runs=[])
    for i in range(RUNS):
        names = list(runners)
        for name in names[i % len(names):] + names[:i % len(names)]:
            print(f"Run {i+1}/{RUNS} {name}", flush=True)
            cmd = runners[name]
            _, startup, _ = child(cmd + ["startup"])
            lines, _, rss = child(cmd)
            wire, samples = validate(lines)
            result["runs"].append(dict(run=i+1, sdk=name, startup_ns=startup,
                                       peak_rss_kib=rss, order=wire, elapsed_ns=samples))
    RAW.write_text(json.dumps(result, indent=2) + "\n")


def summarize():
    data = json.loads(RAW.read_text())
    rows = ["# Offline measurements", "", "Each latency is for the entire batch. Throughput uses the median batch time.", "",
            "| SDK | Batch | Items | p50 ms | p95 ms | Items/s |", "|---|---|---:|---:|---:|---:|"]
    resources = ["| SDK | Median startup ms | Median peak RSS MiB |", "|---|---:|---:|"]
    rates = {kind: [] for kind in UNITS}
    for name in ("Blood", "alpaca-py", "TypeScript", "Go"):
        runs = [r for r in data["runs"] if r["sdk"] == name]
        assert len(runs) == RUNS
        for kind, n in UNITS.items():
            values = sorted(ns for r in runs for ns in r["elapsed_ns"][kind])
            median = statistics.median(values)
            p95 = values[math.ceil(.95 * len(values))-1]
            rates[kind].append(f"{n*1e9/median:,.0f}")
            rows.append(f"| {name} | {kind} | {n:,} | {median/1e6:.3f} | {p95/1e6:.3f} | {n*1e9/median:,.0f} |")
        startup = statistics.median(r["startup_ns"] for r in runs)
        rss = statistics.median(r["peak_rss_kib"] for r in runs)
        resources.append(f"| {name} | {startup/1e6:.3f} | {rss/1024:.2f} |")
    report = "\n".join(rows + [""] + resources + ["", "See [method and limitations](README.md) and [raw samples](results.json).", ""])
    labels = ["JSON bars/s", "Orders serialized/s", "Paginated bars/s", "MessagePack trades/s"]
    table = ["| Workload | Blood | alpaca-py | TypeScript | Go |", "|---|---:|---:|---:|---:|"]
    for label, scores in zip(labels, rates.values(), strict=True):
        table.append("| " + label + " | " + " | ".join(scores) + " |")
    readme = ROOT / "README.md"
    start, end = "<!-- benchmark-table -->", "<!-- /benchmark-table -->"
    prefix, rest = readme.read_text().split(start)
    _, suffix = rest.split(end)
    updated = prefix + start + "\n" + "\n".join(table) + "\n" + end + suffix
    results = OUT / "RESULTS.md"
    if args.check:
        if report != results.read_text() or updated != readme.read_text():
            raise SystemExit("Benchmark tables are stale. Run python3 benchmarks/run.py --summary-only")
        for key, value in data["sha256"].items():
            if key.startswith("benchmarks/") and hashlib.sha256(Path(key).read_bytes()).hexdigest() != value:
                raise SystemExit(f"Stale fixture {key}")
        print("Verified benchmark summaries and fixture digests")
        return
    results.write_text(report)
    readme.write_text(updated)
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary-only", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.summary_only and not args.check:
        refs = Path(os.environ["ALPACA_REFS"]).resolve()
        measure()
    summarize()
