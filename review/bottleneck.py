"""Can the v1 architecture copy the current anomaly? Synthetic AR(1) test.

Run: python3 review/bottleneck.py [epochs]   (about 2 minutes for 15 epochs)
The residual run uses the v1 output initialisation, not the v2 zero start.
"""
import os, sys, time, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from features import as_hours, build
from model import Forecaster

rng = np.random.default_rng(0)
times = np.arange(as_hours("2022-01-01"), as_hours("2023-06-30"))
n = np.repeat(np.arange(16), [2 * k + 1 for k in range(16)])          # degree of each coefficient
amp = 8.0 / (n + 1.0)                                                # TECU-like spectrum
rho = 0.97
an = np.zeros((times.size, 256))
for k in range(1, times.size):
    an[k] = rho * an[k - 1] + np.sqrt(1 - rho ** 2) * amp * rng.normal(size=256)
hour = times % 24
clim = amp * 3 * np.cos(2 * np.pi * (hour[:, None] / 24 + rng.random(256)[None, :]))
coef = (clim + an).astype(np.float32)
d = tempfile.mkdtemp()
np.savez(f"{d}/c.npz", time=times, coef=coef, lat=np.zeros(1), lon=np.zeros(1))
om = {"time": times, **{k: np.zeros(times.size) for k in ("f107", "kp", "dst", "ae", "bz", "ey", "pdyn", "vsw")}}
np.savez(f"{d}/o.npz", **om)
s = build(f"{d}/c.npz", f"{d}/o.npz", "2022-01-01", "2023-03-31")
s.drivers[:] = 0
iss = s.valid_issues(24, 24)
train = iss[(s.times[iss] < as_hours("2023-03-01")) & (iss % 2 == 0)]
test = iss[s.times[iss] >= as_hours("2023-04-01")][::3]

def run(residual, epochs, head=64):
    net = Forecaster(n_in=256 + 8 + 4, n_hidden=96, n_lead=24, n_coef=256, n_emb=16, seed=0)
    r = np.random.default_rng(1)
    t0 = time.time()
    for ep in range(epochs):
        r.shuffle(train)
        for k in range(0, train.size - 127, 128):
            idx = np.sort(train[k:k + 128])
            x, y, _ = s.batch(idx, 24, 24)
            if residual:
                y = y - (s.anomaly(idx) / s.anom_std)[:, None, :] * rho ** np.arange(1, 25)[None, :, None]
            out, cache = net.forward(x)
            g = net.backward(cache, 2 * (out - y) / out.size)
            net.adam(g, lr=2e-3 * 0.5 ** (ep / 25))
    x, y, _ = s.batch(test, 24, 24)
    out, _ = net.forward(x)
    if residual:
        out = out + (s.anomaly(test) / s.anom_std)[:, None, :] * rho ** np.arange(1, 25)[None, :, None]
    err = (out - y) * s.anom_std
    return np.sqrt((err ** 2).mean(axis=(0, 2))), time.time() - t0

x, y, _ = s.batch(test, 24, 24)
now = s.anomaly(test) / s.anom_std
ap = np.sqrt((((now[:, None, :] - y) * s.anom_std) ** 2).mean(axis=(0, 2)))
dap = np.sqrt((((now[:, None, :] * rho ** np.arange(1, 25)[None, :, None] - y) * s.anom_std) ** 2).mean(axis=(0, 2)))
ep = int(sys.argv[1]) if len(sys.argv) > 1 else 15
v1, t1 = run(False, ep)
res, t2 = run(True, ep)
print(f"{train.size} training issues, {ep} epochs, {t1:.0f}s / {t2:.0f}s")
print("lead            1     6    12    24   (RMSE of the coefficient field, synthetic units)")
for name, v in (("anomaly persist", ap), ("damped (oracle)", dap), ("v1 LSTM", v1), ("residual LSTM", res)):
    print(f"{name:15s} " + " ".join(f"{v[l - 1]:5.2f}" for l in (1, 6, 12, 24)))
