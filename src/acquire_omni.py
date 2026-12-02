"""Download and parse the OMNI2 hourly solar-wind and geomagnetic indices."""

from __future__ import annotations

import argparse
import os
import sys
from urllib.request import Request, urlopen

import numpy as np

BASE = "https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni"
DEFAULT_FILL = 9990.0

# 1-based column numbers in the OMNI2 hourly record (see omni2.text at SPDF)
COLUMNS = {
    "f107": 51,   # F10.7 index (sfu)
    "kp": 39,     # Kp x 10
    "dst": 41,    # Dst (nT)
    "ae": 42,     # AE (nT)
    "by": 16,     # By GSM (nT)
    "bz": 17,     # Bz GSM (nT)
    "ey": 36,     # dawn-dusk electric field (mV/m)
    "pdyn": 29,   # flow pressure (nPa)
    "vsw": 25,    # solar wind speed (km/s)
}

FILL_VALUE = {"kp": 99.0, "dst": 99999.0, "ae": 9999.0, "vsw": 9999.0,
              "f107": 999.0, "bz": 999.0, "by": 999.0, "ey": 999.0, "pdyn": 999.0}


def download(year: int, outdir: str) -> str:
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"omni2_{year}.dat")
    if os.path.exists(path) and os.path.getsize(path) > 1e6:
        return path
    url = f"{BASE}/omni2_{year}.dat"
    with urlopen(Request(url, headers={"User-Agent": "tec-forecast/1.0"}), timeout=90) as r:
        payload = r.read()
    with open(path, "wb") as fh:
        fh.write(payload)
    return path


def parse(path: str) -> dict[str, np.ndarray]:
    raw = np.genfromtxt(path, dtype=float)
    year, doy, hour = raw[:, 0], raw[:, 1], raw[:, 2]
    starts = np.array([np.datetime64(f"{int(y):04d}-01-01") for y in year], dtype="datetime64[D]")
    days = starts + (doy.astype(int) - 1)
    times = days.astype("datetime64[h]").astype(np.int64) + hour.astype(int)
    out = {"time": times}
    for name, col in COLUMNS.items():
        v = raw[:, col - 1].astype(np.float64)
        v[v >= FILL_VALUE.get(name, DEFAULT_FILL)] = np.nan
        out[name] = v
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start-year", type=int, required=True)
    ap.add_argument("--end-year", type=int, required=True)
    ap.add_argument("--out", default="data/omni_hourly.npz")
    args = ap.parse_args(argv)
    paths = [download(y, "data/omni") for y in range(args.start_year, args.end_year + 1)]
    parts = [parse(p) for p in paths]
    merged = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    order = np.argsort(merged["time"])
    merged = {k: v[order] for k, v in merged.items()}
    np.savez_compressed(args.out, **merged)
    print(f"wrote {args.out}: {merged['time'].size} hourly records")
    return 0


if __name__ == "__main__":
    sys.exit(main())
