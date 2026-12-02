"""Turn raw IONEX files into an hourly series of spherical harmonic coefficients.

Each daily file is read once, the maps that fall on the whole hour are kept,
missing samples are filled along the local parallel, and the field is expanded
to degree 15 (256 coefficients).  The result is a single compressed array that
every downstream step reads, so the text parsing happens once.
"""

from __future__ import annotations

import argparse
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ionex import read_maps  # noqa: E402
from spherical_harmonics import analyse, analysis_operator, basis_matrix  # noqa: E402

PATTERNS = {
    "igs1": ["igs1*i.Z"],
    "codg": ["codg*i.Z", "CODG*I.Z", "COD0OPSFIN_*_GIM.INX.gz"],
    "c1pg": ["c1pg*i.Z", "C1PG*I.Z", "COD0OPSP0D_*_GIM.INX.gz"],
}


def truncation_rms(field: np.ndarray, coef: np.ndarray, bmat: np.ndarray, lat: np.ndarray) -> float:
    """Area-weighted RMS difference between a map and its degree-15 reconstruction."""
    recon = (bmat @ coef).reshape(field.shape)
    w = np.repeat(np.cos(np.deg2rad(lat))[:, None], field.shape[1], axis=1)
    return float(np.sqrt(((recon - field) ** 2 * w).sum() / w.sum()))


def fill_along_parallel(field: np.ndarray) -> tuple[np.ndarray, float]:
    """Replace missing samples by interpolation along each parallel."""
    missing = np.isnan(field)
    if not missing.any():
        return field, 0.0
    out = field.copy()
    for i in range(out.shape[0]):
        row = out[i]
        bad = np.isnan(row)
        if bad.all():
            continue
        if bad.any():
            good = np.where(~bad)[0]
            out[i, bad] = np.interp(np.where(bad)[0], good, row[good])
    if np.isnan(out).any():
        out = np.where(np.isnan(out), np.nanmean(out), out)
    return out, float(missing.mean())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", default="data/gim_raw", help="directory of .Z files")
    ap.add_argument("--out", default="data/coefficients_igs1.npz")
    ap.add_argument("--product", default="igs1", choices=sorted(PATTERNS))
    args = ap.parse_args(argv)

    files = sorted({f for pat in PATTERNS[args.product]
                    for f in glob.glob(os.path.join(args.raw, "**", pat), recursive=True)})
    if not files:
        print(f"no files under {args.raw}", file=sys.stderr)
        return 1
    print(f"{len(files)} daily files")

    op = None
    bmat = None
    times: list[np.datetime64] = []
    coefs: list[np.ndarray] = []
    quality: list[float] = []
    trunc: list[float] = []
    skipped = 0

    for n, path in enumerate(files):
        try:
            data = read_maps(path)
        except Exception as exc:  # noqa: BLE001
            print(f"skip {os.path.basename(path)}: {exc}", file=sys.stderr)
            skipped += 1
            continue
        if op is None:
            op = analysis_operator(data["lat"], data["lon"])
            bmat = basis_matrix(data["lat"], data["lon"])
            lat, lon = data["lat"], data["lon"]
        interval = data["header"]["interval_s"]
        stride = max(1, int(round(3600 / interval)))
        for k, epoch in enumerate(data["epochs"]):
            y, mo, d, h, mi, s = epoch
            if mi != 0 or s != 0 or (h * 3600) % 3600 != 0:
                continue
            if k % stride != 0:
                continue
            field, q = fill_along_parallel(data["maps"][k])
            if h == 24:  # IONEX day files end with the 24:00 map of the next day
                stamp = np.datetime64(f"{y:04d}-{mo:02d}-{d:02d}T00:00") + np.timedelta64(1, "D")
            else:
                stamp = np.datetime64(f"{y:04d}-{mo:02d}-{d:02d}T{h:02d}:00")
            c = analyse(field, op)
            times.append(stamp)
            coefs.append(c)
            quality.append(q)
            trunc.append(truncation_rms(field, c, bmat, lat))
        if (n + 1) % 100 == 0:
            print(f"  {n + 1}/{len(files)} files, {len(times)} hourly maps", flush=True)

    time = np.array(times, dtype="datetime64[h]")
    coef = np.asarray(coefs, dtype=np.float32)
    q = np.asarray(quality, dtype=np.float32)
    tr = np.asarray(trunc, dtype=np.float32)

    order = np.argsort(time, kind="stable")
    time, coef, q, tr = time[order], coef[order], q[order], tr[order]
    keep = np.concatenate([[True], np.diff(time).astype("timedelta64[h]").astype(int) > 0])
    time, coef, q, tr = time[keep], coef[keep], q[keep], tr[keep]

    np.savez_compressed(
        args.out,
        time=time.astype("int64"),
        coef=coef,
        missing_fraction=q,
        truncation_rms=tr,
        lat=lat,
        lon=lon,
        nmax=np.array([15]),
    )
    print(f"wrote {args.out}: {len(time)} hourly maps, {time[0]} .. {time[-1]}, skipped {skipped}")
    print(f"coefficients {coef.shape}, mean missing fraction {q.mean():.4f}, max {q.max():.4f}")
    print(f"degree-15 truncation RMS (area-weighted): median {np.median(tr):.3f}, "
          f"95th percentile {np.percentile(tr, 95):.3f}, max {tr.max():.3f} TECU")
    return 0


if __name__ == "__main__":
    sys.exit(main())
