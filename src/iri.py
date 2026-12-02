"""IRI-2020 vertical TEC on the IONEX grid, used as the physics baseline.

pyIRI is the reference Python implementation of IRI; it is evaluated on a
coarser grid than the maps (5 deg latitude, 10 deg longitude) and then expanded
to the same degree-15 spherical harmonic basis, so the comparison with the
data-driven forecasts is made on identical footing.
"""

from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyIRI import main_library as ml  # noqa: E402

from spherical_harmonics import analyse, analysis_operator  # noqa: E402

COEFF_DIR = os.path.join(os.path.dirname(ml.__file__), "coefficients")


def vtec_map(year: int, month: int, day: int, hours: np.ndarray, f107: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return VTEC (TECU) on a coarse grid for the given UT hours."""
    alon, alat, alon_2d, alat_2d = ml.set_geo_grid(10.0, 5.0)
    aalt = ml.set_alt_grid(10.0)
    aUT = np.asarray(hours, dtype=float)
    out = ml.IRI_density_1day(year, month, day, aUT, alon, alat, aalt, f107, COEFF_DIR)
    edp = np.asarray(out[-1] if isinstance(out, tuple) else out)
    vtec = np.asarray(ml.edp_to_vtec(edp, aalt, min_alt=90.0, max_alt=1000.0))
    lat_axis = np.unique(alat)
    lon_axis = np.unique(alon)
    # pyIRI flattens with latitude varying fastest
    vtec = vtec.reshape(len(aUT), lon_axis.size, lat_axis.size).transpose(0, 2, 1)
    return vtec, lat_axis, lon_axis


def vtec_coefficients(days: list, f107_by_day: dict) -> tuple[np.ndarray, np.ndarray]:
    """Degree-15 coefficients of IRI VTEC for a list of hours (datetime64[h])."""
    hours = np.array(days, dtype="datetime64[h]")
    out = []
    times = []
    for day in np.unique(hours.astype("datetime64[D]")):
        sel = np.where(hours.astype("datetime64[D]") == day)[0]
        ut = (hours[sel] - day).astype(int).astype(float)
        d = day.astype("datetime64[D]").item()
        vtec, lat, lon = vtec_map(d.year, d.month, d.day, ut, f107_by_day[str(day)])
        op = analysis_operator(lat, lon)
        out.append(analyse(vtec, op))
        times.append(hours[sel])
    hours_out = np.concatenate(times).astype("datetime64[h]").astype(np.int64)
    return np.concatenate(out), hours_out
