"""The truth check's gap finder."""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from check_truth import gaps  # noqa: E402


def test_gaps_finds_runs_longer_than_threshold():
    ok = np.array([True] * 5 + [False] * 30 + [True] * 3 + [False] * 10 + [True] * 2)
    grid = np.arange(ok.size, dtype=np.int64)
    assert gaps(ok, grid, min_hours=24) == [(np.datetime64(5, "h"), np.datetime64(34, "h"), 30)]


def test_gaps_ignores_short_and_trailing_runs():
    ok = np.array([False] * 40 + [True] * 2 + [False] * 5)
    grid = np.arange(ok.size, dtype=np.int64)
    assert gaps(ok, grid, min_hours=24) == [(np.datetime64(0, "h"), np.datetime64(39, "h"), 40)]


def test_gaps_empty_when_complete():
    ok = np.ones(48, dtype=bool)
    assert gaps(ok, np.arange(48, dtype=np.int64)) == []
