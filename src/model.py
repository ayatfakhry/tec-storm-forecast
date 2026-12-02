"""A compact LSTM forecaster written directly in NumPy.

The network reads the previous ``history`` hours of spherical harmonic
coefficients (plus drivers) and returns a 24-hour trajectory of coefficient
anomalies.  A lead-time embedding lets one linear decoder serve every lead, so
the model has roughly a quarter of a million parameters rather than millions.

No deep-learning framework is used: the point is that the whole thing is
inspectable and runs anywhere NumPy runs.

The decoder squeezes the 96-unit state through ``n_head`` tanh units before the
256 outputs. In version 1 the network had to rebuild the whole anomaly through
that bottleneck, and its one-hour forecast was worse than persistence. Version 2
trains it on the residual from damped persistence (see ``train.py``), with the
output layer started at zero.
"""

from __future__ import annotations

import numpy as np


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


class Forecaster:
    """LSTM encoder with a lead-conditioned linear decoder."""

    def __init__(self, n_in: int, n_hidden: int = 96, n_lead: int = 24,
                 n_coef: int = 256, n_emb: int = 16, seed: int = 0, n_head: int = 64,
                 zero_output: bool = False):
        rng = np.random.default_rng(seed)
        h, c = n_hidden, n_coef
        self.n_head = n_head
        self.n_in, self.n_hidden, self.n_lead, self.n_coef, self.n_emb = n_in, h, n_lead, c, n_emb
        self.params = {
            "W": rng.standard_normal((n_in, 4 * h)) * np.sqrt(2.0 / n_in),
            "U": rng.standard_normal((h, 4 * h)) / np.sqrt(h),
            "b": np.zeros(4 * h),
            "A": rng.standard_normal((h, n_head)) / np.sqrt(h),
            "B": rng.standard_normal((n_emb, n_head)) * 0.05,
            "c": np.zeros(n_head),
            "C": rng.standard_normal((n_head, c)) / np.sqrt(n_head),
            "bout": np.zeros(c),
            "emb": rng.standard_normal((n_lead, n_emb)) * 0.05,
        }
        if zero_output:
            # residual mode: the untrained network adds nothing, so training
            # starts from the damped-persistence forecast instead of from noise
            self.params["C"][:] = 0.0
        self.m = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.v = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.step = 0

    # ------------------------------------------------------------------ forward
    def forward(self, x: np.ndarray):
        p, h = self.params, self.n_hidden
        b, t, _ = x.shape
        hh = np.zeros((b, h))
        cc = np.zeros((b, h))
        cache = []
        for k in range(t):
            z = x[:, k] @ p["W"] + hh @ p["U"] + p["b"]
            i = _sigmoid(z[:, :h])
            f = _sigmoid(z[:, h:2 * h])
            o = _sigmoid(z[:, 2 * h:3 * h])
            g = np.tanh(z[:, 3 * h:])
            c_new = f * cc + i * g
            tc = np.tanh(c_new)
            cache.append((x[:, k], hh, cc, i, f, o, g, tc))
            hh, cc = o * tc, c_new
        z = np.tanh((hh @ p["A"])[:, None, :] + (p["emb"] @ p["B"])[None, :, :] + p["c"])
        out = z @ p["C"] + p["bout"]
        return out, (cache, hh, z)

    # ----------------------------------------------------------------- backward
    def backward(self, cache, dout: np.ndarray) -> dict:
        p = self.params
        steps, h_last, z = cache
        grads = {k: np.zeros_like(v) for k, v in p.items()}

        b, n_lead, _ = dout.shape
        dz = dout @ p["C"].T
        dpre = dz * (1.0 - z * z)
        grads["C"] = z.reshape(-1, z.shape[-1]).T @ dout.reshape(-1, dout.shape[-1])
        grads["bout"] = dout.sum(axis=(0, 1))
        grads["A"] = h_last.T @ dpre.sum(axis=1)
        grads["B"] = p["emb"].T @ dpre.sum(axis=0)
        grads["c"] = dpre.sum(axis=(0, 1))
        grads["emb"] = dpre.sum(axis=0) @ p["B"].T
        dh = dpre.sum(axis=1) @ p["A"].T

        dc = np.zeros_like(dh)
        for k in range(len(steps) - 1, -1, -1):
            x_k, h_prev, c_prev, i, f, o, g, tc = steps[k]
            do = dh * tc
            dc = dc + dh * o * (1.0 - tc * tc)
            dc_prev = dc * f
            di = dc * g
            dg = dc * i
            df = dc * c_prev
            dz = np.concatenate(
                [di * i * (1 - i), df * f * (1 - f), do * o * (1 - o), dg * (1 - g * g)],
                axis=1,
            )
            grads["W"] += x_k.T @ dz
            grads["U"] += h_prev.T @ dz
            grads["b"] += dz.sum(axis=0)
            dh = dz @ p["U"].T
            dc = dc_prev
        return grads

    # ---------------------------------------------------------------- optimiser
    def adam(self, grads: dict, lr: float = 2e-3, b1: float = 0.9, b2: float = 0.999,
             eps: float = 1e-8, clip: float = 5.0) -> None:
        self.step += 1
        norm = np.sqrt(sum(float((g * g).sum()) for g in grads.values()))
        scale = min(1.0, clip / (norm + 1e-12))
        for k, g in grads.items():
            g = g * scale
            self.m[k] = b1 * self.m[k] + (1 - b1) * g
            self.v[k] = b2 * self.v[k] + (1 - b2) * g * g
            mh = self.m[k] / (1 - b1 ** self.step)
            vh = self.v[k] / (1 - b2 ** self.step)
            self.params[k] -= lr * mh / (np.sqrt(vh) + eps)

    # ------------------------------------------------------------------- state
    def state(self) -> dict:
        return {k: v.copy() for k, v in self.params.items()}

    def load(self, state: dict) -> None:
        for k in self.params:
            self.params[k] = state[k].copy()


def mse_and_grad(pred: np.ndarray, target: np.ndarray, weight_decay: float = 0.0):
    diff = pred - target
    loss = float((diff * diff).mean())
    grad = 2.0 * diff / diff.size
    return loss, grad
