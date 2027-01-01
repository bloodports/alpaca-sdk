"""Compare two trusted SDK revisions back-to-back on one Linux CPU, outside the hosted rankings."""

import argparse
import hashlib
import io
import json
import os
import platform
import re
import subprocess
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

import run

PAIRS = 20
FIXTURES = ("build/pages.ndjson", "benchmarks/fixtures/trades.msgpack")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build(rev, tree, compilers):
    commit = run.call("git", "rev-parse", "--verify", "--end-of-options", f"{rev}^{{commit}}")
    raw = subprocess.check_output(["git", "archive", commit, "sdk", "examples", "benchmarks/blood",
                                   "workspace.blood", "package.lock"])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        archive.extractall(tree, filter="data")
    version, = re.findall(r'version: "([0-9.]+)"', (tree / "sdk/package.blood").read_text())
    pin, = re.findall(r'toolchain: "([0-9.]+)"', (tree / "workspace.blood").read_text())
    compiler = compilers / f"blood-{pin}" / "blood"
    exe = tree / "measure"
    assert run.call(compiler, "--version").split()[1] == pin
    subprocess.run([compiler, "build", "measure.main", "--release", "--frozen", "-o", exe],
                   cwd=tree, env=dict(os.environ, BLOOD_OFFLINE="1"), check=True)
    return version, commit, pin, exe


def measure(revs, compilers, work):
    versions = [build(ref, work / str(i), compilers) for i, ref in enumerate(revs)]
    labels = [v[0] for v in versions]
    if labels[0] == labels[1]:
        raise SystemExit("Choose two different SDK versions")
    if sha(work / "0/benchmarks/blood/main.blood") != sha(work / "1/benchmarks/blood/main.blood"):
        raise SystemExit("The two revisions use different Blood workloads")
    bins = {label: path for label, _, _, path in versions}
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    data = dict(measured_at=datetime.now(timezone.utc).isoformat(), kernel=platform.release(),
                cpu=run.call("grep", "-m1", "model name", "/proc/cpuinfo").split(":", 1)[1].strip(),
                logical_cpu=cpu, compiler={v: pin for v, _, pin, _ in versions},
                clang=run.call("clang", "--version"), commits={v: ref for v, ref, _, _ in versions},
                binary_sha256={v: sha(path) for v, path in bins.items()},
                fixtures={p: sha(p) for p in FIXTURES}, warmups=5, samples=25, units=run.BLOOD_UNITS, pairs=[])
    env = {k: v for k, v in os.environ.items() if not k.startswith(("APCA_", "ALPACA_"))}
    for i in range(PAIRS):
        order = labels if i % 2 == 0 else labels[::-1]
        times = {}
        for label in order:
            lines = subprocess.check_output([bins[label]], env=env, text=True).splitlines()
            _, _, times[label] = run.validate(lines, "Blood")
        data["pairs"].append(dict(order=order, elapsed_ns=times))
    return data


def report(data):
    labels = data["pairs"][0]["order"]
    before, after = labels
    assert set(labels) == set(data["commits"])
    assert data["units"] == run.BLOOD_UNITS and data["samples"] == 25 and data["warmups"] == 5
    assert len(data["pairs"]) == PAIRS and data["commits"][before] != data["commits"][after]
    assert data["compiler"].keys() == data["commits"].keys() == data["binary_sha256"].keys()
    hashes = json.loads(Path("benchmarks/extended/results.json").read_text())["sha256"]
    assert data["fixtures"] == {p: hashes[p] for p in FIXTURES}
    deltas = {k: [] for k in run.BLOOD_UNITS}
    for i, pair in enumerate(data["pairs"]):
        assert pair["order"] == (labels if i % 2 == 0 else labels[::-1])
        times = pair["elapsed_ns"]
        assert times.keys() == data["commits"].keys()
        for series in times.values():
            assert series.keys() == deltas.keys()
            for samples in series.values():
                assert len(samples) == 25 and all(isinstance(n, int) and n > 0 for n in samples)
        for key, changes in deltas.items():
            changes.append(100 * (median(times[before][key]) / median(times[after][key]) - 1))
    print(f'{after} vs {before}, {PAIRS} alternating pairs on {data["measured_at"]}')
    for key, changes in deltas.items():
        print(f"{key}  {median(changes):+.1f}%  ({min(changes):+.1f}% to {max(changes):+.1f}%)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", type=Path, nargs="+", metavar="RAW")
    mode.add_argument("--measure", nargs=2, metavar=("BEFORE", "AFTER"))
    parser.add_argument("--compilers", type=Path, default=Path.home() / ".local")
    parser.add_argument("--output", type=Path, default=Path("build/release-pairs.json"))
    args = parser.parse_args()
    if args.check:
        for path in args.check:
            report(json.loads(path.read_text()))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            record = measure(args.measure, args.compilers.resolve(), Path(tmp))
        report(record)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(record, indent=2) + "\n")
