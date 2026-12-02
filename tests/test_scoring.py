import numpy as np
import pytest

from evaluate import area_weights, block_bootstrap, per_issue_mse, storm_phases
from hypotheses import evaluate, stat
from select_storms import find_quiet, find_storms
from features import as_hours


def test_storm_phases_follow_time_order():
    hours = np.arange(100)
    dst = np.full(100, -10.0)
    dst[40:50] = np.linspace(-60, -300, 10)     # main phase, minimum at 49
    dst[50:70] = np.linspace(-280, -60, 20)     # recovery
    dst[70:80] = -40.0                          # neither quiet nor storm
    lab = storm_phases(hours, dst)
    assert (lab[40:50] == "main").all()
    assert (lab[50:70] == "recovery").all()
    assert (lab[70:80] == "other").all()
    assert (lab[:40] == "quiet").all()


def test_storm_phases_need_consecutive_hours():
    with pytest.raises(ValueError):
        storm_phases(np.array([0, 1, 3]), np.zeros(3))


def test_area_weights_discount_polar_errors():
    lat = np.array([85.0, 0.0])
    w = area_weights(lat, 4)
    err_pole = np.zeros((1, 1, 2, 4)); err_pole[..., 0, :] = 10
    err_eq = np.zeros((1, 1, 2, 4)); err_eq[..., 1, :] = 10
    assert per_issue_mse(err_pole, w)[0, 0] < 0.1 * per_issue_mse(err_eq, w)[0, 0]
    assert per_issue_mse(err_pole, None)[0, 0] == per_issue_mse(err_eq, None)[0, 0]


def test_block_bootstrap():
    mse = np.r_[np.full(24, 4.0), np.full(24, 9.0)]
    lo, hi = block_bootstrap(mse, np.repeat([0, 1], 24), 500)
    assert 2.0 <= lo <= np.sqrt(6.5) <= hi <= 3.0
    assert np.isnan(block_bootstrap(mse, np.zeros(48), 500)[0])


def fake_store(n_issue=96, extra=()):
    hours = np.arange(n_issue) + as_hours("2024-05-09")
    labels = np.full((n_issue, 24), "recovery", dtype="<U8")
    labels[:20] = "main"
    rng = np.random.default_rng(0)
    base = 1 + rng.random((n_issue, 24))
    store = {}
    for w in ("may2024", "oct2024") + tuple(extra):
        store[f"{w}|hours"] = hours
        store[f"{w}|labels"] = labels
        store[f"{w}|persistence"] = 9 * base
        store[f"{w}|diurnal_persistence"] = 4 * base
        store[f"{w}|damped_anomaly_train"] = 1.1 * base
        store[f"{w}|m1"] = base
        store[f"{w}|m2"] = 1.2 * base
        store[f"{w}|m3"] = 0.64 * base
        for s in range(3):
            store[f"{w}|m1@s{s}"] = base * (1 + 0.01 * s)
            store[f"{w}|m3@s{s}"] = 0.64 * base * (1 + 0.01 * s)
    return store


class NpzLike(dict):
    @property
    def files(self):
        return list(self)


def test_hypothesis_rules_on_known_gains():
    rows = evaluate(NpzLike(fake_store()), n_boot=100)
    get = {(r["hypothesis"], r["window"]): r for r in rows}
    assert get[("H1", "may2024")]["status"] == "pass"            # RMSE ratio 1/3
    assert abs(get[("H1", "may2024")]["value"] - (1 - 1 / 3)) < 1e-9
    assert get[("H2", "may2024")]["status"] == "fail"
    assert get[("H3", "may2024")]["status"] == "pass"            # sqrt(0.64) -> 20 % gain
    assert abs(get[("H3", "may2024")]["value"] - 0.2) < 1e-9
    assert get[("H4", "both")]["status"] == "fail"               # same gap in both windows
    assert get[("H2r", "may2024")]["status"] == "not evaluable"  # no c1pg
    assert get[("H5", "may2024")]["status"] == "pass"
    assert get[("H6", "may2024")]["status"] == "pass"            # gain 50 %
    assert get[("H7", "may2024")]["status"] == "pass"
    assert get[("H8", "extra")]["status"] == "not evaluable"


def test_h8_counts_additional_storms():
    names = ("storm20240812", "storm20250101", "storm20250601")
    rows = evaluate(NpzLike(fake_store(extra=names)), n_boot=0)
    h8 = [r for r in rows if r["hypothesis"] == "H8"][0]
    assert h8["status"] == "pass" and h8["value"] == 1.0


def test_stat_is_mean_of_per_lead_rmse():
    mse = np.tile(np.arange(1, 25, dtype=float) ** 2, (4, 1))
    lab = np.full((4, 24), "main")
    assert stat(mse, lab, (1, 24), ("main",)) == pytest.approx(12.5)


def test_storm_selection_rule():
    t = np.arange(as_hours("2024-05-01"), as_hours("2024-08-01"))
    d = np.full(t.size, -10.0)
    for day, depth in (("2024-05-11T02", -400), ("2024-06-05T12", -150), ("2024-06-06T12", -120),
                       ("2024-07-10T00", -80)):
        d[t == as_hours(day)] = depth
    out = find_storms(t, d, "2024-05-01", "2024-07-31", -100, 2, 5,
                      exclude=[("2024-05-09T00", "2024-05-14T00")])
    assert list(out) == ["storm20240605"]                  # May excluded, 6 June merged, July too weak
    assert out["storm20240605"]["start"].startswith("2024-06-03T00")
    quiet = find_quiet(t, np.where(t > as_hours("2024-07-01"), 5.0, -40.0), "2024-05-01",
                       "2024-07-31", 30, 5, 2)
    assert len(quiet) == 2 and all(v["start"] >= "2024-07-01" for v in quiet.values())
