"""Assemble the modelling arrays from the coefficient series and OMNI drivers.

The series is put on a continuous hourly grid so that windowing is trivial;
hours without a map are NaN and any sample that touches them is dropped.  The
climatology is the monthly-hourly mean of the coefficients over the training
window only, which is also the no-skill baseline the network has to beat.

Version 2 changes (see CHANGELOG):

* ``split_issues`` restricts training samples to the arm's own training period.
  In version 1 every valid hour of the record, including both test storms, was
  a training sample for every arm; only climatology and scaling respected the
  training end date.
* Validation is the last ``val_days`` of the training period, with a purge gap,
  so that no validation input or target overlaps a training target.
* Driver gaps are filled forward in time only (no future values).

Version 2.1 (exploratory, chosen after the version 2 results): ``reference=
"recent27"`` replaces the fixed monthly-hourly climatology by the mean of the
same UT hour over the previous 27 days. The version 2 run showed the fixed
climatology, built from 2021-2024, has too small a diurnal cycle for the
2024-2025 solar maximum; the anomaly and the damped-persistence forecast then
relax towards the wrong shape, and yesterday's map beats both. The 27-day
reference uses only maps at least 24 hours older than the hour it describes,
so for leads up to 24 hours it is known at issue time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

NCOEF = 256
DRIVERS = ("f107", "kp", "dst", "ae", "bz", "ey", "pdyn", "vsw")
TIME_FEATURES = 4  # sin/cos of hour angle and of day-of-year
MAX_FILL_HOURS = 6


def as_hours(s: str) -> int:
    """Hours since 1970 for an ISO date or date-hour string."""
    return int(np.datetime64(s).astype("datetime64[h]").astype(np.int64))


def end_of_day(s: str) -> int:
    """Last hour (23 UT) of the day named by an ISO date."""
    return int(np.datetime64(s, "D").astype("datetime64[h]").astype(np.int64)) + 23


def hourly_grid(times_h: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Map arbitrary hourly stamps onto a gapless grid; return grid and index."""
    t0, t1 = int(times_h.min()), int(times_h.max())
    grid = np.arange(t0, t1 + 1)
    idx = np.searchsorted(grid, times_h)
    return grid, idx


