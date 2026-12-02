"""Gradient check and shape checks for the NumPy forecaster."""

import numpy as np

from model import Forecaster


def test_gradient_matches_finite_difference():
    rng = np.random.default_rng(1)
    net = Forecaster(n_in=6, n_hidden=5, n_lead=3, n_coef=4, n_emb=2, seed=3, n_head=7)
    x = rng.standard_normal((4, 3, 6))
    y = rng.standard_normal((4, 3, 4))

    out, cache = net.forward(x)
    diff = out - y
    grads = net.backward(cache, 2.0 * diff / diff.size)

    worst = 0.0
    for key in ("W", "U", "b", "A", "B", "c", "C", "bout", "emb"):
        flat = net.params[key]
        for _ in range(4):
            idx = tuple(rng.integers(0, s) for s in flat.shape)
            eps = 1e-6
            old = flat[idx]
            flat[idx] = old + eps
            lp = float(((net.forward(x)[0] - y) ** 2).mean())
            flat[idx] = old - eps
            lm = float(((net.forward(x)[0] - y) ** 2).mean())
            flat[idx] = old
            num = (lp - lm) / (2 * eps)
            ana = grads[key][idx]
            worst = max(worst, abs(num - ana) / max(1e-6, abs(num) + abs(ana)))
    assert worst < 1e-4, f"relative gradient error {worst:.2e}"


def test_output_shape():
    net = Forecaster(n_in=10, n_hidden=8, n_lead=5, n_coef=7, n_emb=3)
    out, _ = net.forward(np.zeros((2, 4, 10)))
    assert out.shape == (2, 5, 7)


def test_zero_output_starts_at_zero_and_can_learn():
    rng = np.random.default_rng(0)
    net = Forecaster(n_in=6, n_hidden=5, n_lead=3, n_coef=4, n_emb=2, zero_output=True)
    x = rng.standard_normal((8, 3, 6))
    out, cache = net.forward(x)
    assert np.allclose(out, 0.0)
    grads = net.backward(cache, 2.0 * (out - 1.0) / out.size)
    assert np.abs(grads["C"]).sum() > 0
