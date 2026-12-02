"""Score every forecast method for every window.

Writes ``results/metrics.csv`` (RMSE per window, method, band, phase and lead,
area-weighted and unweighted, with block-bootstrap intervals) and
``results/per_issue.npz`` (per-issue squared errors used for the paired
hypothesis tests in ``hypotheses.py``).

Version 2 changes:

* RMSE is weighted by cos(latitude), so that it is an RMSE over the sphere; v1
  weighted every grid node equally, which counts a polar node as much as an
  equatorial one. The unweighted value is still written (``rmse_unweighted``).
* Storm phases are labelled per target hour, in time order, from the hourly Dst
  record. v1 labelled the flattened (issue, lead) array, which is not in time
  order, and called every remaining hour "quiet"; v2 uses |Dst| < 30 nT for
  quiet as pre-registered and "other" otherwise.
* 2000 bootstrap resamples, as pre-registered (v1 ran 1000).
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import as_hours, build  # noqa: E402
from forecast import N_LEAD, load_windows, window_forecasts  # noqa: E402
from spherical_harmonics import basis_matrix, synthesise_map  # noqa: E402

LEADS = np.arange(1, N_LEAD + 1)
BANDS = {
    "global": lambda lat: np.ones(lat.size, bool),
    "equatorial": lambda lat: np.abs(lat) <= 20,
    "mid": lambda lat: (np.abs(lat) > 20) & (np.abs(lat) <= 45),
    "high": lambda lat: (np.abs(lat) > 45) & (np.abs(lat) <= 70),
    "polar": lambda lat: np.abs(lat) > 70,
}
PHASES = ("all", "main", "recovery", "storm", "quiet")


def storm_phases(hours: np.ndarray, dst: np.ndarray, threshold: float = -50.0,
                 quiet: float = 30.0) -> np.ndarray:
    """Label consecutive hours main / recovery / quiet / other from Dst alone.

    Main phase: from the first hour below ``threshold`` before the Dst minimum
    up to the minimum. Recovery: after the minimum until Dst rises above
    ``threshold`` again. Quiet: |Dst| < ``quiet``. Everything else: other.
    """
    hours = np.asarray(hours)
    dst = np.asarray(dst, dtype=float)
    if np.any(np.diff(hours) != 1):
        raise ValueError("storm_phases needs consecutive hours")
    labels = np.where(np.abs(dst) < quiet, "quiet", "other").astype(object)
    if not np.isfinite(dst).any() or np.nanmin(dst) >= threshold:
        return labels
    imin = int(np.nanargmin(dst))
    start = imin
    while start > 0 and dst[start - 1] < threshold:
        start -= 1
    end = imin
    while end + 1 < dst.size and dst[end + 1] < threshold:
        end += 1
    labels[start:imin + 1] = "main"
    labels[imin + 1:end + 1] = "recovery"
    return labels


def phase_of_targets(times: np.ndarray, hour_axis: np.ndarray, labels: np.ndarray) -> np.ndarray:
    return labels[np.asarray(times) - hour_axis[0]]


def area_weights(lat: np.ndarray, n_lon: int) -> np.ndarray:
    w = np.clip(np.cos(np.deg2rad(lat)), 0.0, None)
    return np.repeat(w[:, None], n_lon, axis=1)


def block_bootstrap(mse: np.ndarray, blocks: np.ndarray, n_boot: int = 2000, seed: int = 0):
    """95 % interval for RMSE from per-issue MSEs, resampling 24-hour blocks."""
    uniq = np.unique(blocks)
    if uniq.size < 2 or n_boot <= 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    groups = [np.where(blocks == b)[0] for b in uniq]
    stats = np.empty(n_boot)
    for k in range(n_boot):
        pick = rng.integers(0, len(groups), size=len(groups))
        idx = np.concatenate([groups[j] for j in pick])
        stats[k] = np.sqrt(mse[idx].mean())
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def per_issue_mse(err: np.ndarray, weights: np.ndarray | None) -> np.ndarray:
    """(n_issue, n_lead, n_lat, n_lon) errors -> (n_issue, n_lead) mean squared error."""
    if weights is None:
        return (err ** 2).mean(axis=(2, 3))
    return (err ** 2 * weights).sum(axis=(2, 3)) / weights.sum()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="config/config.json")
    ap.add_argument("--models", default="m1,m2,m3")
    ap.add_argument("--windows", default=None, help="comma list; default: all configured")
    ap.add_argument("--coefs", default=None)
    ap.add_argument("--omni", default=None)
    ap.add_argument("--modeldir", default="models")
    ap.add_argument("--outdir", default="results")
    ap.add_argument("--boot", type=int, default=None)
    ap.add_argument("--iri", action="store_true", help="add the IRI-2020 baseline")
    ap.add_argument("--c1pg", default=None, help="coefficient file of CODE predicted maps")
    ap.add_argument("--unweighted", action="store_true", help="v1 scoring (no area weights)")
    args = ap.parse_args(argv)

    with open(args.config) as fh:
        cfg = json.load(fh)
    coefs = args.coefs or cfg["coefficients"]
    omni_path = args.omni or cfg["omni"]
    n_boot = cfg["bootstrap"]["resamples"] if args.boot is None else args.boot
    windows = load_windows(cfg)
    names = args.windows.split(",") if args.windows else list(windows)
    m1_end = cfg["arms"]["m1"]["train_end"]

    os.makedirs(args.outdir, exist_ok=True)
    series = build(coefs, omni_path, cfg["train_start"], m1_end, reference=cfg.get("reference", "climatology"))
    cache = {m1_end: series}

    def series_for(train_end: str):
        if train_end not in cache:
            cache[train_end] = build(coefs, omni_path, cfg["train_start"], train_end, reference=cfg.get("reference", "climatology"))
        return cache[train_end]

    omni = np.load(omni_path)
    otime = omni["time"].astype(np.int64)

    def dst_of(hours: np.ndarray) -> np.ndarray:
        pos = np.searchsorted(otime, hours)
        ok = (pos < otime.size) & (otime[np.clip(pos, 0, otime.size - 1)] == hours)
        out = np.full(hours.shape, np.nan)
        out[ok] = omni["dst"][pos[ok]]
        return out

    coef_data = np.load(coefs)
    lat, lon = coef_data["lat"], coef_data["lon"]
    bmat = basis_matrix(lat, lon)
    weights = None if (args.unweighted or not cfg["scoring"]["area_weighted"]) else area_weights(lat, lon.size)

    rows, store = [], {}
    for window in names:
        lo, hi = windows[window]
        fc = window_forecasts(series, series_for, (lo, hi), args.models.split(","),
                              args.modeldir, with_iri=args.iri, omni=omni, c1pg=args.c1pg,
                              train_end=m1_end, train_start=cfg["train_start"])
        if fc["hours"].size == 0:
            print(f"{window}: no valid issue times, skipped")
            continue
        truth_maps = synthesise_map(fc["truth"], bmat, lat.size, lon.size)
        times = fc["times"]
        hour_axis = np.arange(as_hours(lo), as_hours(hi) + N_LEAD + 1)
        labels = phase_of_targets(times, hour_axis, storm_phases(hour_axis, dst_of(hour_axis)))
        blocks = (fc["hours"] - as_hours(lo)) // cfg["bootstrap"]["block_hours"]
        store[f"{window}|hours"] = fc["hours"]
        store[f"{window}|labels"] = labels.astype(str)
        print(f"{window}: {fc['hours'].size} issue times")

        for name, coefs_fc in fc["forecasts"].items():
            usable = np.isfinite(coefs_fc).all(axis=(1, 2))
            if not usable.any():
                continue
            err = synthesise_map(coefs_fc, bmat, lat.size, lon.size) - truth_maps
            mse_glob = per_issue_mse(err, weights)
            mse_glob[~usable] = np.nan
            store[f"{window}|{name}"] = mse_glob.astype(np.float32)
            print(f"  {name:22s} global RMSE {np.sqrt(np.nanmean(mse_glob)):6.2f} TECU"
                  f"{'' if usable.all() else f' ({usable.sum()} of {usable.size} issues)'}")
            for band, fn in BANDS.items():
                rows_sel = np.where(fn(lat))[0]
                sub = err[usable][:, :, rows_sel]
                w = None if weights is None else weights[rows_sel]
                mse = per_issue_mse(sub, w)
                mse_u = per_issue_mse(sub, None)
                lab = labels[usable]
                blk = blocks[usable]
                for li, lead in enumerate(LEADS):
                    for phase in PHASES:
                        if phase == "all":
                            ml = np.ones(lab.shape[0], bool)
                        elif phase == "storm":
                            ml = np.isin(lab[:, li], ("main", "recovery"))
                        else:
                            ml = lab[:, li] == phase
                        if not ml.any():
                            continue
                        e = mse[ml, li]
                        lo_ci, hi_ci = (block_bootstrap(e, blk[ml], n_boot)
                                        if band == "global" else (float("nan"), float("nan")))
                        rows.append(dict(window=window, method=name, band=band, phase=phase,
                                         lead=int(lead), rmse=float(np.sqrt(e.mean())),
                                         rmse_unweighted=float(np.sqrt(mse_u[ml, li].mean())),
                                         bias=float(sub[ml, li].mean()), ci_lo=lo_ci, ci_hi=hi_ci,
                                         n=int(ml.sum())))

    if not rows:
        print("nothing scored", file=sys.stderr)
        return 1
    path = os.path.join(args.outdir, "metrics.csv")
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed(os.path.join(args.outdir, "per_issue.npz"), **store)
    print(f"wrote {path} ({len(rows)} rows) and per_issue.npz")
    return 0


if __name__ == "__main__":
    sys.exit(main())
