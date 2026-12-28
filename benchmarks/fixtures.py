"""Build deterministic offline candles and trade frames. Run from the checkout root."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import msgpack

out = Path("benchmarks/fixtures")
start = datetime(2026, 1, 2, 14, 30, tzinfo=timezone.utc)
symbols = ["SYN", "MOCK", "TEST", "DEMO"]


def candle(i, j):
    p = 11700 + (i * 37 + j * 29) % 500
    return dict(t=(start + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                o=p / 100, h=(p + 15) / 100, l=(p - 7) / 100, c=(p + 8) / 100,
                v=1500 + j + i, n=70 + i % 45, vw=(10 * p + 35) / 1000)


def page(k):
    bars = {s: [candle(k * 64 + i, j) for i in range(64)] for j, s in enumerate(symbols)}
    return json.dumps(dict(bars=bars, next_page_token=f"opaque+/{k+1}=" if k < 63 else None),
                      separators=(",", ":"))


Path("build").mkdir(exist_ok=True)
Path("build/pages.ndjson").write_text("\n".join(map(page, range(64))))
(out / "page.json").write_text(page(0))
trades = [dict(T="t", S=symbols[i % 4], i=1000 + i, x="V", p=118.25, s=100 + i,
               c=["@"], t=msgpack.Timestamp(1767364200, i * 1000001), z="C") for i in range(64)]
(out / "trades.msgpack").write_bytes(msgpack.packb(trades, use_bin_type=True))
