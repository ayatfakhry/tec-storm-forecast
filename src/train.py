"""Train one forecaster arm (one seed) and save its weights and metadata.

Version 2: training samples come only from the arm's own training period
(``features.split_issues``), the network is trained on the residual from damped
persistence by default, and each seed is saved as ``<arm>_s<seed>``.
``--split legacy --no-residual`` reproduces version 1.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import DRIVERS, TIME_FEATURES, build, decay_curve, split_issues  # noqa: E402
from model import Forecaster  # noqa: E402

N_LEAD = 24


def load_config(path: str = "config/config.json") -> dict:
    with open(path) as fh:
        return json.load(fh)


def rmse_tecu(pred: np.ndarray, truth: np.ndarray, scale: np.ndarray) -> float:
    err = (pred - truth) * scale[None, None, :]
    return float(np.sqrt((err ** 2).mean()))


def residual_base(series, idx: np.ndarray, rho: np.ndarray) -> np.ndarray:
    """Damped persistence of the current anomaly, in normalised units: (b, lead, 256)."""
    now = series.anomaly(idx) / series.anom_std
    return now[:, None, :] * rho[None, :, None]


def model_name(arm: str, seed: int) -> str:
    return f"{arm}_s{seed}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--config", default="config/config.json")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--split", choices=["v2", "legacy"], default=None)
    ap.add_argument("--residual", dest="residual", action="store_true", default=None)
    ap.add_argument("--no-residual", dest="residual", action="store_false")
    ap.add_argument("--history", type=int, default=24)
    ap.add_argument("--hidden", type=int, default=None)
    ap.add_argument("--head", type=int, default=None)
    ap.add_argument("--emb", type=int, default=None)
    ap.add_argument("--epochs", type=int, default=None)
    ap.add_argument("--batch", type=int, default=None)
    ap.add_argument("--stride", type=int, default=None, help="hours between training samples")
    ap.add_argument("--lr", type=float, default=None)
    ap.add_argument("--weight-decay", type=float, default=None)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--coefs", default=None)
    ap.add_argument("--omni", default=None)
    ap.add_argument("--outdir", default="models")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    mcfg = cfg["model"]
    spec = cfg["arms"][args.arm]
    split = args.split or cfg["split"]["mode"]
    residual = cfg["residual"] if args.residual is None else args.residual
    hidden = args.hidden or mcfg["hidden"]
    head = args.head or mcfg["head_hidden"]
    emb = args.emb or mcfg["embedding"]
    epochs = args.epochs or mcfg["epochs"]
    batch = args.batch or mcfg["batch"]
    stride = args.stride or cfg["split"]["stride_hours"]
    lr = args.lr or mcfg["learning_rate"]
    wd = mcfg["weight_decay"] if args.weight_decay is None else args.weight_decay
    coefs = args.coefs or cfg["coefficients"]
    omni = args.omni or cfg["omni"]

    t_start = time.time()
    reference = cfg.get("reference", "climatology")
    series = build(coefs, omni, cfg["train_start"], spec["train_end"],
                   causal_drivers=(split == "v2"), reference=reference)
    use_drivers = bool(spec["drivers"])
    n_drv = series.drivers.shape[1]
    if not use_drivers:
        series = series.without_drivers()

    train, val = split_issues(series, cfg["train_start"], spec["train_end"], args.history,
                              N_LEAD, stride=stride, val_days=cfg["split"]["val_days"], mode=split)
    if train.size == 0 or val.size == 0:
        print(f"{args.arm}: no training or validation samples", file=sys.stderr)
        return 1
    t_tr, t_va = series.times[train], series.times[val]
    print(f"{args.arm} seed {args.seed}: {train.size} training issues "
          f"{np.datetime64(int(t_tr.min()), 'h')}..{np.datetime64(int(t_tr.max()), 'h')}, "
          f"{val.size} validation issues {np.datetime64(int(t_va.min()), 'h')}.."
          f"{np.datetime64(int(t_va.max()), 'h')}, split={split}, residual={residual}, "
          f"{'drivers' if use_drivers else 'no drivers'}")

    rho = decay_curve(series, train, N_LEAD) if residual else np.zeros(N_LEAD)
    n_in = 256 + n_drv + TIME_FEATURES
    net = Forecaster(n_in=n_in, n_hidden=hidden, n_lead=N_LEAD, n_coef=256, n_emb=emb,
                     seed=args.seed, n_head=head, zero_output=residual)
    rng = np.random.default_rng(args.seed + 1)

    vx, vy, _ = series.batch(np.sort(val), args.history, N_LEAD)
    vbase = residual_base(series, np.sort(val), rho)

    best = {"val": np.inf, "epoch": 0, "state": net.state()}
    history_log = []
    since_best = 0
    for epoch in range(1, epochs + 1):
        rng.shuffle(train)
        losses = []
        for k in range(0, train.size - batch + 1, batch):
            idx = np.sort(train[k:k + batch])
            x, y, _ = series.batch(idx, args.history, N_LEAD)
            y = y - residual_base(series, idx, rho)
            out, cache = net.forward(x)
            diff = out - y
            losses.append(float((diff * diff).mean()))
            grads = net.backward(cache, 2.0 * diff / diff.size)
            if wd:
                for key, pval in net.params.items():
                    grads[key] = grads[key] + 2 * wd * pval
            net.adam(grads, lr=lr * (0.5 ** (epoch / 25)))

        vout, _ = net.forward(vx)
        vpred = vout + vbase
        vloss = float(((vpred - vy) ** 2).mean())
        vrmse = rmse_tecu(vpred, vy, series.anom_std)
        history_log.append({"epoch": epoch, "train": float(np.mean(losses)) if losses else None,
                            "val": vloss, "val_rmse_tecu": vrmse})
        flag = ""
        if vloss < best["val"]:
            best = {"val": vloss, "epoch": epoch, "state": net.state()}
            since_best, flag = 0, " *"
        else:
            since_best += 1
        print(f"  epoch {epoch:3d}  train {np.mean(losses) if losses else float('nan'):.5f}  "
              f"val {vloss:.5f}  val RMSE {vrmse:.2f} TECU{flag}", flush=True)
        if args.patience > 0 and since_best >= args.patience:
            break

    base_rmse = rmse_tecu(vbase, vy, series.anom_std)
    os.makedirs(args.outdir, exist_ok=True)
    name = model_name(args.arm, args.seed)
    np.savez_compressed(os.path.join(args.outdir, f"{name}.npz"), **best["state"])
    meta = {
        "arm": args.arm, "seed": args.seed, "note": spec["note"],
        "train_start": cfg["train_start"], "train_end": spec["train_end"],
        "split": split, "residual": bool(residual), "rho": rho.tolist(), "reference": reference,
        "drivers": use_drivers, "driver_names": list(DRIVERS) if use_drivers else [],
        "history": args.history, "hidden": hidden, "head": head, "emb": emb, "n_in": n_in,
        "epochs_planned": epochs, "epochs_run": len(history_log), "stride": stride,
        "batch": batch, "lr": lr, "weight_decay": wd,
        "best_epoch": best["epoch"], "best_val_loss": best["val"],
        "val_rmse_damped_persistence_tecu": base_rmse if residual else None,
        "n_train": int(train.size), "n_val": int(val.size),
        "first_train_issue": str(np.datetime64(int(t_tr.min()), "h")),
        "last_train_target": str(np.datetime64(int(t_tr.max()) + N_LEAD, "h")),
        "validation": [str(np.datetime64(int(t_va.min()), "h")),
                       str(np.datetime64(int(t_va.max()), "h"))],
        "train_seconds": round(time.time() - t_start, 1),
        "history_log": history_log,
    }
    with open(os.path.join(args.outdir, f"{name}.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    print(f"saved {name} (best epoch {best['epoch']}, {meta['train_seconds']}s, "
          f"last training target {meta['last_train_target']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
