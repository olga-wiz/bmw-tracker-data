"""Holt BMW-Kurse (Xetra, BMW.DE) und schreibt prices.json."""
import json, sys, time, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

BASIS = "https://query1.finance.yahoo.com/v8/finance/chart/BMW.DE?"


def abruf(parameter):
    for versuch in range(3):
        try:
            req = urllib.request.Request(BASIS + parameter, headers={"User-Agent": "Mozilla/5.0"})
            return json.load(urllib.request.urlopen(req, timeout=30))["chart"]["result"][0]
        except Exception as ex:
            print("Abruf fehlgeschlagen:", ex)
            if versuch == 2:
                sys.exit(1)
            time.sleep(20)


def kerzen(res):
    q = res["indicators"]["quote"][0]
    for t, o, h, l, c, v in zip(res["timestamp"], q["open"], q["high"], q["low"], q["close"], q["volume"]):
        if None not in (o, h, l, c):
            yield t, round(o, 2), round(h, 2), round(l, 2), round(c, 2), int(v or 0)


tz = ZoneInfo("Europe/Berlin")
tag = lambda t: datetime.fromtimestamp(t, tz).strftime("%Y-%m-%d")
tage = abruf("range=1y&interval=1d")
series = {tag(t): {"date": tag(t), "open": o, "high": h, "low": l, "close": c, "volume": v}
          for t, o, h, l, c, v in kerzen(tage)}
intraday = [list(k) for k in kerzen(abruf("range=5d&interval=5m"))]
meta = tage["meta"]
if len(series) < 20 or not intraday:
    sys.exit("zu wenige Kurse")
json.dump({
    "symbol": "BMW.DE", "currency": meta["currency"], "source": "Yahoo Finance",
    "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "price": round(meta["regularMarketPrice"], 2), "priceTime": meta["regularMarketTime"],
    "series": [series[d] for d in sorted(series)],
    "intraday": intraday,
}, open("prices.json", "w"), separators=(",", ":"))
print(len(series), "Tage,", len(intraday), "5-Min-Kerzen, letzter Kurs", meta["regularMarketPrice"])
