"""Report which daily GIM products exist in the UPC-IonSAT archive."""
from __future__ import annotations
import datetime as dt, json, re, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

BASE = "https://chapman.upc.es/irtg/.ionex"
PAT = re.compile(r'href="([a-z0-9]{4})\d{3}0\.\d{2}i\.Z"')

def scan(day: dt.date):
    doy = day.timetuple().tm_yday
    url = f"{BASE}/{day.year}/{doy:03d}/"
    try:
        with urlopen(Request(url, headers={"User-Agent": "tec-forecast/1.0"}), timeout=40) as r:
            html = r.read().decode("utf-8", "replace")
        return day, sorted(set(PAT.findall(html)))
    except Exception:
        return day, []

def main():
    start = dt.date.fromisoformat(sys.argv[1]); end = dt.date.fromisoformat(sys.argv[2])
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    out = {}
    with ThreadPoolExecutor(max_workers=16) as pool:
        for day, prods in pool.map(scan, days):
            out[day.isoformat()] = prods
    json.dump(out, open("data/archive_scan.json", "w"))
    months = defaultdict(lambda: defaultdict(int))
    for d, prods in out.items():
        m = d[:7]
        for p in prods:
            months[m][p] += 1
    allp = sorted({p for prods in out.values() for p in prods})
    print("month    days " + " ".join(f"{p:>5}" for p in allp))
    for m in sorted(months):
        nd = sum(1 for d in out if d.startswith(m))
        print(f"{m} {nd:5d} " + " ".join(f"{months[m].get(p,0):5d}" for p in allp))

if __name__ == "__main__":
    main()
