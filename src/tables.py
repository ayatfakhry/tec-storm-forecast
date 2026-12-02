"""Build the result tables from results/metrics.csv and results/hypotheses.csv.

Numbers in the README and the paper are copied from the output of this script,
so every published figure can be traced back to one row of a results file.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
from collections import defaultdict

METHODS = ["persistence", "diurnal_persistence", "diurnal_damped", "climatology", "iri", "anomaly_persistence",
           "damped_anomaly", "damped_anomaly_train", "c1pg", "m2", "m1", "m3"]
NAMES = {
    "persistence": "Persistence",
    "diurnal_persistence": "Diurnal persistence (same UT, previous day)",
    "diurnal_damped": "Diurnal persistence + damped change (v2.1 baseline)",
    "climatology": "Climatology",
    "anomaly_persistence": "Anomaly persistence",
    "damped_anomaly": "Damped anomaly (v1 fit, Mar-Jun 2023)",
    "damped_anomaly_train": "Damped anomaly (fit on training period)",
    "iri": "IRI-2020",
    "c1pg": "CODE one-day prediction (c1pg)",
    "m2": "LSTM frozen in 2022",
    "m1": "LSTM",
    "m3": "LSTM + solar wind",
}
BINS = [(1, 6), (7, 12), (13, 18), (19, 24)]


def load(path):
    with open(path) as fh:
        return list(csv.DictReader(fh))


def index(rows):
    out = defaultdict(dict)
    for r in rows:
        out[(r["window"], r["method"], r["band"], r["phase"])][int(r["lead"])] = r
    return out


def mean_rmse(idx, window, method, lo=1, hi=24, band="global", phase="all", col="rmse"):
    cells = idx.get((window, method, band, phase), {})
    vals = [float(cells[k][col]) for k in range(lo, hi + 1) if k in cells]
    return sum(vals) / len(vals) if vals else math.nan


def fmt(x):
    return "n/a" if x != x else f"{x:.2f}"


def windows_of(rows):
    seen = []
    for r in rows:
        if r["window"] not in seen:
            seen.append(r["window"])
    return seen


def methods_of(rows):
    present = {r["method"] for r in rows}
    return [m for m in METHODS if m in present]


def table_global(idx, windows, methods, col="rmse", phase="all"):
    out = ["| Method | " + " | ".join(windows) + " |", "|---|" + "---|" * len(windows)]
    for m in methods:
        out.append(f"| {NAMES[m]} | " + " | ".join(fmt(mean_rmse(idx, w, m, col=col, phase=phase))
                                                  for w in windows) + " |")
    return "\n".join(out)


def table_lead_bins(idx, window, methods, phase="all"):
    out = ["| Method | 1-6 h | 7-12 h | 13-18 h | 19-24 h |", "|---|---|---|---|---|"]
    for m in methods:
        out.append(f"| {NAMES[m]} | " + " | ".join(fmt(mean_rmse(idx, window, m, lo, hi, phase=phase))
                                                  for lo, hi in BINS) + " |")
    return "\n".join(out)


def table_bands(idx, windows, method="m1"):
    out = ["| Band | " + " | ".join(windows) + " |", "|---|" + "---|" * len(windows)]
    for band, label in (("equatorial", "within 20 deg"), ("mid", "20-45 deg"),
                        ("high", "45-70 deg"), ("polar", "beyond 70 deg")):
        out.append(f"| {label} | " + " | ".join(fmt(mean_rmse(idx, w, method, band=band))
                                                for w in windows) + " |")
    return "\n".join(out)


def table_seeds(idx, windows, rows):
    arms = sorted({r["method"].split("@")[0] for r in rows if "@s" in r["method"]})
    if not arms:
        return "No per-seed rows (single model per arm)."
    out = ["| Arm | " + " | ".join(windows) + " |", "|---|" + "---|" * len(windows)]
    for arm in arms:
        cells = []
        for w in windows:
            seeds = sorted({r["method"] for r in rows if r["method"].startswith(arm + "@s")})
            vals = [mean_rmse(idx, w, s) for s in seeds]
            vals = [v for v in vals if v == v]
            if len(vals) > 1:
                mu = sum(vals) / len(vals)
                sd = (sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
                cells.append(f"{mu:.2f} +/- {sd:.2f} ({len(vals)} seeds), ensemble "
                             f"{fmt(mean_rmse(idx, w, arm))}")
            else:
                cells.append("n/a")
        out.append(f"| {NAMES.get(arm, arm)} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_diurnal(idx, windows):
    """LSTM ensemble against yesterday's map and damped persistence, short and long lead."""
    out = ["| Window | LSTM 1-6 h | diurnal persistence 1-6 h | LSTM 19-24 h | diurnal persistence 19-24 h | "
           "damped persistence 19-24 h | better at 19-24 h |", "|---|---|---|---|---|---|---|"]
    for w in windows:
        a1 = mean_rmse(idx, w, "m1", 1, 6)
        d1 = mean_rmse(idx, w, "diurnal_persistence", 1, 6)
        a = mean_rmse(idx, w, "m1", 19, 24)
        d = mean_rmse(idx, w, "diurnal_persistence", 19, 24)
        dp = mean_rmse(idx, w, "damped_anomaly_train", 19, 24)
        if a != a or d != d:
            continue
        better = "LSTM" if a < d else "diurnal persistence"
        out.append(f"| {w} | {fmt(a1)} | {fmt(d1)} | {fmt(a)} | {fmt(d)} | {fmt(dp)} | {better} |")
    return "\n".join(out)


