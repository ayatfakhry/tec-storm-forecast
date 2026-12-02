import numpy as np

from features import as_hours, build, decay_curve, end_of_day, fill_forward, split_issues


def series_of(s, end="2024-03-31"):
    return build(s["cfg"]["coefficients"], s["cfg"]["omni"], "2023-09-01", end)


def test_end_of_day():
    assert end_of_day("2024-04-30") - as_hours("2024-04-30") == 23


def test_v2_split_stays_inside_training_period(synthetic):
    s = series_of(synthetic)
    train, val = split_issues(s, "2023-09-01", "2024-03-31", 24, 24, stride=2, val_days=20)
    t_tr, t_va = s.times[train], s.times[val]
    assert train.size > 100 and val.size > 100
    assert (t_tr - 23 >= as_hours("2023-09-01")).all()
    assert (t_tr + 24 <= end_of_day("2024-03-31")).all()
    assert (t_va + 24 <= end_of_day("2024-03-31")).all()
    # no training target overlaps any validation input
    assert t_tr.max() + 24 < (t_va - 23).min()
    assert (t_tr % 2 == 0).all()


def test_legacy_split_reproduces_the_v1_leak(synthetic):
    """v1 trained on every valid hour, including hours after the training end."""
    s = series_of(synthetic, end="2024-01-31")
    train, _ = split_issues(s, "2023-09-01", "2024-01-31", 24, 24, stride=2, mode="legacy")
    assert (s.times[train] > end_of_day("2024-01-31")).sum() > 1000
    train2, _ = split_issues(s, "2023-09-01", "2024-01-31", 24, 24, stride=2, val_days=20)
    assert (s.times[train2] + 24 <= end_of_day("2024-01-31")).all()


def test_fill_forward_is_causal_and_bounded():
    col = np.array([1.0, np.nan, np.nan, 5.0] + [np.nan] * 8 + [7.0])
    out = fill_forward(col, max_gap=6)
    assert out[1] == 1.0 and out[2] == 1.0          # last value, never the next one (5.0)
    assert np.isnan(out[4:12]).all()                  # an 8-hour gap stays missing
    assert out[12] == 7.0


def test_decay_curve_recovers_ar1():
    from features import Series
    rng = np.random.default_rng(3)
    n, rho = 20000, 0.9
    a = np.zeros((n, 256))
    for k in range(1, n):
        a[k] = rho * a[k - 1] + rng.normal(size=256)
    times = np.arange(n) + as_hours("2020-01-01")
    s = Series(times, a.astype(np.float32), np.zeros((n, 1), np.float32),
               np.zeros((12, 24, 256), np.float32), np.zeros(256), np.ones(256), np.ones(256),
               np.zeros(1), np.ones(1))
    r = decay_curve(s, np.arange(100, n - 30), 6)
    assert np.allclose(r, rho ** np.arange(1, 7), atol=0.01)


def test_climatology_uses_training_period_only(synthetic):
    s1 = series_of(synthetic, "2024-03-31")
    s2 = series_of(synthetic, "2024-01-31")
    assert not np.allclose(s1.clim, s2.clim)
