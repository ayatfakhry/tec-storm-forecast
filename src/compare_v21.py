"""Compare version 2 and version 2.1 (27-day reference) forecasts.

Usage: compare_v21.py [--v2 results/metrics.csv] [--v21 results/v21/metrics.csv]
                      [--truth-check results/truth_check.json] [--out results/v21/comparison.md]

Evaluates the exploratory comparisons E1-E3 of preregistration/PREREGISTRATION_V21.md
on point estimates (global band, all hours, ensemble mean of the seeds).
Windows that check_truth.py marks as suspect are left out of E1 and E2 and listed.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from collections import defaultdict

BINS = [(1, 6), (7, 12), (13, 18), (19, 24)]
PRIMARY = ("may2024", "oct2024")


def load(path):
    out = defaultdict(dict)
    for r in csv.DictReader(open(path)):
        if r["band"] == "global" and r["phase"] == "all":
            out[(r["window"], r["method"])][int(r["lead"])] = float(r["rmse"])
    return out


def mean(m, window, method, lo, hi):
    cells = m.get((window, method), {})
    vals = [cells[k] for k in range(lo, hi + 1) if k in cells]
    return sum(vals) / len(vals) if vals else float("nan")


def f2(x):
    return "n/a" if x != x else f"{x:.2f}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--v2", default="results/metrics.csv")
    ap.add_argument("--v21", default="results/v21/metrics.csv")
    ap.add_argument("--truth-check", default="results/truth_check.json")
    ap.add_argument("--out", default="results/v21/comparison.md")
    args = ap.parse_args(argv)
    a, b = load(args.v2), load(args.v21)
    suspect = {}
    if os.path.exists(args.truth_check):
        suspect = json.load(open(args.truth_check)).get("suspect_windows", {})
    windows = [w for w in dict.fromkeys(w for w, _ in b) if (w, "m1") in a and (w, "m1") in b]
    later = [w for w in windows if w not in PRIMARY and not w.startswith("quiet") and w not in suspect]

    lines = ["# Version 2 against version 2.1 (exploratory)", "",
             "Global area-weighted RMSE (TECU), all hours, ensemble mean. v2: fixed monthly-hourly "
             "climatology; v2.1: mean of the same UT hour over the previous 27 days.", ""]
    if suspect:
        lines += ["Left out of E1 and E2 as suspect in results/truth_check.json: " +
                  ", ".join(f"{k} (jump {v:.0f} TECU)" for k, v in suspect.items()), ""]
    head = "| window | lead | LSTM v2 | LSTM v2.1 | diurnal persistence | diurnal + damped change | c1pg |"
    lines += [head, "|---|---|---|---|---|---|---|"]
    for w in windows:
        for lo, hi in BINS:
            lines.append(f"| {w} | {lo}-{hi} h | {f2(mean(a, w, 'm1', lo, hi))} | {f2(mean(b, w, 'm1', lo, hi))} | "
                         f"{f2(mean(b, w, 'diurnal_persistence', lo, hi))} | {f2(mean(b, w, 'diurnal_damped', lo, hi))} | "
                         f"{f2(mean(b, w, 'c1pg', lo, hi))} |")

    def frac(cond, ws):
        hits = [w for w in ws if cond(w)]
        return len(hits), len(ws)

    e1 = frac(lambda w: mean(b, w, "m1", 1, 24) < mean(a, w, "m1", 1, 24), later)
    e2_later = frac(lambda w: mean(b, w, "m1", 19, 24) <= mean(b, w, "diurnal_persistence", 19, 24), later)
    e2_main = frac(lambda w: mean(b, w, "m1", 19, 24) <= mean(b, w, "diurnal_persistence", 19, 24),
                   [w for w in PRIMARY if w in windows])
    e3 = frac(lambda w: mean(b, w, "m1", 1, 6) < mean(b, w, "diurnal_damped", 1, 6),
              [w for w in PRIMARY if w in windows])

    def verdict(ok, n):
        return "not evaluable" if n == 0 else ("met" if ok else "not met")

    rows = [
        ("E1", "v2.1 LSTM better than v2 LSTM, leads 1-24, in at least 2/3 of the later storms",
         e1, verdict(e1[1] > 0 and e1[0] >= 2 * e1[1] / 3, e1[1])),
        ("E2", "v2.1 LSTM no worse than diurnal persistence at 19-24 h in both main windows and in at "
               "least 2/3 of the later storms",
         (e2_main[0] + e2_later[0], e2_main[1] + e2_later[1]),
         verdict(e2_main[0] == e2_main[1] and e2_later[1] > 0 and e2_later[0] >= 2 * e2_later[1] / 3,
                 e2_later[1])),
        ("E3", "v2.1 LSTM better than diurnal + damped change at 1-6 h in both main windows",
         e3, verdict(e3[1] > 0 and e3[0] == e3[1], e3[1])),
    ]
    lines += ["", "## Exploratory comparisons", "", "| | rule | windows meeting it | verdict |", "|---|---|---|---|"]
    for name, rule, (k, n), v in rows:
        lines.append(f"| {name} | {rule} | {k} of {n} | {v} |")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    open(args.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[-5:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
