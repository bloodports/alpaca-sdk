"""Render the benchmark cards from validated Blacksmith reports and outlined IBM Plex Mono."""

import argparse
import html
import json
import subprocess
from base64 import b64encode
from math import log10
from pathlib import Path
from statistics import median

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

repo = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--fonts", type=Path, required=True, help="Directory with IBMPlexMono-{Regular,SemiBold}.ttf"
)
parser.add_argument("--runtime", type=Path, default=repo / "benchmarks/extended")
parser.add_argument("--builds", type=Path, default=repo / "benchmarks")
parser.add_argument("--output", type=Path, default=repo / "build/cards")
args = parser.parse_args()
args.output.mkdir(exist_ok=True, parents=True)
art = repo / "assets"
fonts = args.fonts
data = args.runtime
r = json.loads((data / "results.json").read_text())
assert r["rounds"] in (5, 15) and r["samples"] == 25
assert "AMD EPYC" in r["host"]["cpu"] and r["commit"]
names = ["Blood", "Go", "Rust", "TypeScript", "alpaca-py"]


def cells(report, label):
    (row,) = (line for line in report.splitlines() if line.startswith(f"| {label} |"))
    return [cell.strip() for cell in row.strip("|").split("|")]


def rates(k):
    d = {}
    for n in names:
        key = "typed_stream" if k == "stream" and n == "Blood" else k
        ts = [t for run in r["runs"] if run["sdk"] == n for t in run["elapsed_ns"][key]]
        assert len(ts) == r["rounds"] * 25
        d[n] = 1e9 * r["units_per_sample"][key] / median(ts)
        row = cells((data / "RESULTS.md").read_text(), f"{n} | {key}")
        assert row[5] == f"{d[n]:,.0f}"
    return d


R = "#DC1F3A"
W = "#E3E1DD"
B = "#090909"
G = "#AAAAAA"
D = "#393939"
K = "#000000"
f = [TTFont(fonts / ("IBMPlexMono-" + n + ".ttf")) for n in ("Regular", "SemiBold")]
war = b64encode((art / "illustration/alpaca-liquid-1254x1254.png").read_bytes()).decode()
out = []


def add(x):
    out.append(x)


def rect(x, y, w, h, c):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')


def text(x, y, t, z, c=W, b=0, space=0, anchor="start"):
    font = f[b]
    scale = z / font["head"].unitsPerEm
    glyphs = font.getGlyphSet()
    pen = SVGPathPen(glyphs)
    dx = 0
    for a in t:
        g = glyphs[font.getBestCmap()[ord(a)]]
        g.draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)))
        dx += g.width + space / scale
    width = dx * scale - space
    left = x - {"start": 0, "end": width, "middle": width / 2}[anchor]
    add(
        f'<path aria-label="{html.escape(t)}" fill="{c}" transform="translate({left:.4f} {y}) scale({scale} {-scale})" d="{pen.getCommands()}"/>'
    )
    return width


def group(n):
    add(f'<g inkscape:groupmode="layer" inkscape:label="{n}">')


def end():
    add("</g>")


def start(w, h, desc):
    out.clear()
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>bloodports / alpaca sdk</title><desc>{desc}</desc>'
    )
    add(
        """<defs><linearGradient id="fade" x2="0%" y2="100%"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient></defs>"""
    )
    group("ink")
    rect(0, 0, w, h, B)
    end()


def photo(x, y, size):
    add(f'<image x="{x}" y="{y}" width="{size}" height="{size}" xlink:href="data:image/png;base64,{war}"/>')
    rect(x, y + size * 0.8, size, size * 0.2 + 1, "url(#fade)")


def logo(x, y, width):
    v = (art / "ecosystem-dark.svg").read_text().split("</title>", 1)[1].split("</svg>")[0]
    add(f'<g transform="translate({x} {y}) scale({width / 828})">{v}</g>')


