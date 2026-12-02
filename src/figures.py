"""Publication figures for the study.

Every figure is produced from the same arrays the evaluation uses; nothing is
drawn from stored numbers, so a change in the pipeline propagates.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json  # noqa: E402

from features import as_hours, build  # noqa: E402
from forecast import window_forecasts  # noqa: E402
from spherical_harmonics import basis_matrix, synthesise_map  # noqa: E402

STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.labelsize": 8.5,
    "axes.titlesize": 9,
    "legend.fontsize": 7.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "savefig.dpi": 300,
    "figure.dpi": 150,
    "pdf.fonttype": 42,
}

LABELS = {
    "persistence": "Persistence",
    "diurnal_persistence": "Diurnal persistence",
    "damped_anomaly_train": "Damped anomaly (training fit)",
    "c1pg": "CODE c1pg",
    "damped_anomaly": "Anomaly persistence (fitted decay)",
    "climatology": "Climatology",
    "iri": "IRI-2020",
    "m1": "LSTM",
    "m3": "LSTM + solar wind",
    "m2": "LSTM frozen in 2022",
}
COLOURS = {
    "persistence": "#8c8c8c",
    "diurnal_persistence": "#8c8c8c",
    "damped_anomaly_train": "#4d4d4d",
    "c1pg": "#009E73",
    "damped_anomaly": "#4d4d4d",
    "climatology": "#b3b3b3",
    "iri": "#0072B2",
    "m1": "#111111",
    "m3": "#D55E00",
    "m2": "#CC79A7",
}
ORDER = ["diurnal_persistence", "climatology", "iri", "damped_anomaly_train", "c1pg",
         "m2", "m3", "m1"]
STYLES = {"persistence": ":", "diurnal_persistence": ":", "climatology": "-", "iri": "-",
          "damped_anomaly": "--", "damped_anomaly_train": "--", "c1pg": "-",
          "m2": "-.", "m3": "-", "m1": "-"}
TRUTH_LABEL = "Truth map"

# Latitude bands drawn in fig3: every band scored by evaluate.BANDS except the global one.
LATITUDE_BANDS = {
    "equatorial": ("0-20", "#D55E00"),
    "mid": ("20-45", "#0072B2"),
    "high": ("45-70", "#009E73"),
    "polar": (">70", "#CC79A7"),
}


def read_metrics(path: str) -> list[dict]:
    with open(path) as fh:
        return list(csv.DictReader(fh))


def series_for_window(rows, window, method, band, phase):
    lead, rmse, lo, hi = [], [], [], []
    for r in rows:
        if (r["window"] == window and r["method"] == method and r["band"] == band
                and r["phase"] == phase):
            lead.append(int(r["lead"]))
            rmse.append(float(r["rmse"]))
            lo.append(float(r["ci_lo"]))
            hi.append(float(r["ci_hi"]))
    order = np.argsort(lead)
    return (np.array(lead)[order], np.array(rmse)[order],
            np.array(lo)[order], np.array(hi)[order])


def fig_skill_vs_lead(rows, outdir, phase="all"):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True)
    suffix = "" if phase == "all" else f" ({phase} phases)"
    for ax, window, title in zip(axes, ("may2024", "oct2024"),
                                 ("May 2024 superstorm" + suffix, "October 2024 storm" + suffix)):
        for method in ORDER:
            lead, rmse, lo, hi = series_for_window(rows, window, method, "global", phase)
            if lead.size == 0:
                continue
            ax.plot(lead, rmse, color=COLOURS[method],
                    lw=1.6 if method in ("m1", "m3") else 1.0,
                    ls=STYLES[method], label=LABELS[method])
            if method == "m1" and np.isfinite(lo).any():
                ax.fill_between(lead, lo, hi, color=COLOURS[method], alpha=0.12, lw=0)
        ax.set_xlabel("Forecast lead time (hours)")
        ax.set_title(title, loc="left")
        ax.set_xlim(1, 24)
        ax.set_xticks([1, 6, 12, 18, 24])
        ax.grid(axis="y", color="#e6e6e6", lw=0.5)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("RMSE (TECU)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.05))
    fig.tight_layout(rect=(0, 0.16, 1, 1))
    tag = "" if phase == "all" else f"_{phase}"
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(outdir, f"fig1_skill_vs_lead{tag}.{ext}"), bbox_inches="tight")
    plt.close(fig)


def coastline(ax, path="data/ne/ne_110m_coastline.shp"):
    if not os.path.exists(path):
        return
    import shapefile

    for shape in shapefile.Reader(path).shapes():
        pts = np.array(shape.points)
        if pts.size == 0:
            continue
        start = 0
        for k in range(1, len(pts)):
            if abs(pts[k, 0] - pts[k - 1, 0]) > 180:
                ax.plot(pts[start:k, 0], pts[start:k, 1], color="#555555", lw=0.4)
                start = k
        ax.plot(pts[start:, 0], pts[start:, 1], color="#555555", lw=0.4)


def fig_maps(series, series_for, outdir, window, coefs, issue="2024-05-11T00", lead=12):
    fc = window_forecasts(series, series_for, window, ["m1"], "models")
    times = fc["times"]
    target = as_hours(issue) + lead
    match = np.where(times[:, lead - 1] == target)[0]
    if match.size == 0:
        print("map figure: no matching issue time, skipping")
        return
    i = int(match[0])
    coef_data = np.load(coefs)
    lat, lon = coef_data["lat"], coef_data["lon"]
    bmat = basis_matrix(lat, lon)
    truth = synthesise_map(fc["truth"][i, lead - 1], bmat, lat.size, lon.size)
    pred = synthesise_map(fc["forecasts"]["m1"][i, lead - 1], bmat, lat.size, lon.size)
    err = pred - truth

    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.2))
    vmax = float(np.nanpercentile(truth, 99.5))
    for ax, field, title, cmap, vmin, vmax_ in (
            (axes[0], truth, TRUTH_LABEL, "viridis", 0, vmax),
            (axes[1], pred, f"LSTM, {lead} h lead", "viridis", 0, vmax),
            (axes[2], err, "Forecast minus truth", "RdBu_r", -30, 30)):
        mesh = ax.pcolormesh(lon, lat, field, cmap=cmap, vmin=vmin, vmax=vmax_,
                             shading="auto", rasterized=True)
        coastline(ax)
        ax.set_title(title, loc="left")
        ax.set_xlim(-180, 180)
        ax.set_ylim(-80, 80)
        ax.set_xticks([-120, 0, 120])
        ax.set_yticks([-60, -30, 0, 30, 60])
        ax.tick_params(length=2)
        cb = fig.colorbar(mesh, ax=ax, orientation="horizontal", pad=0.16, aspect=35)
        cb.set_label("VTEC (TECU)" if cmap == "viridis" else "Error (TECU)", fontsize=7)
        cb.ax.tick_params(labelsize=6.5, length=2)
    fig.suptitle(f"Valid {np.datetime64(int(target), 'h')} UT, "
                 f"issued {np.datetime64(as_hours(issue), 'h')} UT", fontsize=8, y=1.02)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(outdir, f"fig2_maps.{ext}"), bbox_inches="tight")
    plt.close(fig)


def fig_latitude(rows, outdir):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), sharey=True)
    for ax, window, title in zip(axes, ("may2024", "oct2024"),
                                 ("May 2024 superstorm", "October 2024 storm")):
        for band, (label, colour) in LATITUDE_BANDS.items():
            lead, rmse, _, _ = series_for_window(rows, window, "m1", band, "all")
            ax.plot(lead, rmse, color=colour, lw=1.3, label=f"{label}$^\\circ$")
        ax.set_xlabel("Forecast lead time (hours)")
        ax.set_title(title, loc="left")
        ax.set_xlim(1, 24)
        ax.set_xticks([1, 6, 12, 18, 24])
        ax.grid(axis="y", color="#e6e6e6", lw=0.5)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("RMSE (TECU)")
    axes[0].legend(frameon=False, title="|latitude| band", title_fontsize=7.5)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(outdir, f"fig3_latitude.{ext}"), bbox_inches="tight")
    plt.close(fig)


def fig_timeseries(series, series_for, omni, outdir, window, coefs, lead=6):
    fc = window_forecasts(series, series_for, window, ["m1"], "models")
    coef_data = np.load(coefs)
    lat, lon = coef_data["lat"], coef_data["lon"]
    bmat = basis_matrix(lat, lon)
    sel = np.where((lat >= -20) & (lat <= 40))[0]
    truth = synthesise_map(fc["truth"][:, lead - 1], bmat, lat.size, lon.size)[:, sel, :].mean(axis=(1, 2))
    pred = synthesise_map(fc["forecasts"]["m1"][:, lead - 1], bmat, lat.size, lon.size)[:, sel, :].mean(axis=(1, 2))
    t = fc["times"][:, lead - 1].astype("datetime64[h]").astype("O")
    base = int(omni["time"][0])
    dst = omni["dst"][np.clip(fc["times"][:, lead - 1] - base, 0, omni["time"].size - 1)]

    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    ax.plot(t, truth, color="#111111", lw=1.4, label=TRUTH_LABEL)
    ax.plot(t, pred, color="#D55E00", lw=1.4, ls="--", label=f"LSTM, {lead} h lead")
    ax.set_ylabel("Mean VTEC (TECU)\n20$^\\circ$S-40$^\\circ$N")
    ax.set_xlabel("Valid time (UT)")
    ax.grid(axis="y", color="#e6e6e6", lw=0.5)
    ax.set_axisbelow(True)
    ax2 = ax.twinx()
    ax2.plot(t, dst, color="#0072B2", lw=0.9, alpha=0.8, label="Dst")
    ax2.set_ylabel("Dst (nT)", color="#0072B2")
    ax2.tick_params(axis="y", colors="#0072B2")
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color("#0072B2")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.22), ncol=3)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(outdir, f"fig4_timeseries.{ext}"), bbox_inches="tight")
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metrics", default="results/metrics.csv")
    ap.add_argument("--outdir", default="figures")
    ap.add_argument("--config", default="config/config.json")
    ap.add_argument("--skip-maps", action="store_true", help="only the figures built from metrics.csv")
    args = ap.parse_args(argv)
    with open(args.config) as fh:
        cfg = json.load(fh)
    coefs, omni_path = cfg["coefficients"], cfg["omni"]
    end = cfg["arms"]["m1"]["train_end"]

    plt.rcParams.update(STYLE)
    os.makedirs(args.outdir, exist_ok=True)
    rows = read_metrics(args.metrics)
    fig_skill_vs_lead(rows, args.outdir)
    fig_skill_vs_lead(rows, args.outdir, phase="storm")
    fig_latitude(rows, args.outdir)
    if not args.skip_maps:
        series = build(coefs, omni_path, cfg["train_start"], end, reference=cfg.get("reference", "climatology"))
        cache = {end: series}

        def series_for(train_end: str):
            if train_end not in cache:
                cache[train_end] = build(coefs, omni_path, cfg["train_start"], train_end, reference=cfg.get("reference", "climatology"))
            return cache[train_end]

        window = tuple(cfg["storm_windows"]["may2024"])
        omni = np.load(omni_path)
        fig_maps(series, series_for, args.outdir, window, coefs)
        fig_timeseries(series, series_for, omni, args.outdir, window, coefs)
    print(f"figures written to {args.outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
