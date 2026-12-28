"""Offline reproducibility, scope and source hygiene gate. Never rewrite the checkout."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
# Git dependencies fetch the sdk subdirectory. Keep its license self-contained.
if (root / "sdk/LICENSE").read_bytes() != (root / "LICENSE").read_bytes():
    sys.exit("Keep sdk/LICENSE identical to the repository LICENSE")
with tempfile.TemporaryDirectory() as scratch:
    out = Path(scratch)
    (out / "scripts").mkdir()
    (out / "sdk").mkdir()
    (out / "docs").mkdir()
    shutil.copy(root / "docs/capabilities.json", out / "docs")
    shutil.copytree(root / "spec", out / "spec")
    shutil.copy(root / "scripts/generate.py", out / "scripts")
    subprocess.run([sys.executable, str(out / "scripts/generate.py")], check=True)
    for folder in (root, out):
        for path in list((folder / "sdk/generated").glob("*.blood")) + [folder / "docs/coverage.json", folder / "docs/operations.md"]:
            rel = path.relative_to(folder)
            if (root / rel).read_bytes() != (out / rel).read_bytes():
                sys.exit(f"Stale generated file {rel}. Run python3 scripts/generate.py")
for folder in ("sdk", "examples", "benchmarks/blood"):
    for path in (root / folder).rglob("*.blood"):
        raw = path.read_text()
        if not raw.endswith("\n") or any(line.rstrip() != line or "\t" in line for line in raw.splitlines()):
            sys.exit(f"Whitespace or final newline in {path}")

ops = json.loads((root / "docs/coverage.json").read_text())
ids = {(op["api"], op["method"], op["path"]) for op in ops}
if len(ids) != 287 or len(ids) != len(ops):
    sys.exit("Unexpected or duplicate operation inventory")
if sum(op["format"] == "Events" for op in ops) != 15:
    sys.exit("Review changed SSE coverage")
print(f"Verified {len(ids)} operation contracts and generated sources")
