"""Merge several evaluate.py output directories into one metrics.csv and per_issue.npz.

`evaluate.py` builds the coefficient series once (about 90 s on the 2024-2025
record) and then scores each window in a few seconds. On a machine that kills a
command after two minutes, the run has to be split by window; this script puts
the pieces back together without recomputing anything.

Usage:
    python3 scripts/merge_evaluate.py --out results --parts build/e1 build/e2 ...
"""
from __future__ import annotations

import argparse
import csv
import os
import sys

import numpy as np


def read_rows(path: str):
    with open(path, newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        rows = [row for row in reader]
    return header, rows


def merge_metrics(paths, out_path: str) -> int:
    """Concatenate metrics.csv files; every file must share the same header."""
    header = None
    rows = []
    for path in paths:
        h, r = read_rows(path)
        if header is None:
            header = h
        elif h != header:
            raise ValueError(f"different columns in {path}")
        rows.extend(r)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)
    return len(rows)


def merge_per_issue(paths, out_path: str) -> int:
    """Union of the arrays in several per_issue.npz files; no key may collide."""
    store = {}
    for path in paths:
        with np.load(path, allow_pickle=True) as d:
            for key in d.files:
                if key in store:
                    raise ValueError(f"duplicate key {key} in {path}")
                store[key] = d[key]
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    np.savez(out_path, **store)
    return len(store)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--parts", nargs="+", required=True, help="evaluate.py output directories")
    ap.add_argument("--out", default="results", help="directory for metrics.csv and per_issue.npz")
    args = ap.parse_args(argv)
    metrics = [os.path.join(p, "metrics.csv") for p in args.parts]
    per_issue = [os.path.join(p, "per_issue.npz") for p in args.parts]
    for path in metrics + per_issue:
        if not os.path.exists(path):
            print(f"missing {path}", file=sys.stderr)
            return 2
    n_rows = merge_metrics(metrics, os.path.join(args.out, "metrics.csv"))
    n_keys = merge_per_issue(per_issue, os.path.join(args.out, "per_issue.npz"))
    print(f"merged {len(args.parts)} parts: {n_rows} metric rows, {n_keys} arrays -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
