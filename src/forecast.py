"""Produce every forecast used in the study for one window.

Kept separate from scoring so that the evaluation and the figures are built
from exactly the same arrays.

Methods (coefficient forecasts, shape (n_issue, 24, 256)):

* ``persistence``           last observed map held constant (v1 baseline)
* ``diurnal_persistence``   the map observed at the same UT one day before the
                            target (known at issue time for leads up to 24 h)
* ``climatology``           training-period monthly-hourly mean
* ``anomaly_persistence``   climatology plus the current anomaly
* ``damped_anomaly``        the same, damped per lead; decay fitted on Mar-Jun
                            2023 exactly as in v1
* ``damped_anomaly_train``  decay fitted on the M1 training samples (v2)
* ``diurnal_damped``        diurnal persistence plus a damped share of the change
                            since the same hour yesterday (v2.1)
* ``c1pg``                  CODE one-day predicted maps, when a coefficient file
                            for them is supplied (the competitor of Liu et al. 2022)
* ``<arm>``                 ensemble mean over the seeds found for that arm;
                            ``<arm>@s<k>`` for each seed
* ``iri``                   IRI-2020 through pyIRI (optional)
"""

from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import as_hours, decay_curve, split_issues  # noqa: E402
from model import Forecaster  # noqa: E402

HISTORY = 24
N_LEAD = 24
LEGACY_DECAY_WINDOW = ("2023-03-01", "2023-07-01")


def load_windows(cfg: dict) -> dict:
    """Pre-registered windows plus any windows chosen by ``select_storms.py``."""
    windows = {k: tuple(v) for k, v in cfg["storm_windows"].items()}
    extra = cfg.get("extra_windows_file")
    if extra and os.path.exists(extra):
        with open(extra) as fh:
            for name, info in json.load(fh).items():
                windows.setdefault(name, (info["start"], info["end"]))
    return windows


def issue_positions(series, lo: str, hi: str) -> tuple[np.ndarray, np.ndarray]:
    hours = np.arange(as_hours(lo), as_hours(hi))
    ok = np.isin(hours, series.times[series.valid_issues(HISTORY, N_LEAD)])
    hours = hours[ok]
    return hours, np.searchsorted(series.times, hours)


def legacy_decay(series, n_lead: int = N_LEAD) -> np.ndarray:
    """Version 1 decay: fitted on the fixed Mar-Jun 2023 window."""
    lo, hi = (as_hours(s) for s in LEGACY_DECAY_WINDOW)
    valid = series.times[series.valid_issues(HISTORY, n_lead)]
    pos = np.searchsorted(series.times, valid[(valid >= lo) & (valid < hi)])
    return decay_curve(series, pos, n_lead)


def diurnal_damping(series, positions: np.ndarray, n_lead: int = N_LEAD) -> np.ndarray:
    """Least-squares factor per lead for: map(t+L) - map(t+L-24) = r_L * (map(t) - map(t-24))."""
    positions = positions[positions >= 24]
    now = series.coef[positions] - series.coef[positions - 24]
    ok = np.isfinite(now).all(axis=1)
    rho = np.zeros(n_lead)
    for k in range(n_lead):
        p = positions + k + 1
        fut = series.coef[p] - series.coef[p - 24]
        good = ok & np.isfinite(fut).all(axis=1)
        den = float((now[good] ** 2).sum())
        rho[k] = float((now[good] * fut[good]).sum()) / den if den > 0 else 0.0
    return np.clip(rho, 0.0, 1.0)


def model_files(arm: str, modeldir: str) -> list[str]:
    files = sorted(glob.glob(os.path.join(modeldir, f"{arm}_s*.npz")))
    legacy = os.path.join(modeldir, f"{arm}.npz")
    if not files and os.path.exists(legacy):
        files = [legacy]
    return files


def load_model(path: str):
    with open(path[:-4] + ".json") as fh:
        meta = json.load(fh)
    net = Forecaster(n_in=meta["n_in"], n_hidden=meta["hidden"], n_lead=N_LEAD,
                     n_coef=256, n_emb=meta["emb"], n_head=meta.get("head", 64))
    net.load(dict(np.load(path)))
    return net, meta


def arm_forecast(net, meta, series_for, pos: np.ndarray, times: np.ndarray) -> np.ndarray:
    sa = series_for(meta["train_end"])
    if meta.get("reference", "climatology") != sa.reference:
        raise ValueError(f"model trained with reference {meta.get('reference', 'climatology')}, "
                         f"series built with {sa.reference}: use the matching config")
    if not meta["drivers"]:
        sa = sa.without_drivers()
    xa, _, _ = sa.batch(pos, HISTORY, N_LEAD)
    pred, _ = net.forward(xa.astype(np.float32))
    if meta.get("residual"):
        rho = np.asarray(meta["rho"])
        pred = pred + (sa.anomaly(pos) / sa.anom_std)[:, None, :] * rho[None, :, None]
    return sa.clim_at(times) + pred * sa.anom_std[None, None, :]