def month_hour(times_h: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    dt = np.asarray(times_h).astype("datetime64[h]")
    months = dt.astype("datetime64[M]").astype(int) % 12
    hours = (np.asarray(times_h) % 24).astype(int)
    return months, hours


def time_features(times_h: np.ndarray) -> np.ndarray:
    hour_angle = 2 * np.pi * (times_h % 24) / 24.0
    dt = times_h.astype("datetime64[h]").astype("datetime64[D]")
    doy = (dt - dt.astype("datetime64[Y]")).astype(int)
    year_angle = 2 * np.pi * doy / 365.25
    return np.stack([np.sin(hour_angle), np.cos(hour_angle),
                     np.sin(year_angle), np.cos(year_angle)], axis=1)


@dataclass
class Series:
    """Hourly coefficient series with drivers, climatology and scaling."""

    times: np.ndarray          # (N,) int64 hours since epoch
    coef: np.ndarray           # (N, 256) float32, NaN where missing
    drivers: np.ndarray        # (N, nd) float32, NaN where missing
    clim: np.ndarray           # (12, 24, 256) float32
    coef_mean: np.ndarray      # (256,)
    coef_std: np.ndarray       # (256,)
    anom_std: np.ndarray       # (256,)
    drv_mean: np.ndarray
    drv_std: np.ndarray
    ref: np.ndarray | None = None          # (N, 256) recent reference, or None for climatology
    reference: str = "climatology"

    @property
    def n(self) -> int:
        return self.times.size

    def clim_at(self, times: np.ndarray) -> np.ndarray:
        """Reference field (climatology or 27-day mean) at the given grid hours."""
        if self.ref is not None:
            return self.ref[np.searchsorted(self.times, times)]
        m, h = month_hour(times)
        return self.clim[m, h]

    def anomaly(self, i: np.ndarray) -> np.ndarray:
        return self.coef[i] - self.clim_at(self.times[i])

    def without_drivers(self) -> "Series":
        return Series(**{**self.__dict__, "drivers": np.zeros_like(self.drivers)})

    def batch(self, issue: np.ndarray, history: int, n_lead: int):
        """Input windows and normalised anomaly targets for issue indices."""
        off = np.arange(-history + 1, 1)
        hidx = issue[:, None] + off[None, :]
        xc = self.coef[hidx]                                  # (b, T, 256)
        xt = time_features(self.times[hidx].reshape(-1)).reshape(issue.size, history, -1)
        xd = self.drivers[hidx]                               # (b, T, nd)
        x = np.concatenate([(xc - self.coef_mean) / self.coef_std, xd, xt], axis=2)
        lead = np.arange(1, n_lead + 1)
        tidx = issue[:, None] + lead[None, :]
        y = (self.coef[tidx] - self.clim_at(self.times[tidx])) / self.anom_std
        return x.astype(np.float32), y.astype(np.float32), tidx

    def valid_issues(self, history: int, n_lead: int) -> np.ndarray:
        ok = np.isfinite(self.coef).all(axis=1) & np.isfinite(self.drivers).all(axis=1)
        run = np.ones(self.n, dtype=bool)
        for k in range(-history + 1, n_lead + 1):
            shifted = np.zeros(self.n, dtype=bool)
            if k < 0:
                shifted[-k:] = ok[:k]
            elif k > 0:
                shifted[:-k] = ok[k:]
            else:
                shifted = ok
            run &= shifted
        return np.where(run)[0]


def split_issues(series: Series, train_start: str, train_end: str, history: int, n_lead: int,
                 stride: int = 2, val_days: int = 120, mode: str = "v2",
                 legacy_val=("2023-03-01", "2023-07-01")) -> tuple[np.ndarray, np.ndarray]:
    """Training and validation issue positions.

    ``mode="v2"``: every input hour and every target hour of a training or
    validation sample lies inside [train_start, train_end]; validation is the
    last ``val_days`` days; training samples end (last target) before the first
    validation input, so the two sets share no hour.

    ``mode="legacy"`` reproduces version 1 exactly: every valid hour of the
    whole record outside a fixed 2023 window, whatever the arm's training end.
    """
    valid = series.valid_issues(history, n_lead)
    valid = valid[valid % stride == 0] if mode == "legacy" else valid
    t = series.times[valid]
    if mode == "legacy":
        lo, hi = as_hours(legacy_val[0]), as_hours(legacy_val[1])
        return valid[(t < lo) | (t >= hi)], valid[(t >= lo) & (t < hi)]
    if mode != "v2":
        raise ValueError(f"unknown split mode {mode}")
    t_lo, t_hi = as_hours(train_start), end_of_day(train_end)
    inside = (t - history + 1 >= t_lo) & (t + n_lead <= t_hi)
    val_lo = t_hi - val_days * 24 + 1
    val = inside & (t - history + 1 >= val_lo)
    train = inside & (t + n_lead < val_lo) & (valid % stride == 0)
    return valid[train], valid[val]


def decay_curve(series: Series, positions: np.ndarray, n_lead: int) -> np.ndarray:
    """Least-squares anomaly decay factor per lead, pooled over coefficients."""
    anom = series.anomaly(positions)
    rho = np.ones(n_lead)
    den = float((anom * anom).sum())
    for k in range(n_lead):
        fut = series.anomaly(positions + k + 1)
        rho[k] = float((anom * fut).sum()) / den if den > 0 else 0.0
    return np.clip(rho, 0.0, 1.0)


def fill_forward(col: np.ndarray, max_gap: int = MAX_FILL_HOURS) -> np.ndarray:
    """Carry the last valid value forward over gaps of at most ``max_gap`` hours."""
    out = col.copy()
    last, run = np.nan, 0
    for i in range(out.size):
        if np.isfinite(out[i]):
            last, run = out[i], 0
        else:
            run += 1
            if run <= max_gap and np.isfinite(last):
                out[i] = last
    # a gap longer than max_gap stays missing over its whole length
    bad = ~np.isfinite(col)
    i = 0
    while i < col.size:
        if bad[i]:
            j = i
            while j < col.size and bad[j]:
                j += 1
            if j - i > max_gap:
                out[i:j] = np.nan
            i = j
        else:
            i += 1
    return out


def fill_interpolate(col: np.ndarray, max_gap: int = MAX_FILL_HOURS) -> np.ndarray:
    """Version 1 behaviour: linear interpolation (uses the next valid value)."""
    bad = ~np.isfinite(col)
    if not bad.any() or (~bad).sum() <= 10:
        return col
    idx = np.arange(col.size)
    filled = np.interp(idx, idx[~bad], col[~bad])
    run_len, count = np.zeros(col.size, dtype=int), 0
    for i in range(col.size):
        count = count + 1 if bad[i] else 0
        run_len[i] = count
    return np.where(bad & ~(run_len > max_gap), filled, col)


def recent_reference(coef: np.ndarray, days: int = 27, min_days: int = 14) -> tuple[np.ndarray, np.ndarray]:
    """Mean of the same UT hour over the previous ``days`` days, and the count used.

    Row i averages rows i-24, i-48, ..., i-24*days (an hourly gapless grid).
    """
    n = coef.shape[0]
    tot = np.zeros(coef.shape, dtype=np.float64)
    cnt = np.zeros(n, dtype=np.int32)
    ok = np.isfinite(coef).all(axis=1)
    for k in range(1, days + 1):
        lag = 24 * k
        if lag >= n:
            break
        src = coef[:-lag]
        good = ok[:-lag]
        tot[lag:][good] += src[good]
        cnt[lag:] += good
    ref = np.full(coef.shape, np.nan, dtype=np.float32)
    enough = cnt >= min_days
    ref[enough] = (tot[enough] / cnt[enough, None]).astype(np.float32)
    return ref, cnt


def build(coefficients_npz: str, omni_npz: str, train_start: str, train_end: str,
          causal_drivers: bool = True, reference: str = "climatology", ref_days: int = 27) -> Series:
    coef_data = np.load(coefficients_npz)
    times_h = coef_data["time"].astype(np.int64)
    coefs = coef_data["coef"].astype(np.float32)

    grid, idx = hourly_grid(times_h)
    coef = np.full((grid.size, NCOEF), np.nan, dtype=np.float32)
    coef[idx] = coefs

    omni = np.load(omni_npz)
    drv = np.full((grid.size, len(DRIVERS)), np.nan, dtype=np.float32)
    otime = omni["time"].astype(np.int64)
    pos = np.searchsorted(otime, grid)
    inside = pos < otime.size
    pos_c = np.clip(pos, 0, otime.size - 1)
    match = inside & (otime[pos_c] == grid)
    for j, name in enumerate(DRIVERS):
        drv[match, j] = omni[name][pos_c[match]]

    t0, t1 = as_hours(train_start), end_of_day(train_end)
    train = (grid >= t0) & (grid <= t1) & np.isfinite(coef).all(axis=1)

    months, hours = month_hour(grid)
    clim = np.zeros((12, 24, NCOEF), dtype=np.float32)
    for m in range(12):
        for h in range(24):
            sel = train & (months == m) & (hours == h)
            clim[m, h] = coef[sel].mean(axis=0) if sel.any() else np.nan
    # an empty cell (a calendar month absent from the training period) falls back
    # to the mean for that hour of day over all training months, then to the
    # overall mean; v1 fell back to a flat monthly or overall mean and lost the
    # diurnal cycle
    global_mean = coef[train].mean(axis=0)
    hour_mean = np.stack([coef[train & (hours == h)].mean(axis=0) if (train & (hours == h)).any()
                          else global_mean for h in range(24)])
    for m in range(12):
        for h in range(24):
            cell = clim[m, h]
            if not np.isfinite(cell).all():
                clim[m, h] = np.where(np.isfinite(cell), cell, hour_mean[h])

    ref = None
    if reference == "recent27":
        ref, _ = recent_reference(coef, ref_days)
        fallback = clim[months, hours]
        ref = np.where(np.isfinite(ref), ref, fallback).astype(np.float32)
    elif reference != "climatology":
        raise ValueError(f"unknown reference {reference}")
    coef_mean = coef[train].mean(axis=0)
    coef_std = coef[train].std(axis=0) + 1e-6
    base = ref[train] if ref is not None else clim[months[train], hours[train]]
    anom = coef[train] - base
    anom_std = anom.std(axis=0) + 1e-6

    fill = fill_forward if causal_drivers else fill_interpolate
    for j in range(drv.shape[1]):
        drv[:, j] = fill(drv[:, j])

    drv_mean = np.nanmean(drv[train], axis=0)
    drv_std = np.nanstd(drv[train], axis=0) + 1e-6
    drv = (drv - drv_mean) / drv_std

    return Series(grid, coef, drv.astype(np.float32), clim, coef_mean, coef_std, anom_std,
                  drv_mean, drv_std, ref, reference)
