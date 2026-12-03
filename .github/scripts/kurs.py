"""Holt BMW-Kurse (Xetra, BMW.DE) und schreibt prices.json."""
import json, sys, time, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

URL = "https://query1.finance.yahoo.com/v8/finance/chart/BMW.DE?range=1y&interval=1d"

for versuch in range(3):
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        res = json.load(urllib.request.urlopen(req, timeout=30))["chart"]["result"][0]
        break
    except Exception as ex:
        print("Abruf fehlgeschlagen:", ex)
        if versuch == 2:
            sys.exit(1)
        time.sleep(20)

tz = ZoneInfo("Europe/Berlin")
tag = lambda t: datetime.fromtimestamp(t, tz).strftime("%Y-%m-%d")
meta = res["meta"]
series = {tag(t): round(c, 2) for t, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]) if c}
# laufender Handelstag: letzter Kurs statt fehlendem Schlusskurs
series[tag(meta["regularMarketTime"])] = round(meta["regularMarketPrice"], 2)
if len(series) < 20:
    sys.exit("zu wenige Kurse")
json.dump({
    "symbol": "BMW.DE", "currency": meta["currency"], "source": "Yahoo Finance",
    "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "price": round(meta["regularMarketPrice"], 2), "priceTime": meta["regularMarketTime"],
    "series": [{"date": d, "close": series[d]} for d in sorted(series)],
}, open("prices.json", "w"))
print(len(series), "Tage, letzter Kurs", meta["regularMarketPrice"])
