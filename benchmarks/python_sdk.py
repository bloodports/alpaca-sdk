"""Offline alpaca-py runner. No accounts or HTTP clients."""
import json
import sys
from pathlib import Path
from time import perf_counter_ns

import msgpack
from alpaca.data.live.websocket import DataStream
from alpaca.data.models.bars import BarSet
from alpaca.trading.requests import LimitOrderRequest

if len(sys.argv) > 1:
    raise SystemExit

pages = Path("build/pages.ndjson").read_bytes().splitlines()
frame = Path("benchmarks/fixtures/trades.msgpack").read_bytes()
# Exercise the pinned cast path without opening sockets or loading credentials.
stream = object.__new__(DataStream)
stream._raw_data = False


def order():
    req = LimitOrderRequest(symbol="SYN", qty=5, side="buy", time_in_force="day",
                            limit_price=123.45, client_order_id="bench")
    return json.dumps(req.to_request_fields(), separators=(",", ":"))


def page(i):
    raw = json.loads(pages[i])
    assert raw["next_page_token"] == (None if i == 63 else f"opaque+/{i+1}=")
    return sum(map(len, BarSet(raw["bars"]).data.values()))


def dispatch():
    return sum(stream._cast(t).id for t in msgpack.unpackb(frame) if t["T"] == "t")


def projection():
    b = BarSet(json.loads(pages[0])["bars"]).data["SYN"][0]
    t = stream._cast(msgpack.unpackb(frame)[0])
    return dict(bar=dict(o=b.open, h=b.high, l=b.low, c=b.close, n=b.trade_count,
                         v=b.volume, vw=b.vwap, t=b.timestamp.isoformat()),
                trade=dict(i=t.id, x=t.exchange, p=t.price, s=t.size, t=t.timestamp.isoformat(),
                           z=t.tape, c=t.conditions), symbol=t.symbol)


print(order())
print(json.dumps(projection(), separators=(",", ":")))
for kind, job in [
    ("json", lambda: sum(page(0) for _ in range(8))),
    ("request", lambda: sum(len(order()) for _ in range(256))),
    ("pages", lambda: sum(page(i) for i in range(64))),
    ("stream", lambda: sum(dispatch() for _ in range(16))),
]:
    for trial in range(30):
        start = perf_counter_ns()
        result = job()
        elapsed = perf_counter_ns() - start
        if trial >= 5:
            print(kind, elapsed, result)