def table_hypotheses(path):
    if not os.path.exists(path):
        return "hypotheses.csv not found; run src/hypotheses.py."
    out = ["| Hypothesis | Window | Status | Value | 95 % interval | Detail |", "|---|---|---|---|---|---|"]
    for r in load(path):
        v = float(r["value"])
        lo, hi = float(r["ci_lo"]), float(r["ci_hi"])
        val = "" if v != v else f"{v * 100:+.1f} %"
        ci = "" if lo != lo else f"{lo * 100:+.1f} to {hi * 100:+.1f} %"
        out.append(f"| {r['hypothesis']} | {r['window']} | {r['status']} | {val} | {ci} | {r['detail']} |")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metrics", default="results/metrics.csv")
    ap.add_argument("--hypotheses", default="results/hypotheses.csv")
    ap.add_argument("--out", default="results/tables.md")
    ap.add_argument("--note", default="", help="text placed above the tables (e.g. which reference was used)")
    args = ap.parse_args(argv)
    rows = load(args.metrics)
    idx = index(rows)
    windows = windows_of(rows)
    methods = methods_of(rows)
    primary = [w for w in ("may2024", "oct2024") if w in windows]
    parts = [
        "## Table 1. Global RMSE (TECU, area-weighted), mean over leads 1-24, all hours\n\n"
        + table_global(idx, windows, methods),
        "## Table 1b. Same, without area weighting (the v1 convention)\n\n"
        + table_global(idx, windows, methods, col="rmse_unweighted"),
        "## Table 1c. Same, storm phases only (main and recovery)\n\n"
        + table_global(idx, windows, methods, phase="storm"),
    ]
    for w in primary:
        parts.append(f"## Table 2 ({w}). RMSE by lead-time bin, all hours (TECU)\n\n"
                     + table_lead_bins(idx, w, methods))
    parts += [
        "## Table 3. RMSE by latitude band for the LSTM ensemble (TECU)\n\n" + table_bands(idx, windows),
        "## Table 4. Seed spread (mean over leads 1-24, all hours)\n\n" + table_seeds(idx, windows, rows),
        "## Table 5. Pre-registered hypotheses\n\n" + table_hypotheses(args.hypotheses),
        "## Table 6. LSTM against yesterday's map (diurnal persistence), all hours, TECU\n\n"
        + table_diurnal(idx, windows),
    ]
    if args.note:
        parts.insert(0, args.note)
    text = "\n\n".join(parts)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