def url(x, y, z):
    text(x - 14 - z * 0.63, y, "bloodports.org", z, W, 1, -0.8, "end")
    rect(x - z * 0.51, y - z * 0.70, z * 0.47, z * 0.76, R)


def num(v):
    return f"{v / 1e6:.2f}M" if v >= 1e6 else f"{v / 1e3:.0f}k"


def bar(x, y, w, h, frac, c):
    rect(x, y, w, h, "#202020")
    rect(x, y, w * frac, h, c)


def save(name):
    add("</svg>")
    path = args.output / (name + ".svg")
    path.write_text("\n".join(out))
    subprocess.run(["inkscape", str(path), "-w", "1800", "-o", str(path.with_suffix(".png"))], check=True)


def footer(method, host):
    compiler, version, *_ = host["blood"].split()
    assert compiler == "blood"
    group("method")
    text(59, 1383, method, 37, G, 0, -1.35)
    text(59, 1453, f"blood {version} · Blacksmith / AMD EPYC", 32, G, 0, -1)
    url(1140, 1453, 35)
    end()


def header(title, a, b, size=116):
    start(1200, 1500, title)
    group("warrior")
    rect(0, 0, 1200, 468, K)
    photo(683, 0, 466)
    end()
    group("identity")
    logo(62, 55, 559)
    text(55, 244, a, size, W, 1, -size * 0.06)
    text(55, 365, b, size, R, 1, -size * 0.06)
    end()
    group("structure")
    rect(0, 467, 1200, 2, D)
    rect(60, 891, 1080, 2, D)
    rect(60, 1312, 1080, 2, D)
    end()


def panel(x, y, k, title, unit):
    d = rates(k)
    group(title)
    text(x, y, title, 41, W, 1, -2)
    text(x, y + 44, unit, 32, G, 0, -1.4)
    for j, n in enumerate(names):
        v = d[n]
        show = {"alpaca-py": "Python"}.get(n, n)
        yy = y + 101 + j * 54
        text(x, yy, show, 33, W if j == 0 else "#CECDCB", 1 if j == 0 else 0, -1.55)
        bar(x + 201, yy - 23, 172, 23, v / max(d.values()), R if j == 0 else G)
        text(x + 505, yy, num(v), 37, W, 1, -2, "end")
    end()


def throughput():
    header(
        "Offline Alpaca SDK benchmarks. Median throughput on one logical AMD EPYC CPU for five SDKs. Synthetic payloads.",
        "five SDKs.",
        "one CPU.",
    )
    rect(600, 514, 2, 340, D)
    rect(600, 935, 2, 340, D)
    panel(60, 536, "stream", "MessagePack", "typed trades/s")
    panel(636, 536, "request", "order encoding", "orders/s")
    panel(60, 957, "json", "JSON decoding", "bars/s")
    panel(636, 957, "pages", "pagination", "bars/s")
    footer(f"offline medians · {r['rounds']} processes per SDK", r["host"])
    save("alpaca-benchmarks")


