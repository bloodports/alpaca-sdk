"""Extract wire facts. No upstream prose, examples, or fixtures are distributed."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shape(s):
    out = {k: s[k] for k in ("type", "format", "enum", "required", "minimum", "maximum",
                              "minLength", "maxLength", "minItems", "maxItems", "nullable") if k in s}
    if "$ref" in s:
        out["ref"] = s["$ref"].split("/")[-1]
    if "properties" in s:
        out["fields"] = {k: shape(v) for k, v in s["properties"].items()}
    for key in ("allOf", "anyOf", "oneOf"):
        if key in s:
            out[key] = [shape(x) for x in s[key]]
    for key in ("items", "additionalProperties"):
        if isinstance(s.get(key), dict):
            out[key] = shape(s[key])
    return out


def snapshot(api, spec):
    def resolve(v):
        if "$ref" in v:
            ref = v["$ref"]
            v = spec
            for k in ref[2:].split("/"):
                v = v[k]
        return v

    def content(v):
        return {k: shape(t.get("schema", {})) for k, t in resolve(v).get("content", {}).items()}

    models = {k: shape(v) for k, v in spec["components"]["schemas"].items()}
    ops = []
    for path, group in spec["paths"].items():
        for method, item in group.items():
            if method == "parameters":
                continue
            params = {}
            for param in group.get("parameters", []) + item.get("parameters", []):
                x = resolve(param)
                params[x["name"]] = dict(location=x["in"], required=x.get("required", False),
                                         **shape(x.get("schema", {})))
                if "explode" in x:
                    params[x["name"]]["explode"] = x["explode"]
            notes = []
            for key in re.findall(r"{(.*?)}", path):
                if key not in params:
                    notes.append(f"{key} inferred from route template")
                    params[key] = dict(location="path", type="string", required=True)
            responses = {status: content(r) for status, r in item["responses"].items()}
            body = resolve(item.get("requestBody", {}))
            if "servers" in item or "servers" in group:
                notes.append("Uses stream.data host")
            ops.append(dict(id=item["operationId"], method=method.upper(), path=path, params=params,
                            request=content(body), body_required=body.get("required", False),
                            responses=responses, notes=notes, **({"deprecated": True} if item.get("deprecated") else {})))
    return dict(schemas=models, operations=ops)


if __name__ == "__main__":
    for api, pin in json.loads((ROOT / "docs/upstream.json").read_text())["specs"].items():
        data = (Path(sys.argv[1]) / f"{api}.json").read_bytes()
        if hashlib.sha256(data).hexdigest() != pin["sha256"]:
            sys.exit(f"Unpinned {api} specification")
        dest = ROOT / "spec" / f"{api}.json"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(json.dumps(snapshot(api, json.loads(data)), separators=(",", ":")) + "\n")
