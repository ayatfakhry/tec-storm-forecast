"""The truncation summary used by the manuscript's method section."""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from diagnostics import truncation_stats, truncation_table  # noqa: E402


def _write(tmp_path, rms, hours):
    path = tmp_path / "coef.npz"
    np.savez(path, truncation_rms=np.asarray(rms, dtype=float),
             time=np.asarray(hours, dtype=np.int64), coef=np.zeros((len(hours), 4)))
    return str(path)


def test_truncation_stats_reports_stored_values(tmp_path):
    rms = [0.1, 0.2, 0.3, 0.4, 10.0]
    hours = [0, 1, 2, 3, 4]
    path = _write(tmp_path, rms, hours)
    s = truncation_stats(path)
    assert s["maps"] == 5
    assert s["median"] == pytest.approx(0.3)
    assert s["p95"] == pytest.approx(float(np.percentile(rms, 95)))
    assert s["max"] == pytest.approx(10.0)
    assert s["max_hour"] == str(np.datetime64(4, "h"))


def test_truncation_stats_skips_nan_and_rejects_empty(tmp_path):
    path = _write(tmp_path, [0.2, np.nan, 0.4], [0, 1, 2])
    s = truncation_stats(path)
    assert s["maps"] == 2
    assert s["max"] == pytest.approx(0.4)
    assert "0.400" in truncation_table([path])
    empty = _write(tmp_path, [], [])
    with pytest.raises(ValueError):
        truncation_stats(empty)
