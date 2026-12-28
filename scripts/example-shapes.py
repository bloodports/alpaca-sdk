"""Audit operations and probe pinned success example shapes without storing upstream examples in the SDK."""
import hashlib
import json
import re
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


def audit(document, family, rows):
    """Compare the actual Blood declarations to raw OpenAPI, without the generator or snapshot."""
    source = (ROOT / "sdk/generated" / f"{family}.blood").read_text()
    cases = (ROOT / "sdk/generated" / f"{family}_tests.blood").read_text()
    count = 0
    for path, group in document["paths"].items():
        for verb, operation in group.items():
            if verb == "parameters":
                continue
            row = rows.pop((family, verb.upper(), path))
            name = row["builder"].split(".")[-1]
            ident = operation["operationId"]
            body = source.split(f"pub fn {name}.request(", 1)[1].split("\n}", 1)[0]
            test = cases.split(f'test "{family} {ident} wire" {{', 1)[1].split("\n}", 1)[0]
            template = re.search(r'path: "([^"]+)"', body)[1]
            # The pinned path names all map directly to Blood identifiers. An upstream
            # keyword or naming change should force review of this comparison.
            template = re.sub(r'\$\{alpaca\.core\.segment\(p\.(\w+)\)\?\}', r'{\1}', template)
            if (template != path or row["operation"] != ident or f"method: .{verb.title()}," not in body
                    or row["builder"] not in test or f"assert op.method is .{verb.title()}" not in test):
                raise ValueError(f"Route or contract mismatch for {family}.{ident}")
            params = [resolve(document, p) for p in group.get("parameters", []) + operation.get("parameters", [])]
            for location, method in (("query", "param"), ("header", "header")):
                expected = {p["name"] for p in params if p["in"] == location}
                emitted = set(re.findall(r'r\.' + method + r'\("([^"]+)"', body))
                if expected != emitted:
                    raise ValueError(f"{family}.{ident} {location} differs by {expected ^ emitted}")
            success = {status for status in operation["responses"] if status.startswith("2") or status == "301"}
            if set(row["success"]) != success or ("requestBody" in operation) != ("r.body = .Some(" in body):
                raise ValueError(f"Body or status mismatch for {family}.{ident}")
            count += 1
    return count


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
    remaining = {(x["api"], x["method"], x["path"]): x for x in rows}
    tests = []
    operations = 0
    for name, pin in pins.items():
        raw = (Path(sys.argv[1]) / f"{name}.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin["sha256"]:
            sys.exit(f"Unexpected input digest for {name}")
        document = json.loads(raw)
        family = name.replace("-", "_")
        operations += audit(document, family, remaining)
        tests.extend(examples(document, family, builders))
    if remaining or len(rows) != operations:
        sys.exit("Unexpected coverage rows outside the pinned specifications")
    print(f"Audited {operations} operations against raw OpenAPI", flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "consumer"
        subprocess.run([ROOT / "scripts/new-consumer", target], check=True)
        probe = target / "sdk/shape_probe_tests.blood"
        probe.write_text("namespace alpaca.contracts\n\n" + "\n\n".join(tests) + "\n")
        print(f"Checking {len(tests)} sanitized shapes", flush=True)
        sys.exit(subprocess.call(["blood", "test", "sdk/shape_probe_tests.blood", "--frozen"], cwd=target))