def resources():
    report = (data / "RESULTS.md").read_text()
    rows = []
    for n in names:
        runs = [z for z in r["runs"] if z["sdk"] == n]
        assert len(runs) == r["rounds"]
        mem = median(z["peak_rss_kib"] for z in runs) / 1024
        ms = median(z["startup_ns"] for z in runs) / 1e6
        assert f"| {n} | {ms:.3f} | {mem:.2f} |" in report
        rows.append(("Python" if n == "alpaca-py" else n, mem, ms))
    header(
        "Peak resident memory for the workload and startup of an empty runner including imports. "
        + " ".join(f"{n} {m:.2f} MiB, {t:.3f} ms." for n, m, t in rows),
        "peak memory.",
        "startup time.",
        98,
    )
    group("memory")
    text(60, 540, "peak RSS", 47, W, 1, -2)
    text(1140, 540, "full workload · MiB", 33, G, 0, -1, "end")
    left = 334
    right = 896
    width = right - left
    for i, (n, m, t) in enumerate(rows):
        y = 614 + i * 59
        text(60, y, n, 40, W if not i else "#CECDCB", 1 if not i else 0, -1.7)
        bar(left, y - 30, width, 29, m / max(100, max(x[1] for x in rows)), R if not i else G)
        text(1140, y, f"{m:.2f}", 42, W, 1, -1.9, "end")
    end()
    group("startup")
    text(60, 960, "process startup", 47, W, 1, -2)
    text(1140, 960, "incl. imports · ms", 33, G, 0, -1, "end")
    text(60, 1009, "log scale", 26, G, 0, -1)
    for j, label in enumerate(["0.1", "1", "10", "100", "1,000"]):
        x = left + width * j / 4
        rect(x - 1, 1020, 2, 260, D)
        text(x, 1009, label, 26, G, 0, -1, "middle")
    for i, (n, m, t) in enumerate(rows):
        y = 1053 + i * 56
        text(60, y, n, 40, W if not i else "#CECDCB", 1 if not i else 0, -1.7)
        rect(left, y - 15, width, 2, D)
        assert 0.1 <= t <= 1000
        x = left + width * (log10(t) + 1) / 4
        col = R if not i else G
        add(f'<circle cx="{x}" cy="{y - 14}" r="13" fill="{col}"/>')
        text(1140, y, f"{t:.3f}", 42, W, 1, -1.9, "end")
    end()
    footer(f"offline medians · {r['rounds']} processes per SDK", r["host"])
    save("alpaca-memory-startup")


def developer():
    root = args.builds
    data = json.loads((root / "builds.json").read_text())
    report = (root / "BUILDS.md").read_text()
    assert data["trials"] == 3 and "AMD EPYC" in data["host"]["cpu"] and data["commit"]
    langs = ("Blood", "Go", "Rust")

    def chart(x, y, title, unit, key, divisor, decimals):
        group(title)
        text(x, y, title, 44, W, 1, -2)
        text(x, y + 47, unit, 33, G, 0, -1.45)
        vals = []
        for n in langs:
            raw = [run[key] for run in data["runs"] if run["sdk"] == n]
            assert len(raw) == data["trials"]
            v = median(raw)
            column = ("clean_ns", "unchanged_ns", "edit_ns", "edit_disk_bytes").index(key) + 1
            shown = f"{v / 1e9:.3f}" if key.endswith("_ns") else f"{v / 2**20:.2f}"
            assert cells(report, n)[column] == shown
            vals.append(v / divisor)
        for j, (n, v) in enumerate(zip(langs, vals)):
            yy = y + 132 + j * 83
            text(x, yy, n, 41, W if not j else "#CECDCB", 1 if not j else 0, -1.6)
            bar(x + 140, yy - 30, 199, 30, v / max(vals), R if not j else G)
            text(x + 505, yy, f"{v:.{decimals}f}", 43, W, 1, -2.1, "end")
        end()

    header(
        "Median build times and disk usage of three native Alpaca SDK benchmark programs, with dependencies downloaded.",
        "build time.",
        "disk usage.",
        109,
    )
    rect(600, 514, 2, 340, D)
    rect(600, 935, 2, 340, D)
    chart(60, 540, "clean build", "empty cache · s", "clean_ns", 1e9, 2)
    chart(636, 540, "rebuild", "no changes · ms", "unchanged_ns", 1e6, 0)
    chart(60, 961, "one-line edit", "rebuild · ms", "edit_ns", 1e6, 0)
    chart(636, 961, "disk usage", "cache + output · MiB", "edit_disk_bytes", 2**20, 1)
    cpus = len(data["host"]["logical_cpus"])
    footer(f"dev builds · median of {data['trials']} trials · {cpus} CPUs", data["host"])
    save("alpaca-builds")


if __name__ == "__main__":
    throughput()
    resources()
    developer()
