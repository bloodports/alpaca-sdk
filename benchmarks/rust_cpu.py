"""Paired Rust target sensitivity check on an x86-64-v3 Linux host, separate from SDK rankings."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

import run

TARGETS = {"default": "", "v3": "-C target-cpu=x86-64-v3"}
PAIRS = 10


def measure():
    artifact = {}
    for name, flags in TARGETS.items():
        target = Path("build/rust-v3" if name == "v3" else "build/rust")
        env = dict(os.environ, RUSTFLAGS=flags)
        env.pop("CARGO_ENCODED_RUSTFLAGS", None)
        subprocess.run(
            [
                "cargo",
                "+1.94.0",
                "build",
                "--release",
                "--frozen",
                "--target-dir",
                target,
                "--manifest-path",
                "benchmarks/rust/Cargo.toml",
            ],
            env=env,
            check=True,
        )
        artifact[name] = str(target / "release/apca-bench")
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    files = [
        "build/pages.ndjson",
        "benchmarks/fixtures/trades.msgpack",
        "benchmarks/rust/Cargo.toml",
        "benchmarks/rust/Cargo.lock",
        "benchmarks/rust/src/main.rs",
    ]
    data = dict(
        cpu=run.call("grep", "-m1", "model name", "/proc/cpuinfo").split(":")[-1].strip(),
        logical_cpu=cpu,
        kernel=platform.release(),
        flags=TARGETS,
        apca=run.rust_sdk(),
        rustc=run.call("rustc", "+1.94.0", "-V"),
        measured_at=datetime.now(timezone.utc).isoformat(),
        sha256={p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files},
        warmups=5,
        samples=25,
        units=run.UNITS,
        pairs=[],
    )
    for i in range(PAIRS):
        pair = {}
        for name in list(TARGETS)[:: 1 if i % 2 == 0 else -1]:
            print(f"Pair {i + 1}/{PAIRS} {name}", flush=True)
            lines = subprocess.check_output([artifact[name]], text=True).splitlines()
            _, _, pair[name] = run.validate(lines, "Rust")
        data["pairs"].append(pair)
    return data


def report(data):
    assert data["flags"] == TARGETS and data["apca"] == run.rust_sdk()
    assert len(data["pairs"]) == PAIRS and data["units"] == run.UNITS
    for k in run.UNITS:
        changes = []
        for i, pair in enumerate(data["pairs"]):
            assert list(pair) == list(TARGETS)[:: 1 if i % 2 == 0 else -1]
            for durations in pair.values():
                assert len(durations[k]) == 25 and min(durations[k]) > 0
            changes.append(100 * (median(pair["default"][k]) / median(pair["v3"][k]) - 1))
        print(f"{k}  {median(changes):+.1f}%  ({min(changes):+.1f}% to {max(changes):+.1f}%)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build/rust-cpu.json"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        record = json.loads(args.output.read_text())
        for path, sha in record["sha256"].items():
            assert sha == json.loads(Path("benchmarks/extended/results.json").read_text())["sha256"][path]
        report(record)
    else:
        record = measure()
        report(record)
        args.output.write_text(json.dumps(record, indent=2) + "\n")
