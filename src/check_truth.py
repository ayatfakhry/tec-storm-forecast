"""Quality check of the truth coefficient series.

Usage: check_truth.py [--coefs data/coefficients_igs1.npz] [--out results/truth_check.md]
                      [--jump 15] [--windows results/storm_windows.json]

With 4-pi normalised real harmonics, c00 is the global mean TEC and the root
sum of squares of a coefficient difference is the area-RMS of the difference
field. The script lists:

* missing hours per month (gaps explain short training periods);
* hours where the field changes by more than ``--jump`` TECU (area RMS) from the
  previous hour; a real storm changes the global field by a few TECU per hour,
  so a larger jump points to a bad or rescaled map;
* the maps with the largest truncation RMS;
* for each scored window, the largest hourly jump and the daily global mean.

A window is flagged "suspect" when it contains a jump above the threshold.
The script only reports; deciding to drop a window is written in the README
with the reason.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import as_hours, hourly_grid  # noqa: E402


def analyse(times: np.ndarray, coef: np.ndarray, jump: float):
    grid, idx = hourly_grid(times)
    full = np.full((grid.size, coef.shape[1]), np.nan)
    full[idx] = coef
    ok = np.isfinite(full).all(axis=1)
    step = np.full(grid.size, np.nan)
    both = ok[1:] & ok[:-1]
    d = full[1:] - full[:-1]
    step[1:][both] = np.sqrt((d[both] ** 2).sum(axis=1))
    flagged = np.where(step > jump)[0]
    return grid, full, ok, step, flagged


def gaps(ok: np.ndarray, grid: np.ndarray, min_hours: int = 24):
    """Runs of missing hours longer than ``min_hours``, as (start, end, hours)."""
    out = []
    i = 0
    n = ok.size
    while i < n:
        if ok[i]:
            i += 1
            continue
        j = i
        while j < n and not ok[j]:
            j += 1
        if j - i > min_hours:
            out.append((np.datetime64(int(grid[i]), "h"), np.datetime64(int(grid[j - 1]), "h"), int(j - i)))
        i = j
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--coefs", default="data/coefficients_igs1.npz")
    ap.add_argument("--out", default="results/truth_check.md")
    ap.add_argument("--jump", type=float, default=15.0)
    ap.add_argument("--windows", default="results/storm_windows.json")
    ap.add_argument("--config", default="config/config.json")
    args = ap.parse_args(argv)

    d = np.load(args.coefs)
    times = d["time"].astype(np.int64)
    coef = d["coef"].astype(np.float64)
    grid, full, ok, step, flagged = analyse(times, coef, args.jump)
    lines = ["# Truth series check", "",
             f"{times.size} maps, {np.datetime64(int(grid[0]), 'h')} .. {np.datetime64(int(grid[-1]), 'h')}; "
             f"jump threshold {args.jump:g} TECU (area RMS of the hour-to-hour change).", "",
             "## Missing hours per month", "", "| month | missing hours |", "|---|---|"]
    months = grid.astype("datetime64[h]").astype("datetime64[M]")
    for m in np.unique(months):
        miss = int((~ok[months == m]).sum())
        if miss:
            lines.append(f"| {m} | {miss} |")
    runs = gaps(ok, grid)
    lines += ["", f"## Gaps longer than 24 hours ({len(runs)})", "",
              "| first missing hour | last missing hour | hours |", "|---|---|---|"]
    for lo, hi, n in runs:
        lines.append(f"| {lo} | {hi} | {n} |")
    lines += ["", f"## Hours with a jump above {args.jump:g} TECU ({flagged.size})", "",
              "| hour | jump (TECU) | global mean before | global mean after |", "|---|---|---|---|"]
    for i in flagged[:200]:
        lines.append(f"| {np.datetime64(int(grid[i]), 'h')} | {step[i]:.1f} | {full[i - 1, 0]:.1f} | {full[i, 0]:.1f} |")
    if "truncation_rms" in d.files:
        tr = d["truncation_rms"]
        top = np.argsort(tr)[::-1][:10]
        lines += ["", "## Largest truncation RMS", "", "| hour | truncation RMS (TECU) |", "|---|---|"]
        for i in top:
            lines.append(f"| {np.datetime64(int(times[i]), 'h')} | {tr[i]:.3f} |")
    windows = {}
    if os.path.exists(args.config):
        windows.update({k: tuple(v) for k, v in json.load(open(args.config)).get("storm_windows", {}).items()})
    if os.path.exists(args.windows):
        windows.update({k: (v["start"], v["end"]) for k, v in json.load(open(args.windows)).items()})
    suspect = {}
    lines += ["", "## Scored windows", "",
              "| window | max hourly jump (TECU) | missing hours | daily global mean (TECU) | status |",
              "|---|---|---|---|---|"]
    for name, (lo, hi) in windows.items():
        sel = (grid >= as_hours(lo)) & (grid < as_hours(hi) + 24)
        if not sel.any():
            lines.append(f"| {name} | - | - | outside the record | no data |")
            continue
        mx = np.nanmax(step[sel]) if np.isfinite(step[sel]).any() else float("nan")
        days = grid[sel] // 24
        daily = [np.nanmean(full[sel][days == dd, 0]) for dd in np.unique(days)]
        status = "suspect" if mx > args.jump else "ok"
        if status == "suspect":
            suspect[name] = float(mx)
        lines.append(f"| {name} | {mx:.1f} | {int((~ok[sel]).sum())} | "
                     f"{' '.join(f'{v:.1f}' for v in daily)} | {status} |")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    open(args.out, "w").write("\n".join(lines) + "\n")
    with open(os.path.splitext(args.out)[0] + ".json", "w") as fh:
        json.dump({"jump_threshold_tecu": args.jump, "suspect_windows": suspect,
                   "n_jumps": int(flagged.size)}, fh, indent=1)
    print("\n".join(lines[-len(windows) - 4:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
