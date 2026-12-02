"""A window with no data must be skipped, not crash the scoring run."""

import numpy as np

from features import build
from forecast import window_forecasts


def test_window_outside_the_record_returns_empty(synthetic):
    s = build(synthetic["cfg"]["coefficients"], synthetic["cfg"]["omni"], "2023-09-01", "2024-03-31")
    fc = window_forecasts(s, lambda _end: s, ("2026-03-01T00", "2026-03-05T00"), ["m1"],
                          synthetic["folder"])
    assert fc["hours"].size == 0
    assert fc["forecasts"] == {}
    assert fc["truth"].shape[0] == 0
    assert fc["times"].shape == (0, 24)
    assert np.isfinite(fc["rho_train"]).all()


def test_window_partly_outside_the_record_keeps_the_covered_hours(synthetic):
    s = build(synthetic["cfg"]["coefficients"], synthetic["cfg"]["omni"], "2023-09-01", "2024-03-31")
    fc = window_forecasts(s, lambda _end: s, ("2024-06-25T00", "2024-07-05T00"), [], synthetic["folder"])
    assert fc["hours"].size > 0
    limit = int(np.datetime64("2024-07-01").astype("datetime64[h]").astype(np.int64))
    assert int(fc["hours"].max()) < limit
