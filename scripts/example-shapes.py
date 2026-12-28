"""Probe pinned success example shapes without storing upstream examples in the SDK."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def synthetic(x):
    if isinstance(x, dict):
        return {k: synthetic(v) for k, v in x.items()}
    if isinstance(x, list):
        return [synthetic(v) for v in x]
    if isinstance(x, str):
        return "synthetic"
    if isinstance(x, bool):
        return False
    if isinstance(x, int):
        return 3
    if isinstance(x, float):
        return 1.5
    return None


def resolve(d, x):
    if "$ref" not in x:
        return x
    obj = d
    for k in x["$ref"][2:].split("/"):
        obj = obj[k]
    return obj


def examples(spec, name, ops):
    for route, group in spec["paths"].items():
        for method, op in group.items():
            if method == "parameters":
                continue
            builder = ops[(name, method.upper(), route)]
            for code, response in op["responses"].items():
                if not code.startswith("2"):
                    continue
                media = resolve(spec, response).get("content", {}).get("application/json", {})
                for i, payload in enumerate(media.get("examples", {}).values()):
                    raw = synthetic(resolve(spec, payload)["value"])
                    text = json.dumps(raw, ensure_ascii=False, separators=(",", ":"))
                    if '"#' in text:
                        raise ValueError("unexpected raw-string delimiter")
                    yield f'''test "{builder} shape {code} {i}" {{
    let _ = {builder}.decode(fixture(r#"{text}"#))?
}}'''


if __name__ == "__main__":
    pins = json.loads((ROOT / "docs/upstream.json").read_text())["specs"]
    rows = json.loads((ROOT / "docs/coverage.json").read_text())
    builders = {(x["api"], x["method"], x["path"]): x["builder"] for x in rows}
    tests = []
    for name, pin in pins.items():
        raw = (Path(sys.argv[1]) / f"{name}.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin["sha256"]:
            sys.exit(f"Unexpected input digest for {name}")
        tests.extend(examples(json.loads(raw), name.replace("-", "_"), builders))
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "consumer"
        subprocess.run([ROOT / "scripts/new-consumer", target], check=True)
        probe = target / "sdk/shape_probe_tests.blood"
        probe.write_text("namespace alpaca.contracts\n\n" + "\n\n".join(tests) + "\n")
        print(f"Checking {len(tests)} sanitized shapes", flush=True)
        sys.exit(subprocess.call(["blood", "test", "sdk/shape_probe_tests.blood", "--frozen"], cwd=target))
