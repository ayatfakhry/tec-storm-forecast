"""Evidence for the v1 review, on synthetic data with the real dates and shapes.

Run: python3 review/evidence.py
"""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from features import as_hours, build, split_issues


def phase_labels(times, dst, lo, hi):
    """The v1 function, copied unchanged from src/evaluate.py of version 1.0.0."""
    sel = (times >= lo) & (times < hi)
    labels = np.full(times.size, "", dtype=object)
    d = np.asarray(dst)[sel]
    if d.size == 0:
        return labels
    imin = int(np.nanargmin(d))
    below = np.where(d < -50)[0]
    start = int(below[0]) if below.size else 0
    end = int(below[-1]) if below.size else d.size - 1
    idx = np.where(sel)[0]
    labels[idx] = "quiet"
    labels[idx[start:imin + 1]] = "main"
    labels[idx[imin:end + 1]] = "recovery"
    return labels

rng = np.random.default_rng(0)
t0 = as_hours("2021-12-25T00"); t1 = as_hours("2024-12-31T23")
times = np.arange(t0, t1 + 1)
coef = rng.normal(size=(times.size, 256)).astype(np.float32)
d = tempfile.mkdtemp()
np.savez(f"{d}/c.npz", time=times, coef=coef, lat=np.arange(87.5, -88, -2.5), lon=np.arange(-180, 181, 5.))
om = {"time": times}
for k in ("f107", "kp", "dst", "ae", "bz", "ey", "pdyn", "vsw"):
    om[k] = rng.normal(size=times.size)
np.savez(f"{d}/o.npz", **om)

# --- 1. v1 training-issue selection (split_issues mode="legacy" is v1 train.py line for line)
for arm, train_end in (("m1", "2024-04-30"), ("m2", "2022-12-31")):
    s = build(f"{d}/c.npz", f"{d}/o.npz", "2021-12-25", train_end)
    train, _ = split_issues(s, "2021-12-25", train_end, 24, 24, stride=2, mode="legacy")
    tt = s.times[train]
    after = (tt > as_hours(train_end)).sum()
    may = ((tt >= as_hours("2024-05-09")) & (tt < as_hours("2024-05-14"))).sum()
    octo = ((tt >= as_hours("2024-10-08")) & (tt < as_hours("2024-10-13"))).sum()
    print(f"{arm}: train_end {train_end}: {train.size} training issues, {after} issued after train_end, "
          f"{may} inside May-2024 test window, {octo} inside Oct-2024 test window")

# --- 2. phase labels on the flattened (issue, lead) target times
lo_h, hi_h = as_hours("2024-05-09T00"), as_hours("2024-05-14T00")
hours = np.arange(lo_h - 48, hi_h + 72)
x = (hours - as_hours("2024-05-11T02")).astype(float)
dst = np.where(x < -8, -20 + 0 * x, np.where(x <= 0, -20 - 386 * (x + 8) / 8, -406 * np.exp(-x / 30)))
issues = np.arange(lo_h, hi_h)
tgt = issues[:, None] + np.arange(1, 25)[None, :]
dst_of = lambda h: dst[h - hours[0]]
v1 = phase_labels(tgt.reshape(-1), dst_of(tgt.reshape(-1)), lo_h, hi_h).reshape(tgt.shape)
# chronological truth
d_h = dst_of(np.arange(lo_h, hi_h + 24)); hh = np.arange(lo_h, hi_h + 24)
imin = hh[np.argmin(d_h)]; first = hh[np.where(d_h < -50)[0][0]]
end = hh[np.where((hh > imin) & (d_h > -50))[0][0]] if ((hh > imin) & (d_h > -50)).any() else hh[-1] + 1
true = np.where((tgt >= first) & (tgt <= imin), "main",
        np.where((tgt > imin) & (tgt < end), "recovery",
        np.where(np.abs(dst_of(tgt)) < 30, "quiet", "other")))
print(f"phase labels: {np.mean(v1 != true) * 100:.1f}% of (issue, lead) cells differ from chronological labels;"
      f" v1 main cells {np.sum(v1 == 'main')}, chronological main cells {np.sum(true == 'main')};"
      f" v1 'quiet' cells with |Dst|>=30: {np.sum((v1 == 'quiet') & (np.abs(dst_of(tgt)) >= 30))};"
      f" unlabelled (target after window end) {np.sum(v1 == '')}")
