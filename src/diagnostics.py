"""How much does each forecast change with lead time?

For every window and every learned arm (ensemble mean) and for the truth, on
the anomaly with respect to the M1 climatology at the target hour:

* correlation between the anomaly at lead 1 h and at lead 24 h, over all issue
  times and coefficients;
* the spread of the anomaly across the 24 leads (standard deviation over leads,
  root-mean-square over issues and coefficients), in TECU of coefficient units.

Version 1 computed the correlation on the full coefficients, where the
climatological mean dominates, and the manuscript quoted a lead spread
(0.22 against 0.48) that no script produced. Both now come from this file.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import build  # noqa: E402
from forecast import load_windows, window_forecasts  # noqa: E402


def corr(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else float("nan")


def lead_spread(anom: np.ndarray) -> float:
    return float(np.sqrt((anom.std(axis=1) ** 2).mean()))


def truncation_stats(path: str) -> dict:
    """Summary of the truncation RMS stored for every map in a coefficient file."""
    with np.load(path) as d:
        rms = np.asarray(d["truncation_rms"], dtype=float)
        times = np.asarray(d["time"])
    if rms.size == 0:
        raise ValueError(f"no truncation_rms in {path}")
    if rms.size != times.size:
        raise ValueError(f"truncation_rms and time differ in length in {path}")
    ok = np.isfinite(rms)
    if not ok.any():
        raise ValueError(f"no finite truncation_rms in {path}")
    imax = int(np.where(ok, rms, -np.inf).argmax())
    return {
        "file": path,
        "maps": int(ok.sum()),
        "median": float(np.median(rms[ok])),
        "p95": float(np.percentile(rms[ok], 95)),
        "max": float(rms[imax]),
        "max_hour": str(np.datetime64(int(times[imax]), "h")),
    }


def truncation_table(paths) -> str:
    """Markdown table of truncation_stats for each coefficient file."""
    lines = ["## Truncation error of the degree-15 representation", "",
             "Residual RMS of the degree-15 fit to each map, over the whole grid.",
             "",
             "| File | Maps | Median (TECU) | 95th percentile (TECU) | Max (TECU) | Hour of max |",
             "|---|---|---|---|---|---|"]
    for path in paths:
        s = truncation_stats(path)
        lines.append(
            f"| `{os.path.basename(s['file'])}` | {s['maps']} | {s['median']:.3f} | "
            f"{s['p95']:.3f} | {s['max']:.3f} | {s['max_hour']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="config/config.json")
    ap.add_argument("--models", default="m1,m3")
    ap.add_argument("--modeldir", default="models")
    ap.add_argument("--out", default="results/diagnostics.md")
    ap.add_argument("--truncation", nargs="+", default=None,
                    help="coefficient files to summarise instead of the lead diagnostic")
    ap.add_argument("--truncation-out", default="results/truncation.md")
    args = ap.parse_args(argv)
    if args.truncation:
        table = truncation_table(args.truncation)
        os.makedirs(os.path.dirname(args.truncation_out) or ".", exist_ok=True)
        with open(args.truncation_out, "w") as fh:
            fh.write(table)
        print(table)
        return 0
    with open(args.config) as fh:
        cfg = json.load(fh)
    end = cfg["arms"]["m1"]["train_end"]
    series = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], end, reference=cfg.get("reference", "climatology"))
    cache = {end: series}

    def series_for(train_end):
        if train_end not in cache:
            cache[train_end] = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], train_end, reference=cfg.get("reference", "climatology"))
        return cache[train_end]

    lines = ["## Diagnostic. How much does each forecast change with lead time?", "",
             "Anomaly with respect to the M1 climatology at the target hour.", "",
             "| Window | Field | corr(lead 1, lead 24) | Spread across leads |",
             "|---|---|---|---|"]
    for name, window in load_windows(cfg).items():
        fc = window_forecasts(series, series_for, window, args.models.split(","), args.modeldir,
                              train_end=end, train_start=cfg["train_start"])
        if fc["hours"].size == 0:
            continue
        clim = series.clim_at(fc["times"])
        fields = {"truth": fc["truth"]}
        fields.update({m: fc["forecasts"][m] for m in args.models.split(",") if m in fc["forecasts"]})
        fields["damped_anomaly_train"] = fc["forecasts"]["damped_anomaly_train"]
        for label, f in fields.items():
            a = f - clim
            lines.append(f"| {name} | {label} | {corr(a[:, 0], a[:, -1]):.3f} | {lead_spread(a):.3f} |")
    lines.append("")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        fh.write("\n".join(lines))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
