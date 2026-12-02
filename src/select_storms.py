"""Choose additional test windows from the Dst record by a fixed rule.

Storms: every separate episode after ``after`` whose Dst minimum is at or below
``dst_min_nt``. Episodes closer than ``length_days`` to a stronger one are
merged into it. The window starts at 00 UT ``days_before_min`` days before the
day of the minimum and lasts ``length_days`` days. The two pre-registered
windows are excluded.

Quiet controls: up to ``n_quiet`` non-overlapping windows of the same length,
after ``after``, in which |Dst| stays below ``quiet_max_abs_dst_nt`` throughout,
spread evenly over the period.

The rule and its parameters are in the config and in PREREGISTRATION_V2.md, so
the choice of windows does not depend on how a model performs on them.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import as_hours  # noqa: E402


def find_storms(times: np.ndarray, dst: np.ndarray, after: str, until: str, dst_min: float,
                days_before: int, length_days: int, exclude: list[tuple[str, str]]) -> dict:
    sel = (times >= as_hours(after)) & (times <= as_hours(until) + 23)
    t, d = times[sel], dst[sel]
    d = np.where(np.isfinite(d), d, 0.0)
    order = np.argsort(d)
    taken: list[int] = []
    for i in order:
        if d[i] > dst_min:
            break
        if all(abs(int(t[i]) - int(t[j])) >= length_days * 24 for j in taken):
            taken.append(i)
    out = {}
    excl = [(as_hours(a), as_hours(b)) for a, b in exclude]
    for i in sorted(taken, key=lambda k: t[k]):
        day0 = (int(t[i]) // 24 - days_before) * 24
        lo, hi = day0, day0 + length_days * 24
        if any(lo < b and hi > a for a, b in excl):
            continue
        name = "storm" + str(np.datetime64(int(t[i]), "h").astype("datetime64[D]")).replace("-", "")
        out[name] = {"start": str(np.datetime64(lo, "h")), "end": str(np.datetime64(hi, "h")),
                     "dst_min_nt": float(d[i]), "dst_min_time": str(np.datetime64(int(t[i]), "h"))}
    return out


def find_quiet(times: np.ndarray, dst: np.ndarray, after: str, until: str, max_abs: float,
               length_days: int, n: int) -> dict:
    start, stop = as_hours(after) // 24 * 24, (as_hours(until) // 24 + 1) * 24
    lookup = dict(zip(times.astype(np.int64).tolist(), dst.tolist()))
    candidates = []
    for lo in range(start, stop - length_days * 24 + 1, 24):
        vals = np.array([lookup.get(h, np.nan) for h in range(lo, lo + length_days * 24)])
        if np.isfinite(vals).all() and np.abs(vals).max() < max_abs:
            candidates.append(lo)
    chosen: list[int] = []
    if candidates and n > 0:
        targets = np.linspace(candidates[0], candidates[-1], n)
        for target in targets:
            free = [c for c in candidates if all(abs(c - x) >= length_days * 24 for x in chosen)]
            if free:
                chosen.append(min(free, key=lambda c: abs(c - target)))
    return {f"quiet{str(np.datetime64(lo, 'h').astype('datetime64[D]')).replace('-', '')}":
            {"start": str(np.datetime64(lo, "h")), "end": str(np.datetime64(lo + length_days * 24, "h"))}
            for lo in sorted(chosen)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="config/config.json")
    ap.add_argument("--omni", default=None)
    args = ap.parse_args(argv)
    with open(args.config) as fh:
        cfg = json.load(fh)
    rule = cfg["storm_selection"]
    omni = np.load(args.omni or cfg["omni"])
    times = omni["time"].astype(np.int64)
    dst = omni["dst"].astype(float)
    storms = find_storms(times, dst, rule["after"], rule["until"], rule["dst_min_nt"],
                         rule["days_before_min"], rule["length_days"],
                         list(cfg["storm_windows"].values()))
    quiet = find_quiet(times, dst, rule["after"], rule["until"], rule["quiet_max_abs_dst_nt"],
                       rule["length_days"], rule["n_quiet"])
    out = {**storms, **quiet}
    path = cfg["extra_windows_file"]
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    for k, v in out.items():
        print(k, v)
    print(f"wrote {path}: {len(storms)} storms, {len(quiet)} quiet windows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
