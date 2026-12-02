"""Real spherical harmonic analysis and synthesis on the IONEX grid.

The global TEC field is expanded to degree 15, which is exactly 256 real
coefficients -- the representation used by the LSTM forecaster.  The basis is
4-pi normalised so that coefficients are directly comparable in TECU.
"""

from __future__ import annotations

import numpy as np

NMAX = 15
NCOEF = (NMAX + 1) ** 2  # 256


def _legendre(nmax: int, x: np.ndarray) -> np.ndarray:
    """Associated Legendre functions P[n, m](x) without the Condon-Shortley phase."""
    x = np.asarray(x, dtype=float)
    p = np.zeros((nmax + 1, nmax + 1, x.size))
    p[0, 0] = 1.0
    s = np.sqrt(np.maximum(0.0, 1.0 - x * x))
    for m in range(1, nmax + 1):
        p[m, m] = (2 * m - 1) * s * p[m - 1, m - 1]
    for m in range(0, nmax + 1):
        if m + 1 <= nmax:
            p[m + 1, m] = (2 * m + 1) * x * p[m, m]
        for n in range(m + 2, nmax + 1):
            p[n, m] = ((2 * n - 1) * x * p[n - 1, m] - (n + m - 1) * p[n - 2, m]) / (n - m)
    return p


def _normalisation(nmax: int) -> np.ndarray:
    """4-pi normalisation factors for real spherical harmonics."""
    from math import factorial

    fac = np.zeros((nmax + 1, nmax + 1))
    for n in range(nmax + 1):
        for m in range(n + 1):
            fac[n, m] = np.sqrt(
                (2 * n + 1) * (2 if m else 1) * factorial(n - m) / factorial(n + m)
            )
    return fac


def basis_matrix(lat: np.ndarray, lon: np.ndarray, nmax: int = NMAX) -> np.ndarray:
    """Basis matrix of shape (n_lat * n_lon, (nmax + 1) ** 2)."""
    p = _legendre(nmax, np.sin(np.deg2rad(lat)))
    norm = _normalisation(nmax)
    lam = np.deg2rad(lon)
    cols = []
    for n in range(nmax + 1):
        for m in range(n + 1):
            leg = norm[n, m] * p[n, m]
            cols.append(leg[:, None] * np.cos(m * lam)[None, :])
            if m > 0:
                cols.append(leg[:, None] * np.sin(m * lam)[None, :])
    return np.stack(cols, axis=-1).reshape(-1, (nmax + 1) ** 2)


def analysis_operator(lat: np.ndarray, lon: np.ndarray, nmax: int = NMAX) -> np.ndarray:
    """Least-squares operator mapping a flattened map to coefficients."""
    b = basis_matrix(lat, lon, nmax)
    w = np.sqrt(np.clip(np.cos(np.deg2rad(lat)), 0.0, None))
    weight = np.repeat(w, lon.size)
    aw = b * weight[:, None]
    return np.linalg.pinv(aw) * weight[None, :]


def analyse(maps: np.ndarray, op: np.ndarray) -> np.ndarray:
    """Coefficients for an array of maps with shape (..., n_lat, n_lon)."""
    shape = maps.shape[:-2]
    flat = maps.reshape(-1, maps.shape[-2] * maps.shape[-1])
    return (op @ flat.T).T.reshape(*shape, -1)


def synthesise(coefs: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Grid values from coefficients: (..., ncoef) -> (..., n_grid_points)."""
    shape = coefs.shape[:-1]
    flat = coefs.reshape(-1, coefs.shape[-1])
    return (b @ flat.T).T.reshape(*shape, b.shape[0])


def synthesise_map(coefs: np.ndarray, b: np.ndarray, n_lat: int, n_lon: int) -> np.ndarray:
    """Grid values reshaped to (..., n_lat, n_lon)."""
    return synthesise(coefs, b).reshape(*coefs.shape[:-1], n_lat, n_lon)