def c1pg_lookup(path: str, times: np.ndarray) -> np.ndarray:
    data = np.load(path)
    t = data["time"].astype(np.int64)
    c = data["coef"]
    out = np.full(times.shape + (c.shape[1],), np.nan, dtype=np.float32)
    pos = np.searchsorted(t, times)
    ok = (pos < t.size) & (t[np.clip(pos, 0, t.size - 1)] == times)
    out[ok] = c[pos[ok]]
    return out


def window_forecasts(series, series_for, window: tuple[str, str], models: list[str],
                     modeldir: str, with_iri: bool = False, omni=None, c1pg: str | None = None,
                     train_series=None, train_end: str = "2024-04-30",
                     train_start: str = "2021-12-25") -> dict:
    """Return forecasts (method -> (n, 24, 256)), truth, target times and issues."""
    lo, hi = window
    hours, pos = issue_positions(series, lo, hi)
    if hours.size == 0:
        # A window can fall outside the coefficient record, for example when the
        # archive has no maps for its days. Return an empty result so callers can
        # skip it instead of failing inside the model batch.
        n_coef = series.coef.shape[1]
        return {"forecasts": {}, "truth": np.zeros((0, N_LEAD, n_coef), dtype=np.float32),
                "times": np.zeros((0, N_LEAD), dtype=np.int64), "hours": hours,
                "pos": pos, "rho_train": np.ones(N_LEAD)}
    tidx = pos[:, None] + np.arange(1, N_LEAD + 1)[None, :]
    times = series.times[tidx]
    truth = series.coef[tidx]
    clim_fc = series.clim_at(times)
    anom_now = series.anomaly(pos)
    diurnal = series.coef[tidx - 24]

    ts = train_series if train_series is not None else series
    tr, _ = split_issues(ts, train_start, train_end, HISTORY, N_LEAD, stride=1, val_days=0)
    rho_train = decay_curve(ts, tr, N_LEAD) if tr.size else legacy_decay(series)
    rho_diurnal = diurnal_damping(ts, tr) if tr.size else np.zeros(N_LEAD)
    change_now = np.nan_to_num(series.coef[pos] - series.coef[np.maximum(pos - 24, 0)])  # 0 if yesterday is missing

    out = {
        "persistence": np.repeat(series.coef[pos][:, None, :], N_LEAD, axis=1),
        "diurnal_persistence": diurnal,
        "climatology": clim_fc,
        "anomaly_persistence": clim_fc + anom_now[:, None, :],
        "damped_anomaly": clim_fc + anom_now[:, None, :] * legacy_decay(series)[None, :, None],
        "damped_anomaly_train": clim_fc + anom_now[:, None, :] * rho_train[None, :, None],
        # v2.1 baseline: yesterday's map plus a damped share of today's change since yesterday
        "diurnal_damped": diurnal + change_now[:, None, :] * rho_diurnal[None, :, None],
    }
    if c1pg:
        out["c1pg"] = c1pg_lookup(c1pg, times)

    for arm in models:
        files = model_files(arm, modeldir)
        members = []
        for path in files:
            net, meta = load_model(path)
            fc = arm_forecast(net, meta, series_for, pos, times)
            members.append(fc)
            if len(files) > 1:
                out[f"{arm}@s{meta.get('seed', len(members) - 1)}"] = fc
        if members:
            out[arm] = np.mean(members, axis=0)

    if with_iri and omni is not None:
        from iri import vtec_coefficients

        uniq = np.unique(times)
        base = int(omni["time"][0])
        f107_hour = omni["f107"][np.clip(uniq - base, 0, omni["time"].size - 1)]
        daily: dict[str, list[float]] = {}
        for h, f in zip(uniq, f107_hour):
            daily.setdefault(str(np.datetime64(int(h), "h").astype("datetime64[D]")), []).append(float(f))
        f107_daily = {k: float(np.nanmean(v)) for k, v in daily.items()}
        coefs_iri, hours_iri = vtec_coefficients(list(uniq), f107_daily)
        lookup = {int(h): c for h, c in zip(hours_iri, coefs_iri)}
        out["iri"] = np.stack([np.stack([lookup[int(h)] for h in row]) for row in times])

    return {"forecasts": out, "truth": truth, "times": times, "hours": hours, "pos": pos,
            "rho_train": rho_train}
