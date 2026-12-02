"""Version 2.1 pieces: 27-day reference, diurnal + damped baseline, truth check, comparison."""
import csv
import json

import numpy as np
import pytest

import check_truth
import compare_v21
from features import as_hours, build, recent_reference, split_issues
from forecast import diurnal_damping, window_forecasts


def test_recent_reference_is_the_past_27_days_at_the_same_hour():
    rng = np.random.default_rng(0)
    coef = rng.normal(size=(24 * 40, 3))
    ref, cnt = recent_reference(coef, days=27, min_days=14)
    i = 24 * 35 + 7
    assert np.allclose(ref[i], coef[[i - 24 * k for k in range(1, 28)]].mean(axis=0))
    assert cnt[i] == 27
    assert np.isnan(ref[24 * 10]).all()                      # fewer than 14 past days
    # causality: changing the present or the future does not change the reference
    coef2 = coef.copy()
    coef2[i:] += 100.0
    assert np.allclose(recent_reference(coef2)[0][i], ref[i])


def test_series_with_recent_reference(synthetic):
    cfg = synthetic["cfg"]
    s = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], "2024-03-31", reference="recent27")
    assert s.reference == "recent27" and s.ref is not None
    t = np.array([as_hours("2024-05-10T05")])
    i = np.searchsorted(s.times, t)[0]
    past = s.coef[[i - 24 * k for k in range(1, 28)]]
    assert np.allclose(s.clim_at(t)[0], np.nanmean(past, axis=0), atol=1e-4)


def test_diurnal_damped_baseline(synthetic):
    cfg = synthetic["cfg"]
    s = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], "2024-03-31")
    rho = diurnal_damping(s, np.arange(200, 4000))
    assert rho.shape == (24,) and ((rho >= 0) & (rho <= 1)).all()
    fc = window_forecasts(s, lambda _e: s, ("2024-05-09T00", "2024-05-10T00"), [], "nowhere")
    d = fc["forecasts"]["diurnal_damped"]
    p = fc["pos"]
    train = split_issues(s, cfg["train_start"], "2024-04-30", 24, 24, stride=1, val_days=0)[0]
    r = diurnal_damping(s, train)
    expect = s.coef[p[:, None] + np.arange(1, 25) - 24] + (s.coef[p] - s.coef[p - 24])[:, None, :] * r[None, :, None]
    assert np.allclose(d, expect, atol=1e-4)


def test_model_refuses_other_reference(synthetic):
    from forecast import arm_forecast
    cfg = synthetic["cfg"]
    s = build(cfg["coefficients"], cfg["omni"], cfg["train_start"], "2024-03-31")
    with pytest.raises(ValueError):
        arm_forecast(None, {"train_end": "2024-03-31", "reference": "recent27", "drivers": False},
                     lambda _e: s, np.array([100]), np.array([[0]]))


def test_check_truth_flags_a_jump(tmp_path):
    t = np.arange(as_hours("2025-11-01"), as_hours("2025-11-10"))
    coef = np.zeros((t.size, 256), np.float32)
    coef[:, 0] = 30.0
    coef[100:110, 0] = 90.0                                  # a rescaled block of maps
    np.savez(tmp_path / "c.npz", time=t, coef=coef, truncation_rms=np.zeros(t.size, np.float32))
    win = tmp_path / "w.json"
    json.dump({"storm20251106": {"start": "2025-11-04T00", "end": "2025-11-09T00"},
               "clean": {"start": "2025-11-01T00", "end": "2025-11-02T00"}}, open(win, "w"))
    out = tmp_path / "check.md"
    assert check_truth.main(["--coefs", str(tmp_path / "c.npz"), "--out", str(out), "--windows", str(win),
                             "--config", str(tmp_path / "none.json")]) == 0
    flags = json.load(open(tmp_path / "check.json"))
    assert list(flags["suspect_windows"]) == ["storm20251106"] and flags["n_jumps"] == 2


def write_metrics(path, values):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["window", "method", "band", "phase", "lead", "rmse"])
        w.writeheader()
        for (win, meth), v in values.items():
            for lead in range(1, 25):
                w.writerow(dict(window=win, method=meth, band="global", phase="all", lead=lead, rmse=v))


def test_compare_v21_rules(tmp_path):
    wins = ["may2024", "oct2024", "storm1", "storm2", "storm3", "bad"]
    v2 = {(w, "m1"): 10.0 for w in wins}
    v21 = {}
    for w in wins:
        v21[(w, "m1")] = 8.0
        v21[(w, "diurnal_persistence")] = 9.0
        v21[(w, "diurnal_damped")] = 8.5
    v21[("storm3", "m1")] = 12.0
    write_metrics(tmp_path / "a.csv", v2)
    write_metrics(tmp_path / "b.csv", v21)
    json.dump({"suspect_windows": {"bad": 80.0}}, open(tmp_path / "t.json", "w"))
    out = tmp_path / "cmp.md"
    assert compare_v21.main(["--v2", str(tmp_path / "a.csv"), "--v21", str(tmp_path / "b.csv"),
                             "--truth-check", str(tmp_path / "t.json"), "--out", str(out)]) == 0
    text = open(out).read()
    assert "| E1 |" in text and "2 of 3 | met" in text            # storm3 worse, bad excluded
    assert "| E3 |" in text and text.count("| met |") >= 2
    assert "bad (jump 80 TECU)" in text


def test_v21_train_and_evaluate(synthetic, tmp_path, monkeypatch):
    import evaluate
    import train
    monkeypatch.chdir(tmp_path)
    cfg = dict(synthetic["cfg"], reference="recent27", extra_windows_file=str(tmp_path / "none.json"))
    conf = tmp_path / "config_v21.json"
    json.dump(cfg, open(conf, "w"))
    assert train.main(["--arm", "m1", "--seed", "0", "--config", str(conf), "--outdir", "models_v21"]) == 0
    assert json.load(open("models_v21/m1_s0.json"))["reference"] == "recent27"
    assert evaluate.main(["--config", str(conf), "--models", "m1", "--modeldir", "models_v21",
                          "--outdir", "v21", "--boot", "10"]) == 0
    methods = {r["method"] for r in csv.DictReader(open("v21/metrics.csv"))}
    assert {"m1", "diurnal_damped", "diurnal_persistence"} <= methods
