"""Measure the native benchmark consumers with disposable build caches on Linux."""
import argparse
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("Blood", "Go", "Rust")


def call(*args):
    return subprocess.check_output(args, text=True).strip().splitlines()[0]


def digest():
    files = [Path("workspace.blood"), Path("package.lock"), Path("benchmarks/build_times.py")]
    for directory in ("sdk", "examples", "benchmarks/blood", "benchmarks/go", "benchmarks/rust"):
        files.extend(p for p in Path(directory).rglob("*") if p.is_file()
                     and "target" not in p.parts and p.suffix in (".blood", ".go", ".rs", ".toml", ".lock"))
    h = hashlib.sha256()
    for path in sorted(files):
        h.update(f"{path}\0{hashlib.sha256(path.read_bytes()).hexdigest()}\n".encode())
    return h.hexdigest()


def prepare(lang, refs, work, cache, env):
    exe = cache / "program"
    if lang == "Blood":
        for name in ("sdk", "examples", "benchmarks/blood"):
            shutil.copytree(name, work / name)
        for name in ("package.lock", "workspace.blood"):
            shutil.copy2(name, work)
        # Reuse downloaded sources only. All compiled objects and the store are new.
        default = Path(os.getenv("XDG_CACHE_HOME", Path.home() / ".cache")) / "blood"
        packages = Path(os.getenv("BLOOD_CACHE_DIR", default)) / "v1/pkgs"
        env.update(BLOOD_CACHE_DIR=str(cache / "blood"),
                   BLOOD_PKG_CACHE=os.getenv("BLOOD_PKG_CACHE", str(packages)))
        cmd = ["blood", "build", "measure.main", "--dev", "--frozen", "-o", str(exe)]
        return cmd, work, work / "benchmarks/blood/main.blood", exe
    if lang == "Go":
        # Go applies overlays to physical paths even when the SDK checkout is a symlink.
        module = (refs / "alpaca-trade-api-go").resolve()
        main = work / "main.go"
        shutil.copy2("benchmarks/go/main.go", main)
        overlay = work / "overlay.json"
        overlay.write_text(json.dumps({"Replace": {
            str(module / "marketdata/stream/bench_bridge.go"): str(ROOT / "benchmarks/go/bridge.go")}}))
        env.update(GOCACHE=str(cache / "go"), GOTOOLCHAIN="local", GOPROXY="off",
                   GOENV="off", GOCACHEPROG="", GOFLAGS="")
        cmd = [str(refs / "go/bin/go"), "build", "-mod=readonly", f"-overlay={overlay}", "-o", str(exe), str(main)]
        return cmd, module, main, exe
    shutil.copytree("benchmarks/rust", work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("target"))
    cmd = ["cargo", "+1.94.0", "build", "--frozen", "--target-dir", str(cache)]
    return cmd, work, work / "src/main.rs", cache / "debug/apca-bench"


def verify(exe, expected):
    # Check the emitted order, then stop before the timing loops. No network I/O.
    with subprocess.Popen([exe], stdout=subprocess.PIPE, cwd=ROOT) as p:
        try:
            order = json.loads(p.stdout.readline())
            assert order["client_order_id"] == expected
        finally:
            p.terminate()


def trial(lang, refs, trial_id):
    print(f"Build trial {trial_id} {lang}", flush=True)
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("APCA_", "ALPACA_", "BLOOD_", "RUSTC_WRAPPER", "CARGO_TARGET_DIR"))}
    with tempfile.TemporaryDirectory(dir=refs) as tmp:
        work = Path(tmp) / "work"
        cache = Path(tmp) / "cache"
        work.mkdir()
        cache.mkdir()
        cmd, cwd, source, exe = prepare(lang, refs, work, cache, env)
        original = source.read_text()
        assert original.count('"bench"') == 1
        result = dict(sdk=lang, trial=trial_id)
        for stage in ("clean", "unchanged", "edit"):
            if stage == "edit":
                source.write_text(original.replace('"bench"', '"bench-edited"'))
            # A hosted runner can inject a shared Go build cache. Force compilation
            # on the clean step only, then use the same local cache for both rebuilds.
            clean_go = lang == "Go" and stage == "clean"
            command = [*cmd[:2], "-a", *cmd[2:]] if clean_go else cmd
            start = time.perf_counter_ns()
            subprocess.run(command, cwd=cwd, env=env, check=True, stdout=subprocess.DEVNULL)
            result[stage + "_ns"] = time.perf_counter_ns() - start
            verify(exe, "bench-edited" if stage == "edit" else "bench")
            if clean_go:
                archives = 0
                for path in (cache / "go").glob("*/*-d"):
                    if not path.is_file():
                        continue
                    with path.open("rb") as f:
                        archives += f.read(8) == b"!<arch>\n"
                # The pinned Go runner compiles over 200 packages including the standard library.
                assert archives >= 100, "Go dependencies missing from the isolated cache"
                result["local_go_archives"] = archives
            result[stage + "_disk_bytes"] = int(call("du", "-s", "-B1", cache).split()[0])
        result["executable_bytes"] = exe.stat().st_size
        print(result, flush=True)
        return result


