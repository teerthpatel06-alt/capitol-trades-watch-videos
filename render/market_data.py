"""Build the data part of a market open / close spec from free Yahoo Finance data,
the same endpoints and User-Agent the day-trader-skill tools use.

  python3 market_data.py open  > /tmp/data.json
  python3 market_data.py close > /tmp/data.json

Prints JSON with: indices (with spark), spy (5-min bars + prev close), gainers, losers.
Hook text, headlines (trader-news), opening-range breakouts (trader-scanner orb)
and "watch" items are added afterwards by the person/agent writing spec.json.
"""
import json, sys, time, urllib.request

UA = "Mozilla/5.0 (compatible; day-trader-skill/2.0; +https://github.com/Jakeschincariol/day-trader-skill)"
HOSTS = ("https://query2.finance.yahoo.com", "https://query1.finance.yahoo.com")
INDICES = [("S&P 500", "^GSPC"), ("Nasdaq", "^IXIC"), ("Dow", "^DJI"), ("Russell 2000", "^RUT")]


def get(path):
    last = None
    for h in HOSTS:
        try:
            req = urllib.request.Request(h + path, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # try the other host
            last = e
            time.sleep(1)
    raise RuntimeError(f"Yahoo request failed: {path}: {last}")


def chart(sym, interval='5m', rng='1d'):
    q = urllib.request.quote(sym)
    j = get(f"/v8/finance/chart/{q}?range={rng}&interval={interval}&includePrePost=false")
    r = j['chart']['result'][0]
    meta = r['meta']
    qd = r['indicators']['quote'][0]
    bars = []
    for o, h, l, c, v in zip(qd['open'], qd['high'], qd['low'], qd['close'], qd['volume']):
        if None not in (o, h, l, c):
            bars.append([round(o, 4), round(h, 4), round(l, 4), round(c, 4), v or 0])
    prev = meta.get('chartPreviousClose') or meta.get('previousClose')
    return meta, bars, prev


def screener(scr, n=5):
    j = get(f"/v1/finance/screener/predefined/saved?scrIds={scr}&count=25")
    out = []
    for q in j['finance']['result'][0]['quotes']:
        price = q.get('regularMarketPrice')
        mcap = q.get('marketCap') or 0
        if price is None or price < 5 or mcap < 2e9:       # skip penny stocks and tiny caps
            continue
        out.append({"sym": q['symbol'], "name": q.get('shortName') or q.get('longName') or q['symbol'],
                    "chg_pct": round(q.get('regularMarketChangePercent', 0), 2), "price": round(price, 2)})
        if len(out) >= n:
            break
    return out


def main(kind):
    indices = []
    for name, sym in INDICES:
        meta, bars, prev = chart(sym)
        last = meta.get('regularMarketPrice') or (bars[-1][3] if bars else None)
        indices.append({"name": name, "sym": sym, "last": round(last, 2),
                        "chg_pct": round((last - prev) / prev * 100, 2), "spark": [b[3] for b in bars],
                        "as_of": meta.get('regularMarketTime')})
    meta, bars, prev = chart('SPY')
    out = {"kind": kind, "indices": indices,
           "spy": {"sym": "SPY", "bars": bars, "or_bars": 3, "prev_close": prev, "as_of": meta.get('regularMarketTime')},
           "gainers": screener('day_gainers'), "losers": screener('day_losers'),
           "most_active": screener('most_actives')}
    print(json.dumps(out))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'close')
