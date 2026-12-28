// Use the official TypeScript build and its pinned MessagePack dependency.
const fs = require('node:fs');
const { createRequire } = require('node:module');
const { hrtime } = require('node:process');
const root = process.env.ALPACA_REFS + '/alpaca-trade-api-js';
const sdk = require(root + '/dist/index.js');
const { decode } = createRequire(root + '/package.json')('@msgpack/msgpack');
if (process.argv.length > 2) process.exit(0);

const pages = fs.readFileSync('build/pages.ndjson', 'utf8').split('\n');
const frame = fs.readFileSync('benchmarks/fixtures/trades.msgpack');

function order() {
    const req = sdk.orders.buildLimitOrder({
        symbol: 'SYN', side: 'buy', qty: '5', limitPrice: '123.45', clientOrderId: 'bench',
    });
    return JSON.stringify(sdk.trading.CreateOrderRequestToJSON(req));
}

function page(i) {
    const p = sdk.marketData.StockBarsRespFromJSON(JSON.parse(pages[i]));
    if ((p.nextPageToken ?? null) !== (i === 63 ? null : 'opaque+/' + (i + 1) + '=')) {
        throw Error('cursor');
    }
    return Object.values(p.bars).reduce((sum, rows) => sum + rows.length, 0);
}

function dispatch() {
    let sum = 0;
    for (const trade of decode(frame)) {
        if (trade.T === 't') sum += sdk.streaming.mapTrade(trade).id;
    }
    return sum;
}

function projection() {
    const b = sdk.marketData.StockBarsRespFromJSON(JSON.parse(pages[0])).bars.SYN[0];
    const t = sdk.streaming.mapTrade(decode(frame)[0]);
    return {
        bar: b, symbol: t.symbol,
        trade: { i: t.id, p: t.price, x: t.exchange, t: t.timestamp, s: t.size, z: t.tape, c: t.conditions },
    };
}

console.log(order());
console.log(JSON.stringify(projection()));
for (const [kind, n, job] of [
    ['json', 8, () => page(0)], ['request', 256, () => order().length],
    ['pages', 64, page], ['stream', 16, dispatch],
]) {
    for (let trial = 0; trial < 30; ++trial) {
        const start = hrtime.bigint();
        let result = 0;
        for (let i = 0; i < n; ++i) result += job(i);
        const elapsed = hrtime.bigint() - start;
        if (trial >= 5) console.log(kind, Number(elapsed), result);
    }
}
