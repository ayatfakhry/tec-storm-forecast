"""Minimal, dependency-light reader for IONEX ionosphere map files.

Only the parts needed here are implemented: the header fields that define the
grid, and the total electron content maps themselves.  Values are returned in
TECU with missing samples set to NaN.
"""

from __future__ import annotations

import numpy as np

MISSING = 9999.0


def _int_fields(line: str, positions) -> tuple[int, ...]:
    return tuple(int(line[i : i + 6]) for i in positions)


def _float_fields(line: str, positions) -> tuple[float, ...]:
    return tuple(float(line[i : i + 8]) for i in positions)


def read_header(lines: list[str]) -> dict:
    header: dict = {}
    for line in lines:
        label = line[60:].strip()
        if label == "END OF HEADER":
            break
        if label == "EPOCH OF FIRST MAP":
            header["epoch_first"] = _int_fields(line, (0, 6, 12, 18, 24, 30))
        elif label == "INTERVAL":
            header["interval_s"] = int(line[:6])
        elif label == "# OF MAPS IN FILE":
            header["n_maps"] = int(line[:6])
        elif label == "EXPONENT":
            header["exponent"] = int(line[:6])
        elif label == "LAT1 / LAT2 / DLAT":
            header["lat1"], header["lat2"], header["dlat"] = _float_fields(line, (0, 8, 16))
        elif label == "LON1 / LON2 / DLON":
            header["lon1"], header["lon2"], header["dlon"] = _float_fields(line, (0, 8, 16))
    return header


def read_lines(path: str) -> list[str]:
    """Read an IONEX file, transparently decompressing ``.Z`` and ``.gz`` archives."""
    if path.endswith(".gz"):
        import gzip

        with gzip.open(path, "rt", errors="replace") as fh:
            return fh.readlines()
    if path.endswith(".Z"):
        import subprocess

        out = subprocess.run(["uncompress", "-c", path], capture_output=True, check=True)
        return out.stdout.decode("utf-8", "replace").splitlines(keepends=True)
    with open(path, "r", errors="replace") as fh:
        return fh.readlines()


def read_maps(path: str) -> dict:
    """Return epochs, maps and grid axes for one IONEX file.

    ``maps`` has shape (n_maps, n_lat, n_lon) in TECU.
    """
    return read_maps_from_lines(read_lines(path), source=path)


def read_maps_from_lines(lines: list[str], source: str = "<lines>") -> dict:
    header = read_header(lines)
    n_lat = int(round(abs(header["lat2"] - header["lat1"]) / abs(header["dlat"]))) + 1
    n_lon = int(round(abs(header["lon2"] - header["lon1"]) / abs(header["dlon"]))) + 1

    epochs: list[tuple[int, ...]] = []
    blocks: list[np.ndarray] = []
    i, n = 0, len(lines)
    while i < n:
        if "START OF TEC MAP" not in lines[i]:
            i += 1
            continue
        i += 1
        while i < n and "EPOCH OF CURRENT MAP" not in lines[i]:
            i += 1
        if i >= n:
            break
        epochs.append(_int_fields(lines[i], (0, 6, 12, 18, 24, 30)))
        i += 1
        rows: list[list[float]] = []
        while i < n and "END OF TEC MAP" not in lines[i]:
            if "LAT/LON1/LON2/DLON/H" in lines[i]:
                i += 1
                values: list[float] = []
                while (
                    i < n
                    and "LAT/LON1/LON2/DLON/H" not in lines[i]
                    and "END OF TEC MAP" not in lines[i]
                ):
                    line = lines[i].rstrip("\n")
                    for k in range(0, len(line), 5):
                        chunk = line[k : k + 5].strip()
                        if chunk:
                            values.append(float(chunk))
                    i += 1
                rows.append(values)
            else:
                i += 1
        blocks.append(np.asarray(rows, dtype=float))
        i += 1

    if not blocks:
        raise ValueError(f"no TEC maps found in {source}")

    cube = np.stack(blocks)
    if cube.shape[1:] != (n_lat, n_lon):
        raise ValueError(f"grid mismatch in {source}: {cube.shape[1:]} vs {(n_lat, n_lon)}")

    scale = 10.0 ** header.get("exponent", 0)
    cube = np.where(cube >= MISSING - 1, np.nan, cube * scale)

    lat = header["lat1"] + np.arange(n_lat) * header["dlat"]
    lon = header["lon1"] + np.arange(n_lon) * header["dlon"]
    return {"epochs": epochs, "maps": cube, "lat": lat, "lon": lon, "header": header}
