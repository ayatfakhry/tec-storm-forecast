"""Evaluate the pre-registered hypotheses from ``results/per_issue.npz``.

H1-H4 are the version 1 rules, unchanged (``preregistration/PREREGISTRATION.md``).
H2r and H5-H8 are the version 2 rules (``preregistration/PREREGISTRATION_V2.md``),
written before any version 2 forecast was run.

The statistic for "RMSE over leads a-b in phase p" is the mean over those leads
of the per-lead RMSE, each per-lead RMSE taken over the issues whose target hour
is in phase p (the convention of v1 ``tables.py``). A relative gain of A over B
is 1 - stat(A) / stat(B). Intervals come from a paired moving-block bootstrap
over issue times (24-hour blocks): both methods are resampled together.
"""

from __future__ import annotations

import argparse
import csv
import os

import numpy as np

PRIMARY = ("may2024", "oct2024")
STORM = ("main", "recovery")


def stat(mse: np.ndarray, labels: np.ndarray, leads: tuple[int, int], phases) -> float:
    vals = []
    for lead in range(leads[0], leads[1] + 1):
        sel = np.isin(labels[:, lead - 1], phases) & np.isfinite(mse[:, lead - 1])
        if sel.any():
            vals.append(np.sqrt(mse[sel, lead - 1].mean()))
    return float(np.mean(vals)) if vals else float("nan")


class Window:
    def __init__(self, store, name: str, block_hours: int = 24):
        self.store, self.name = store, name
        self.hours = store[f"{name}|hours"]
        self.labels = store[f"{name}|labels"].astype(object)
        self.blocks = (self.hours - self.hours[0]) // block_hours

    def has(self, method: str) -> bool:
        return f"{self.name}|{method}" in self.store

    def mse(self, method: str) -> np.ndarray:
        return self.store[f"{self.name}|{method}"]

    def seeds(self, arm: str) -> dict:
        pre = f"{self.name}|{arm}@s"
        return {k[len(pre):]: self.store[k] for k in self.store.files if k.startswith(pre)}

    def gain(self, a: str, b: str, leads, phases, n_boot: int = 2000, seed: int = 0):
        """Relative gain of a over b, with a paired block-bootstrap 95 % interval."""
        ma, mb = self.mse(a), self.mse(b)
        common = np.isfinite(ma).all(axis=1) & np.isfinite(mb).all(axis=1)
        ma, mb, lab, blk = ma[common], mb[common], self.labels[common], self.blocks[common]
        sa, sb = stat(ma, lab, leads, phases), stat(mb, lab, leads, phases)
        point = 1 - sa / sb if sb > 0 else float("nan")
        uniq = np.unique(blk)
        if uniq.size < 2 or n_boot <= 0:
            return point, float("nan"), float("nan"), sa, sb, int(common.sum())
        rng = np.random.default_rng(seed)
        groups = [np.where(blk == u)[0] for u in uniq]
        boots = []
        for _ in range(n_boot):
            idx = np.concatenate([groups[j] for j in rng.integers(0, len(groups), len(groups))])
            xa, xb = stat(ma[idx], lab[idx], leads, phases), stat(mb[idx], lab[idx], leads, phases)
            if np.isfinite(xa) and np.isfinite(xb) and xb > 0:
                boots.append(1 - xa / xb)
        if not boots:
            return point, float("nan"), float("nan"), sa, sb, int(common.sum())
        return (point, float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)),
                sa, sb, int(common.sum()))

    def n_cells(self, leads, phases) -> int:
        return int(np.isin(self.labels[:, leads[0] - 1:leads[1]], phases).sum())


