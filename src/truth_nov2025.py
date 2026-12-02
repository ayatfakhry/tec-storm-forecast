"""Global mean TEC and hour-to-hour jumps, 1-10 November 2025.

Reads the coefficient series, prints the hourly global mean (coefficient 0, the
4-pi normalised mean) and the area-RMS hour-to-hour change, writes
``results/truth_nov2025.md`` and ``figures/fig5_truth_nov2025.png``.

Also lists, for the same days, the per-hour Jason validation rows printed by the
producer inside each daily IONEX file, so the provider's own quality numbers sit
next to the jumps.

The script only reports; it changes no data.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import hourly_grid  # noqa: E402
from ionex import read_lines  # noqa: E402


def series(times: np.ndarray, coef: np.ndarray, start: str, end: str):
    """Hourly global mean and hour-to-hour area-RMS jump between ``start`` and ``end``."""
    grid, idx = hourly_grid(times)
    full = np.full((grid.size, coef.shape[1]), np.nan)
    full[idx] = coef
    lo = np.datetime64(start, "h").astype(np.int64)
    hi = np.datetime64(end, "h").astype(np.int64)
    keep = (grid >= lo) & (grid <= hi)
    g = grid[keep]
    mean = full[keep, 0].astype(float)
    jump = np.full(g.size, np.nan)
    diff = full[keep][1:] - full[keep][:-1]
    ok = np.isfinite(diff).all(axis=1)
    jump[1:][ok] = np.sqrt((diff[ok] ** 2).sum(axis=1))
    return g, mean, jump


def producer_validation(path: str):
    """Per-hour Jason validation rows (UT, bias, sigma, rms, vtec) from one IONEX file."""
    rows = []
    text = "".join(read_lines(path))
    block = text.split("UT(hours)")
    if len(block) < 2:
        return rows
    for line in block[1].splitlines():
        m = re.match(r"\s*(\d+\.\d\d)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(\d+)\s+DESCRIPTION", line)
        if m:
            rows.append(dict(ut=float(m.group(1)), bias=float(m.group(2)), sigma=float(m.group(3)),
                             rms=float(m.group(4)), vtec=float(m.group(5)), n=int(m.group(7))))
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--coefs", default="data/coefficients_igs1.npz")
    ap.add_argument("--raw", default="data/gim_raw/2025")
    ap.add_argument("--start", default="2025-11-01T00")
    ap.add_argument("--end", default="2025-11-10T23")
    ap.add_argument("--out", default="results/truth_nov2025.md")
    ap.add_argument("--figure", default="figures/fig5_truth_nov2025.png")
    args = ap.parse_args(argv)

    d = np.load(args.coefs)
    times = d["time"].astype(np.int64)
    coef = d["coef"].astype(np.float64)
    g, mean, jump = series(times, coef, args.start, args.end)

    lines = ["## Global mean TEC and hour-to-hour jump, 1-10 November 2025", "",
             "Global mean is coefficient 0 of the degree-15 fit (4-pi normalised). The jump is",
             "the area-RMS of the change of the whole field from the previous hour, in TECU.",
             "",
             "| hour (UT) | global mean (TECU) | jump (TECU) |", "|---|---|---|"]
    for t, m, j in zip(g, mean, jump):
        lines.append("| %s | %s | %s |" % (
            str(np.datetime64(int(t), "h")),
            "n/a" if not np.isfinite(m) else "%.2f" % m,
            "n/a" if not np.isfinite(j) else "%.1f" % j))

    lines += ["", "### Producer validation inside the daily IONEX files", "",
              "Per-hour Jason validation rows printed by `tecrms2ionex_4.awk`; RMS in TECU.", "",
              "| file | UT | bias | sigma | RMS | VTEC | #obs |", "|---|---|---|---|---|---|---|"]
    days = [(308, "4 Nov"), (309, "5 Nov"), (310, "6 Nov"), (311, "7 Nov"),
            (312, "8 Nov"), (313, "9 Nov"), (314, "10 Nov")]
    for doy, label in days:
        path = os.path.join(args.raw, "igs1%d0.25i.Z" % doy)
        if not os.path.exists(path):
            lines.append("| %s | missing file | | | | | |" % label)
            continue
        for r in producer_validation(path):
            lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %.2f | %d |"
                         % (label, r["ut"], r["bias"], r["sigma"], r["rms"], r["vtec"], r["n"]))

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        fh.write("\n".join(lines) + "\n")

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    import matplotlib.dates as mdates

    tt = g.astype("datetime64[h]").astype("O")
    fig, axes = plt.subplots(2, 1, figsize=(7.0, 4.2), sharex=True,
                             gridspec_kw=dict(height_ratios=[2, 1]))
    axes[0].plot(tt, mean, color="#111111", lw=1.2, marker="o", ms=2.5)
    axes[0].set_ylabel("Global mean TEC (TECU)")
    axes[0].grid(axis="y", color="#e6e6e6", lw=0.5)
    axes[0].set_axisbelow(True)
    axes[1].plot(tt, jump, color="#D55E00", lw=1.2, marker="o", ms=2.5)
    axes[1].axhline(15, color="#0072B2", lw=0.8, ls="--")
    axes[1].set_ylabel("Hour-to-hour jump (TECU)")
    axes[1].set_xlabel("Valid time (UT)")
    axes[1].xaxis.set_major_locator(mdates.DayLocator())
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    for ax in axes:
        ax.tick_params(axis="x", labelrotation=0)
    axes[1].grid(axis="y", color="#e6e6e6", lw=0.5)
    axes[1].set_axisbelow(True)
    fig.tight_layout()
    os.makedirs(os.path.dirname(args.figure) or ".", exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.splitext(args.figure)[0] + "." + ext, bbox_inches="tight", dpi=200)
    plt.close(fig)
    print("wrote %s and %s" % (args.out, args.figure))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
