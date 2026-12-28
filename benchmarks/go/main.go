package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"github.com/alpacahq/alpaca-trade-api-go/v3/alpaca"
	"github.com/alpacahq/alpaca-trade-api-go/v3/marketdata"
	"github.com/alpacahq/alpaca-trade-api-go/v3/marketdata/stream"
	"github.com/shopspring/decimal"
	"os"
	"time"
)

func must(err error) {
	if err != nil {
		panic(err)
	}
}

func read(file string) []byte {
	data, err := os.ReadFile(file)
	must(err)
	return data
}

func order() []byte {
	qty := decimal.RequireFromString("5")
	limit := decimal.RequireFromString("123.45")
	req := alpaca.PlaceOrderRequest{Symbol: "SYN", Qty: &qty, LimitPrice: &limit, Type: "limit", Side: "buy", TimeInForce: "day", ClientOrderID: "bench"}
	data, err := json.Marshal(req)
	must(err)
	return data
}

func projection(page, frame []byte) string {
	var response struct {
		Bars map[string][]marketdata.Bar `json:"bars"`
	}
	must(json.Unmarshal(page, &response))
	var trade stream.Trade
	dispatch := stream.OfflineDispatcher(func(t stream.Trade) {
		if trade.Symbol == "" {
			trade = t
		}
	})
	must(dispatch(frame))
	data, err := json.Marshal(map[string]any{
		"bar": response.Bars["SYN"][0], "symbol": trade.Symbol,
		"trade": map[string]any{
			"i": trade.ID, "p": trade.Price, "x": trade.Exchange, "s": trade.Size,
			"t": trade.Timestamp, "z": trade.Tape, "c": trade.Conditions,
		},
	})
	must(err)
	return string(data)
}

func main() {
	if len(os.Args) > 1 {
		return
	}
	pages := bytes.Split(read("build/pages.ndjson"), []byte("\n"))
	frame := read("benchmarks/fixtures/trades.msgpack")
	page := func(i int) int {
		var p struct {
			Bars  map[string][]marketdata.Bar `json:"bars"`
			Token string                      `json:"next_page_token"`
		}
		must(json.Unmarshal(pages[i], &p))
		if (i != 63 && p.Token != fmt.Sprintf("opaque+/%d=", i+1)) || (i == 63 && p.Token != "") {
			panic("cursor")
		}
		sum := 0
		for _, rows := range p.Bars {
			sum += len(rows)
		}
		return sum
	}
	total := 0
	dispatch := stream.OfflineDispatcher(func(t stream.Trade) { total += int(t.ID) })
	fmt.Println(string(order()))
	fmt.Println(projection(pages[0], frame))
	for _, kind := range []string{"json", "request", "pages", "stream"} {
		for trial := 0; trial < 30; trial++ {
			start := time.Now()
			total = 0
			switch kind {
			case "json":
				for range 8 {
					total += page(0)
				}
			case "pages":
				for i := range 64 {
					total += page(i)
				}
			case "request":
				for range 256 {
					total += len(order())
				}
			case "stream":
				for range 16 {
					must(dispatch(frame))
				}
			}
			elapsed := time.Since(start).Nanoseconds()
			if trial >= 5 {
				fmt.Println(kind, elapsed, total)
			}
		}
	}
}