def measure(refs, trials):
    cpus = sorted(os.sched_getaffinity(0))[:2]
    os.sched_setaffinity(0, cpus)
    go = call("git", "-C", refs / "alpaca-trade-api-go", "rev-parse", "HEAD")
    assert go == json.loads(Path("docs/upstream.json").read_text())["references"]["alpaca-trade-api-go"]
    host = dict(cpu=call("grep", "-m1", "model name", "/proc/cpuinfo").split(":")[-1].strip(),
                logical_cpus=cpus, kernel=platform.release(), machine=platform.machine(),
                blood=call("blood", "--version"), clang=call("clang", "--version"),
                go=call(refs / "go/bin/go", "version"), go_sdk=go, rustc=call("rustc", "+1.94.0", "-V"))
    result = dict(host=host, trials=trials, commit=os.getenv("GITHUB_SHA"),
                  measured_at=datetime.now(timezone.utc).isoformat(), source_sha256=digest(), runs=[])
    for i in range(trials):
        for lang in LANGS[i:] + LANGS[:i]:
            result["runs"].append(trial(lang, refs, i + 1))
    return result


def report(data):
    trials = data["trials"]
    assert trials in (1, 3) and len(data["runs"]) == trials * len(LANGS)
    host = data["host"]
    lines = ["# Native development builds", "",
             f'Each SDK ran {trials} time{"s" if trials != 1 else ""} on {len(host["logical_cpus"])} logical CPUs ({host["cpu"]}). '
             "Medians include compiler and linker startup. Dependencies were already downloaded.", "",
             "| SDK | Clean (s) | Unchanged (s) | Edit (s) | Cache + output (MiB) | Binary (MiB) |",
             "|---|---:|---:|---:|---:|---:|"]
    for lang in LANGS:
        rows = [r for r in data["runs"] if r["sdk"] == lang]
        assert sorted(r["trial"] for r in rows) == list(range(1, trials + 1))
        if lang == "Go":
            assert all(r["local_go_archives"] >= 100 for r in rows)
        values = []
        for field in ("clean_ns", "unchanged_ns", "edit_ns", "edit_disk_bytes", "executable_bytes"):
            nums = [r[field] for r in rows]
            assert all(isinstance(n, int) and n > 0 for n in nums)
            n = statistics.median(nums)
            values.append(f"{n / 1e9:.3f}" if field.endswith("_ns") else f"{n / 2**20:.2f}")
        lines.append("| " + lang + " | " + " | ".join(values) + " |")
    lines += ["", "Each trial builds the SDK benchmark consumer from an empty compiler cache, "
              "rebuilds it unchanged, then changes a client order ID literal and rebuilds. "
              "All three outputs are executed and checked offline. Disk usage includes the final executable. "
              "The clean Go step uses `-a` and verifies locally compiled package archives. "
              "Profiles differ across toolchains. Python and TypeScript use runtime scripts.", "",
              " · ".join(host[k] for k in ("blood", "clang", "go", "rustc")), ""]
    return "\n".join(lines)


if __name__ == "__main__":
    os.chdir(ROOT)
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("build/benchmark"))
    parser.add_argument("--trials", type=int, choices=[1, 3], default=3)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = args.output_dir / "builds.json"
    summary = args.output_dir / "BUILDS.md"
    if args.check:
        data = json.loads(raw.read_text())
        assert summary.read_text() == report(data), "Stale build summary"
        if data["source_sha256"] != digest():
            raise SystemExit("Build source digest mismatch")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        data = measure(Path(os.environ["ALPACA_REFS"]).resolve(), args.trials)
        raw.write_text(json.dumps(data, indent=2) + "\n")
        summary.write_text(report(data))
    print(report(data))
