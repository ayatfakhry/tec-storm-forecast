"""Download daily global ionosphere maps (IONEX) for a date range.

Sources:

* ``--source irtg`` (v1 default): the UPC-IonSAT IRTG archive. That archive is
  run by the IGS real-time GIM working group; ``igs1`` there sits next to the
  real-time products ``irtg``, ``whu0``, ``cnes``, ``crtg`` and ``upc1`` and is
  NOT the IGS final combined GIM. Check the IONEX header of a downloaded file
  (``PGM / RUN BY / DATE`` and ``COMMENT`` lines) before describing it.
* ``--source code``: CODE products at AIUB, open HTTP, back to 1998:
  ``codg`` final maps and ``c1pg`` one-day predictions (the operational
  competitor in Liu et al. 2022). Short and long file names are both tried
  (IGSMAIL-8739: c1pg -> COD0OPSP0D_..._GIM.INX.gz).

The downloader is deliberately boring: one URL per day, three retries, a
fixed pool of workers, and a manifest of what succeeded and what did not.
Re-running it is cheap because existing files are skipped.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.error import URLError
from urllib.request import Request, urlopen

BASE_URL = "https://chapman.upc.es/irtg/.ionex"
CODE_URL = "http://ftp.aiub.unibe.ch/CODE"
PRODUCTS = ("igs1", "igs2", "whu0", "upc1", "cnes", "crtg", "codg", "c1pg")
CODE_LONG = {"codg": "COD0OPSFIN", "c1pg": "COD0OPSP0D"}


def candidates(day: dt.date, product: str) -> list[tuple[str, str]]:
    """(url, local file name) pairs to try, in order."""
    doy = day.timetuple().tm_yday
    yy = day.year % 100
    short = f"{product}{doy:03d}0.{yy:02d}i.Z"
    if product not in CODE_LONG:
        return [(f"{BASE_URL}/{day.year}/{doy:03d}/{short}", short)]
    long = f"{CODE_LONG[product]}_{day.year}{doy:03d}0000_01D_01H_GIM.INX.gz"
    base = f"{CODE_URL}/{day.year}"
    return [(f"{base}/{long}", long), (f"{base}/{short.upper()}", short.upper()),
            (f"{base}/{short}", short)]


def gim_url(day: dt.date, product: str) -> str:
    return candidates(day, product)[0][0]


def local_path(outdir: str, day: dt.date, product: str) -> str:
    return os.path.join(outdir, f"{day.year}", candidates(day, product)[0][1])


def fetch(day: dt.date, outdir: str, product: str, retries: int = 3) -> tuple[dt.date, str]:
    for url, name in candidates(day, product):
        path = os.path.join(outdir, f"{day.year}", name)
        if os.path.exists(path) and os.path.getsize(path) > 10_000:
            return day, "cached"
    status = "fail:no candidate"
    for url, name in candidates(day, product):
        status = fetch_one(url, os.path.join(outdir, f"{day.year}", name), retries)
        if status == "ok":
            return day, status
    return day, status


def fetch_one(url: str, path: str, retries: int = 3) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    last = ""
    for attempt in range(retries):
        try:
            req = Request(url, headers={"User-Agent": "tec-forecast/1.0"})
            with urlopen(req, timeout=45) as resp:
                payload = resp.read()
            if len(payload) < 5_000:
                last = f"short:{len(payload)}"
                time.sleep(2 * (attempt + 1))
                continue
            tmp = path + ".part"
            with open(tmp, "wb") as fh:
                fh.write(payload)
            os.replace(tmp, path)
            return "ok"
        except (URLError, OSError, TimeoutError) as exc:  # noqa: PERF203
            last = str(exc)
            if "404" in last:
                break
            time.sleep(2 * (attempt + 1))
    return f"fail:{last}"


def daterange(start: dt.date, end: dt.date):
    day = start
    while day <= end:
        yield day
        day += dt.timedelta(days=1)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", required=True, help="first day, YYYY-MM-DD")
    ap.add_argument("--end", required=True, help="last day, inclusive")
    ap.add_argument("--out", default="data/gim_raw")
    ap.add_argument("--product", default="igs1", choices=PRODUCTS)
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args(argv)

    start = dt.date.fromisoformat(args.start)
    end = dt.date.fromisoformat(args.end)
    days = list(daterange(start, end))
    print(f"{len(days)} days, product={args.product}, workers={args.workers}")

    counts: dict[str, int] = {}
    failures: list[str] = []
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for day, status in pool.map(lambda d: fetch(d, args.out, args.product), days):
            key = status.split(":")[0]
            counts[key] = counts.get(key, 0) + 1
            if key == "fail":
                failures.append(f"{day.isoformat()} {status}")
    elapsed = time.time() - t0
    print(f"done in {elapsed:.0f}s: {counts}")
    if failures:
        os.makedirs("data", exist_ok=True)
        with open(os.path.join("data", f"missing_{args.product}.txt"), "w") as fh:
            fh.write("\n".join(failures) + "\n")
        print(f"{len(failures)} failures logged to data/missing_{args.product}.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
