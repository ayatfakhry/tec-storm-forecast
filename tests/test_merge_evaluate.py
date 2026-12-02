"""Merging split evaluate.py outputs."""

import csv
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

from merge_evaluate import merge_metrics, merge_per_issue  # noqa: E402


def _part(tmp_path, name, rows, arrays):
    d = tmp_path / name
    d.mkdir()
    with open(d / "metrics.csv", "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["window", "method", "band", "phase", "lead", "rmse"])
        writer.writerows(rows)
    np.savez(d / "per_issue.npz", **arrays)
    return str(d)


def test_merge_metrics_concatenates_rows(tmp_path):
    a = _part(tmp_path, "a", [["may2024", "m1", "global", "all", 1, 1.0]], {"may2024|hours": np.arange(3)})
    b = _part(tmp_path, "b", [["oct2024", "m1", "global", "all", 1, 2.0]], {"oct2024|hours": np.arange(4)})
    out = str(tmp_path / "out" / "metrics.csv")
    n = merge_metrics([os.path.join(a, "metrics.csv"), os.path.join(b, "metrics.csv")], out)
    assert n == 2
    with open(out, newline="") as fh:
        rows = list(csv.reader(fh))
    assert rows[0][0] == "window"
    assert [r[0] for r in rows[1:]] == ["may2024", "oct2024"]


def test_merge_per_issue_unions_keys(tmp_path):
    a = _part(tmp_path, "a", [], {"may2024|hours": np.arange(3)})
    b = _part(tmp_path, "b", [], {"oct2024|hours": np.arange(4)})
    out = str(tmp_path / "out" / "per_issue.npz")
    n = merge_per_issue([os.path.join(a, "per_issue.npz"), os.path.join(b, "per_issue.npz")], out)
    assert n == 2
    with np.load(out) as d:
        assert d["oct2024|hours"].size == 4


def test_merge_rejects_collisions_and_bad_headers(tmp_path):
    a = _part(tmp_path, "a", [["x", "m1", "global", "all", 1, 1.0]], {"x|hours": np.arange(2)})
    b = _part(tmp_path, "b", [["x", "m1", "global", "all", 1, 2.0]], {"x|hours": np.arange(2)})
    with pytest.raises(ValueError):
        merge_per_issue([os.path.join(a, "per_issue.npz"), os.path.join(b, "per_issue.npz")],
                        str(tmp_path / "out.npz"))
    with open(os.path.join(b, "metrics.csv"), "w", newline="") as fh:
        fh.write("window,method,other\n")
    with pytest.raises(ValueError):
        merge_metrics([os.path.join(a, "metrics.csv"), os.path.join(b, "metrics.csv")],
                      str(tmp_path / "out.csv"))