def evaluate(store, n_boot: int = 2000) -> list[dict]:
    names = sorted({k.split("|")[0] for k in store.files})
    wins = {n: Window(store, n) for n in names}
    rows: list[dict] = []

    def add(hyp, window, rule, value, status, lo=float("nan"), hi=float("nan"), detail=""):
        rows.append(dict(hypothesis=hyp, window=window, rule=rule, value=value, ci_lo=lo,
                         ci_hi=hi, status=status, detail=detail))

    def gain_row(hyp, w, a, b, leads, phases, rule, test):
        if w.name not in wins or not (w.has(a) and w.has(b)):
            add(hyp, w.name, rule, float("nan"), "not evaluable", detail=f"missing {a} or {b}")
            return None
        if w.n_cells(leads, phases) == 0:
            add(hyp, w.name, rule, float("nan"), "not evaluable", detail="no hours in that phase")
            return None
        g, lo, hi, sa, sb, n = w.gain(a, b, leads, phases, n_boot)
        status = "pass" if test(g, lo) else "fail"
        add(hyp, w.name, rule, g, status, lo, hi,
            f"{a} {sa:.2f} vs {b} {sb:.2f} TECU, {n} issues, {w.n_cells(leads, phases)} cells")
        return status

    # ---- version 1 rules, unchanged
    for name in PRIMARY:
        if name not in wins:
            continue
        w = wins[name]
        gain_row("H1", w, "m1", "persistence", (1, 6), ("main",),
                 "gain of M1 over persistence, leads 1-6, main phase >= 5 %", lambda g, lo: g >= 0.05)
        gain_row("H2", w, "m1", "persistence", (12, 24), ("main",),
                 "gain of M1 over persistence, leads 12-24, main phase <= 2 % (degradation reproduced)",
                 lambda g, lo: g <= 0.02)
        gain_row("H3", w, "m3", "m1", (12, 24), ("main",),
                 "gain of M3 over M1, leads 12-24, main phase >= 10 %", lambda g, lo: g >= 0.10)
        if w.has("m1") and w.has("m2"):
            per = [w.gain("m2", "m1", (k, k), ("main", "recovery", "quiet", "other"), 0)[0]
                   for k in range(1, 25)]
            worse = all(p < 0 for p in per)
            add("H4", name, "M2 worse than M1 at every lead (all hours)",
                float(np.mean(per)), "pass" if worse else "fail",
                detail=f"M2 worse at {sum(p < 0 for p in per)} of 24 leads; mean gain of M2 over M1 "
                       f"{np.mean(per) * 100:+.1f} %")
        else:
            add("H4", name, "M2 worse than M1 at every lead", float("nan"), "not evaluable")
    h4 = {r["window"]: r for r in rows if r["hypothesis"] == "H4" and r["status"] != "not evaluable"}
    if len(h4) == 2:
        larger_oct = h4["oct2024"]["value"] < h4["may2024"]["value"]
        both = all(r["status"] == "pass" for r in h4.values())
        add("H4", "both", "worse at every lead in both storms, gap larger in October",
            float("nan"), "pass" if both and larger_oct else "fail",
            detail=f"gap larger in October: {larger_oct}")

    # ---- version 2 rules
    for name in PRIMARY:
        if name not in wins:
            continue
        w = wins[name]
        gain_row("H2r", w, "m1", "c1pg", (9, 24), STORM,
                 "M1 worse than CODE c1pg at leads 9-24, storm phases (degradation reproduced if gain < 0)",
                 lambda g, lo: g < 0)
        gain_row("H5", w, "m1", "damped_anomaly_train", (1, 6), STORM,
                 "gain of M1 over damped persistence, leads 1-6, storm phases >= -2 %",
                 lambda g, lo: g >= -0.02)
        gain_row("H6", w, "m1", "diurnal_persistence", (19, 24), STORM,
                 "gain of M1 over diurnal persistence, leads 19-24, storm phases >= 10 %",
                 lambda g, lo: g >= 0.10)
        if w.has("m3") and w.has("m1") and w.n_cells((12, 24), STORM) == 0:
            add("H7", name, "M3 vs M1 with seed spread", float("nan"), "not evaluable",
                detail="no hours in that phase")
        elif w.has("m3") and w.has("m1"):
            g, lo, hi, sa, sb, n = w.gain("m3", "m1", (12, 24), STORM, n_boot)
            s1, s3 = w.seeds("m1"), w.seeds("m3")
            pairs = sorted(set(s1) & set(s3))
            seed_gains = [1 - stat(s3[k], w.labels, (12, 24), STORM) / stat(s1[k], w.labels, (12, 24), STORM)
                          for k in pairs]
            spread = float(np.std(seed_gains, ddof=1)) if len(seed_gains) > 1 else float("nan")
            ok = g >= 0.10 and lo > 0 and (np.isfinite(spread) and g > 2 * spread)
            add("H7", name, "gain of M3 over M1, leads 12-24, storm phases >= 10 %, interval above 0, "
                "and above twice the seed spread", g, "pass" if ok else "fail", lo, hi,
                f"M3 {sa:.2f} vs M1 {sb:.2f} TECU; seed-pair gains {np.round(seed_gains, 3).tolist()}, "
                f"spread {spread:.3f}")
        else:
            add("H7", name, "M3 vs M1 with seed spread", float("nan"), "not evaluable")

    extra = [n for n in names if n not in PRIMARY and not n.startswith("quiet")]
    results = []
    for name in extra:
        w = wins[name]
        s5 = gain_row("H8.H5", w, "m1", "damped_anomaly_train", (1, 6), STORM,
                      "H5 rule on an additional storm", lambda g, lo: g >= -0.02)
        s6 = gain_row("H8.H6", w, "m1", "diurnal_persistence", (19, 24), STORM,
                      "H6 rule on an additional storm", lambda g, lo: g >= 0.10)
        if s5 and s6:
            results.append(s5 == "pass" and s6 == "pass")
    if len(results) >= 3:
        frac = float(np.mean(results))
        add("H8", "extra", "H5 and H6 hold in at least 2/3 of the additional storms", frac,
            "pass" if frac >= 2 / 3 else "fail", detail=f"{sum(results)} of {len(results)} storms")
    else:
        add("H8", "extra", "H5 and H6 hold in at least 2/3 of the additional storms", float("nan"),
            "not evaluable", detail=f"{len(results)} additional storms scored (need 3)")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--per-issue", default="results/per_issue.npz")
    ap.add_argument("--out", default="results/hypotheses.csv")
    ap.add_argument("--boot", type=int, default=2000)
    args = ap.parse_args(argv)
    rows = evaluate(np.load(args.per_issue, allow_pickle=False), args.boot)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        v = "" if not np.isfinite(r["value"]) else f"{r['value'] * 100:+.1f} %"
        print(f"{r['hypothesis']:6s} {r['window']:10s} {r['status']:14s} {v:>9s}  {r['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
