"""End-to-end run of every script on synthetic data with tiny networks."""

import csv
import gzip
import json
import os

import numpy as np

import build_dataset
import diagnostics
import evaluate
import figures
import hypotheses
import select_storms
import tables
import train
from features import as_hours, build
from forecast import arm_forecast, window_forecasts
from model import Forecaster
from test_io import ionex_text


def test_residual_arm_with_untrained_head_equals_damped_persistence(synthetic, tmp_path):
    cfg = synthetic["cfg"]
    s = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], "2024-03-31")
    net = Forecaster(n_in=268, n_hidden=4, n_lead=24, n_coef=256, n_emb=2, n_head=3, zero_output=True)
    net.params["bout"][:] = 0
    rho = np.linspace(0.99, 0.5, 24)
    meta = {"train_end": "2024-03-31", "drivers": False, "residual": True, "rho": rho.tolist()}
    pos = np.searchsorted(s.times, np.arange(as_hours("2024-05-09"), as_hours("2024-05-10")))
    times = s.times[pos[:, None] + np.arange(1, 25)[None, :]]
    fc = arm_forecast(net, meta, lambda _e: s, pos, times)
    expect = s.clim_at(times) + s.anomaly(pos)[:, None, :] * rho[None, :, None]
    assert np.allclose(fc, expect, atol=1e-4)


def test_diurnal_persistence_is_the_previous_day(synthetic):
    cfg = synthetic["cfg"]
    s = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], "2024-03-31")
    fc = window_forecasts(s, lambda _e: s, ("2024-05-09T00", "2024-05-10T00"), [], "nowhere")
    d = fc["forecasts"]["diurnal_persistence"]
    for lead in (1, 12, 24):
        t = fc["times"][:, lead - 1] - 24
        assert np.allclose(d[:, lead - 1], s.coef[np.searchsorted(s.times, t)])
    assert (fc["times"][:, :] - 24 <= fc["hours"][:, None]).all()   # known at issue time


def test_full_pipeline(synthetic, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    conf = synthetic["config"]
    cfg = synthetic["cfg"]
    assert select_storms.main(["--config", conf]) == 0
    extra = json.load(open(cfg["extra_windows_file"]))
    assert "storm20240605" in extra and any(k.startswith("quiet") for k in extra)

    for arm, seeds in (("m1", (0, 1)), ("m3", (0, 1)), ("m2", (0,))):
        for seed in seeds:
            assert train.main(["--arm", arm, "--seed", str(seed), "--config", conf,
                               "--outdir", "models"]) == 0
    meta = json.load(open("models/m1_s0.json"))
    assert meta["residual"] and meta["split"] == "v2"
    assert meta["last_train_target"] < "2024-03-31T23"
    assert json.load(open("models/m2_s0.json"))["last_train_target"] < "2024-01-31T23"

    assert evaluate.main(["--config", conf, "--models", "m1,m2,m3", "--outdir", "results",
                          "--boot", "20"]) == 0
    rows = list(csv.DictReader(open("results/metrics.csv")))
    methods = {r["method"] for r in rows}
    assert {"m1", "m1@s0", "m1@s1", "m3", "m2", "diurnal_persistence",
            "damped_anomaly_train"} <= methods
    assert {r["window"] for r in rows} >= {"may2024", "oct2024", "storm20240605"}
    may = [r for r in rows if r["window"] == "may2024" and r["phase"] == "main"]
    assert may, "May window has main-phase hours in the synthetic Dst"
    for r in rows:
        assert float(r["rmse"]) >= 0 and int(r["n"]) > 0

    assert hypotheses.main(["--per-issue", "results/per_issue.npz", "--out",
                            "results/hypotheses.csv", "--boot", "20"]) == 0
    hyp = list(csv.DictReader(open("results/hypotheses.csv")))
    assert {r["hypothesis"] for r in hyp} >= {"H1", "H2", "H3", "H4", "H2r", "H5", "H6", "H7", "H8"}
    assert tables.main(["--metrics", "results/metrics.csv", "--hypotheses",
                        "results/hypotheses.csv", "--out", "results/tables.md"]) == 0
    text = open("results/tables.md").read()
    assert "Diurnal persistence" in text and "seeds" in text
    assert diagnostics.main(["--config", conf, "--models", "m1,m3", "--out",
                             "results/diagnostics.md"]) == 0
    assert figures.main(["--metrics", "results/metrics.csv", "--outdir", "figs",
                         "--config", conf]) == 0
    for name in ("fig1_skill_vs_lead.png", "fig1_skill_vs_lead_storm.png", "fig3_latitude.png",
                 "fig2_maps.png", "fig4_timeseries.png"):
        assert os.path.getsize(os.path.join("figs", name)) > 1000


def test_build_dataset_from_ionex(tmp_path):
    raw = tmp_path / "raw" / "2024"
    raw.mkdir(parents=True)
    lat = np.arange(87.5, -87.6, -2.5)
    lon = np.arange(-180.0, 180.1, 5.0)
    text = ionex_text()
    text = text.replace("     2.5    -2.5    -2.5", "    87.5   -87.5    -2.5")
    text = text.replace("  -180.0   180.0    90.0", "  -180.0   180.0     5.0")
    head, rest = text.split("END OF HEADER\n", 1)
    body = []
    for m, hour in enumerate((0, 24)):
        body.append(f"{m + 1:6d}{'':54s}START OF TEC MAP\n")
        body.append(f"  2024     5    10{hour:6d}     0     0{'':24s}EPOCH OF CURRENT MAP\n")
        for la in lat:
            body.append(f"  {la:6.1f}-180.0 180.0   5.0 450.0{'':28s}LAT/LON1/LON2/DLON/H\n")
            vals = (200 + 50 * np.cos(np.deg2rad(la)) * (1 + 0.1 * m) + 0 * lon).astype(int)
            for k in range(0, lon.size, 16):
                body.append("".join(f"{v:5d}" for v in vals[k:k + 16]) + "\n")
        body.append(f"{m + 1:6d}{'':54s}END OF TEC MAP\n")
    with gzip.open(raw / "COD0OPSFIN_20241310000_01D_01H_GIM.INX.gz", "wt") as fh:
        fh.write(head + "END OF HEADER\n" + "".join(body))
    out = tmp_path / "c.npz"
    assert build_dataset.main(["--raw", str(tmp_path / "raw"), "--out", str(out), "--product", "codg"]) == 0
    d = np.load(out)
    t = d["time"].astype("datetime64[h]")
    assert str(t[0]) == "2024-05-10T00" and str(t[1]) == "2024-05-11T00"   # 24:00 -> next day
    assert d["truncation_rms"].max() < 0.5
