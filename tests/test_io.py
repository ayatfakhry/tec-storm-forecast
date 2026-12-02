import gzip

import numpy as np

from ionex import read_maps
from spherical_harmonics import analyse, analysis_operator, basis_matrix, synthesise_map


def ionex_text():
    h = lambda body, label: f"{body:<60s}{label}\n"
    lines = [h("     1.0            IONOSPHERE MAPS     MIX", "IONEX VERSION / TYPE"),
             h("  2024     5    10     0     0     0", "EPOCH OF FIRST MAP"),
             h("  3600", "INTERVAL"), h("     2", "# OF MAPS IN FILE"),
             h("    -1", "EXPONENT"),
             h("     2.5    -2.5    -2.5", "LAT1 / LAT2 / DLAT"),
             h("  -180.0   180.0    90.0", "LON1 / LON2 / DLON"),
             h("", "END OF HEADER")]
    for m, hour in enumerate((0, 24)):
        lines.append(h(f"{m + 1:6d}", "START OF TEC MAP"))
        lines.append(h(f"  2024     5    10{hour:6d}     0     0", "EPOCH OF CURRENT MAP"))
        for i, lat in enumerate((2.5, 0.0, -2.5)):
            lines.append(h(f"  {lat:6.1f}-180.0 180.0  90.0 450.0", "LAT/LON1/LON2/DLON/H"))
            vals = [100 * (m + 1) + 10 * i + j for j in range(5)]
            if m == 1 and i == 1:
                vals[2] = 9999
            lines.append("".join(f"{v:5d}" for v in vals) + "\n")
        lines.append(h(f"{m + 1:6d}", "END OF TEC MAP"))
    lines.append(h("", "END OF FILE"))
    return "".join(lines)


def test_ionex_reader_plain_and_gzip(tmp_path):
    text = ionex_text()
    plain = tmp_path / "x.24i"
    plain.write_text(text)
    gz = tmp_path / "COD0OPSFIN_20241310000_01D_01H_GIM.INX.gz"
    with gzip.open(gz, "wt") as fh:
        fh.write(text)
    for path in (plain, gz):
        d = read_maps(str(path))
        assert d["maps"].shape == (2, 3, 5)
        assert np.allclose(d["lat"], [2.5, 0, -2.5]) and np.allclose(d["lon"], [-180, -90, 0, 90, 180])
        assert d["maps"][0, 1, 3] == 11.3                  # (100 + 10 + 3) * 10**-1
        assert np.isnan(d["maps"][1, 1, 2])
        assert d["epochs"][1][3] == 24


def test_spherical_harmonic_round_trip():
    lat = np.arange(87.5, -87.6, -2.5)
    lon = np.arange(-180.0, 180.1, 5.0)
    rng = np.random.default_rng(0)
    c = rng.normal(size=256)
    field = synthesise_map(c, basis_matrix(lat, lon), lat.size, lon.size)
    assert np.allclose(analyse(field, analysis_operator(lat, lon)), c, atol=1e-8)
