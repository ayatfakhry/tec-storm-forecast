"""Synthetic inputs with the shapes of the real ones (no network access needed)."""

import json
import os
import sys

import numpy as np
import pytest

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
sys.path.insert(0, SRC)

from features import DRIVERS, as_hours  # noqa: E402
from spherical_harmonics import NCOEF  # noqa: E402

LAT = np.arange(87.5, -87.6, -2.5)
LON = np.arange(-180.0, 180.1, 5.0)


def synthetic_dst(times):
    """Quiet background with two storms, minima on 2024-05-11T02 and 2024-06-05T12."""
    dst = -10.0 + 5 * np.sin(2 * np.pi * times / 24.0)
    for centre, depth in ((as_hours("2024-05-11T02"), -400.0), (as_hours("2024-06-05T12"), -150.0)):
        x = (times - centre).astype(float)
        main = (x >= -8) & (x <= 0)
        rec = x > 0
        dst = np.where(main, dst + depth * (x + 8) / 8, dst)
        dst = np.where(rec, dst + depth * np.exp(-x / 20.0), dst)
    return dst


def write_inputs(folder, start="2023-09-01", end="2024-06-30", seed=0):
    rng = np.random.default_rng(seed)
    times = np.arange(as_hours(start), as_hours(end) + 24)
    n = np.repeat(np.arange(16), [2 * k + 1 for k in range(16)])
    amp = 10.0 / (n + 1.0)
    phase = rng.random(NCOEF)
    clim = 3 * amp[None, :] * np.cos(2 * np.pi * ((times % 24)[:, None] / 24 + phase[None, :]))
    clim[:, 0] += 30.0
    anom = np.zeros((times.size, NCOEF))
    for k in range(1, times.size):
        anom[k] = 0.95 * anom[k - 1] + np.sqrt(1 - 0.95 ** 2) * amp * rng.normal(size=NCOEF)
    dst = synthetic_dst(times)
    anom[:, 0] += -0.02 * np.clip(dst + 30, None, 0)
    coef = (clim + anom).astype(np.float32)
    gap = (times >= as_hours("2024-02-10")) & (times < as_hours("2024-02-11"))
    keep = ~gap
    np.savez(os.path.join(folder, "coefs.npz"), time=times[keep], coef=coef[keep], lat=LAT, lon=LON)
    omni = {"time": times, "dst": dst}
    for name in DRIVERS:
        if name != "dst":
            omni[name] = rng.normal(size=times.size)
    omni["kp"] = np.clip(-dst / 50, 0, 9) * 10
    np.savez(os.path.join(folder, "omni.npz"), **omni)
    return times, coef, dst


def write_config(folder):
    cfg = {
        "version": "test",
        "coefficients": os.path.join(folder, "coefs.npz"),
        "omni": os.path.join(folder, "omni.npz"),
        "train_start": "2023-09-01",
        "history_hours": 24, "lead_hours": 24,
        "drivers": list(DRIVERS),
        "arms": {
            "m1": {"train_end": "2024-03-31", "drivers": False, "note": "test"},
            "m2": {"train_end": "2024-01-31", "drivers": False, "note": "test frozen"},
            "m3": {"train_end": "2024-03-31", "drivers": True, "note": "test drivers"},
        },
        "seeds": [0, 1],
        "split": {"mode": "v2", "val_days": 20, "stride_hours": 6},
        "residual": True,
        "storm_windows": {"may2024": ["2024-05-09T00", "2024-05-13T00"],
                          "oct2024": ["2024-04-20T00", "2024-04-24T00"]},
        "extra_windows_file": os.path.join(folder, "storm_windows.json"),
        "storm_selection": {"after": "2024-05-15", "until": "2024-06-25", "dst_min_nt": -100,
                            "days_before_min": 2, "length_days": 3,
                            "quiet_max_abs_dst_nt": 30, "n_quiet": 1},
        "model": {"hidden": 8, "head_hidden": 8, "embedding": 4, "batch": 32,
                  "learning_rate": 0.002, "weight_decay": 1e-5, "epochs": 2},
        "bootstrap": {"resamples": 50, "block_hours": 24},
        "scoring": {"area_weighted": True},
    }
    path = os.path.join(folder, "config.json")
    with open(path, "w") as fh:
        json.dump(cfg, fh)
    return path, cfg


@pytest.fixture(scope="session")
def synthetic(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("synthetic"))
    times, coef, dst = write_inputs(folder)
    path, cfg = write_config(folder)
    return {"folder": folder, "config": path, "cfg": cfg, "times": times, "coef": coef, "dst": dst}
