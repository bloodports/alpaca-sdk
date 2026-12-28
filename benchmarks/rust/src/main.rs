//! Offline comparison only. No credentials, network client or async runtime.
use apca::api::v2::order::{Amount, CreateReqInit, Side, Type};
use apca::data::v2::{bars::Bar, stream::Trade};
use chrono::{DateTime, Utc};
use num_decimal::Num;
use serde::Deserialize;
use serde_json::{json, Number};
use std::{collections::HashMap, fs, hint::black_box, time::Instant};

// apca models single-symbol bars without n. Retain the count on each bar.
#[derive(Deserialize)]
struct Row {
    #[serde(flatten)]
    bar: Bar,
    n: u64,
}

#[derive(Deserialize)]
struct Page {
    bars: HashMap<String, Vec<Row>>,
    next_page_token: Option<String>,
}

fn page(bytes: &[u8], index: usize) -> usize {
    let response: Page = serde_json::from_slice(bytes).unwrap();
    let expected = (index != 63).then(|| format!("opaque+/{}=", index + 1));
    assert_eq!(response.next_page_token, expected);
    response.bars.values().map(Vec::len).sum()
}

fn order() -> String {
    let request = CreateReqInit {
        type_: Type::Limit,
        limit_price: Some(Num::new(12345, 100)),
        client_order_id: Some("bench".into()),
        ..Default::default()
    }
    .init("SYN", Side::Buy, Amount::quantity(5));
    serde_json::to_string(&request).unwrap()
}

// apca's stream expects a textual timestamp. The fixture uses MessagePack
// timestamp extensions, so translate the timestamp before building the SDK trade.
#[derive(Deserialize)]
#[serde(rename = "_ExtStruct")]
struct Timestamp((i8, serde_bytes::ByteBuf));

impl Timestamp {
    fn utc(self) -> DateTime<Utc> {
        let (tag, bytes) = self.0;
        assert_eq!(tag, -1);
        let (secs, nanos) = match bytes.len() {
            4 => (u32::from_be_bytes(bytes[..].try_into().unwrap()) as i64, 0),
            8 => {
                let v = u64::from_be_bytes(bytes[..].try_into().unwrap());
                ((v & 0x3_ffff_ffff) as i64, (v >> 34) as u32)
            }
            12 => (
                i64::from_be_bytes(bytes[4..].try_into().unwrap()),
                u32::from_be_bytes(bytes[..4].try_into().unwrap()),
            ),
            _ => panic!("invalid timestamp length"),
        };
        assert!(nanos < 1_000_000_000);
        DateTime::from_timestamp(secs, nanos).unwrap()
    }
}

#[derive(Deserialize)]
struct WireTrade {
    #[serde(rename = "T")]
    kind: String,
    #[serde(rename = "S")]
    symbol: String,
    i: u64,
    p: Num,
    s: Num,
    t: Timestamp,
    x: String,
    c: Vec<String>,
    z: String,
}

struct Tick {
    trade: Trade,
    exchange: String,
    conditions: Vec<String>,
    tape: String,
}

fn dispatch(frame: &[u8], mut accept: impl FnMut(Tick)) {
    // Decode prices and sizes as numeric scalars, not num-decimal's binary ratios.
    let mut de = rmp_serde::Deserializer::from_read_ref(frame).with_human_readable();
    for row in Vec::<WireTrade>::deserialize(&mut de).unwrap() {
        assert_eq!(row.kind, "t");
        accept(Tick {
            trade: Trade {
                symbol: row.symbol,
                trade_id: row.i,
                trade_price: row.p,
                trade_size: row.s,
                timestamp: row.t.utc(),
            },
            exchange: row.x,
            conditions: row.c,
            tape: row.z,
        });
    }
}

fn number(n: &Num) -> Number {
    n.to_string().parse().unwrap()
}

fn projection(raw: &[u8], frame: &[u8]) -> serde_json::Value {
    let response: Page = serde_json::from_slice(raw).unwrap();
    let row = &response.bars["SYN"][0];
    let b = &row.bar;
    let mut ticks = Vec::new();
    dispatch(frame, |tick| ticks.push(tick));
    assert_eq!(ticks.len(), 64);
    for (i, tick) in ticks.iter().enumerate() {
        assert_eq!(tick.trade.trade_id, 1000 + i as u64);
        assert_eq!(
            tick.trade.timestamp.timestamp_subsec_nanos(),
            i as u32 * 1_000_001
        );
    }
    let first = &ticks[0];
    let t = &first.trade;
    json!({"bar":{"t":b.time,"o":number(&b.open),"h":number(&b.high),"l":number(&b.low),
            "c":number(&b.close),"v":b.volume,"vw":number(&b.weighted_average),"n":row.n},
        "symbol":t.symbol,"trade":{"i":t.trade_id,"p":number(&t.trade_price),
            "s":number(&t.trade_size),"t":t.timestamp,"x":first.exchange,
            "z":first.tape,"c":first.conditions}})
}

fn main() {
    if std::env::args().nth(1).is_some() {
        return;
    }
    let file = fs::read("build/pages.ndjson").unwrap();
    let pages: Vec<_> = file.split(|b| *b == b'\n').collect();
    assert_eq!(pages.len(), 64);
    let frame = fs::read("benchmarks/fixtures/trades.msgpack").unwrap();
    println!("{}", order());
    println!("{}", projection(pages[0], &frame));
    for kind in ["json", "request", "pages", "stream"] {
        for trial in 0..30 {
            let start = Instant::now();
            let mut total = 0;
            match kind {
                "json" => {
                    for _ in 0..8 {
                        total += page(pages[0], 0);
                    }
                }
                "request" => {
                    for _ in 0..256 {
                        total += black_box(order()).len();
                    }
                }
                "pages" => {
                    for (i, bytes) in pages.iter().enumerate() {
                        total += page(bytes, i);
                    }
                }
                "stream" => {
                    for _ in 0..16 {
                        dispatch(&frame, |tick| {
                            total += black_box(tick).trade.trade_id as usize
                        });
                    }
                }
                _ => unreachable!(),
            }
            let ns = start.elapsed().as_nanos();
            if trial >= 5 {
                println!("{kind} {ns} {total}");
            }
        }
    }
}
