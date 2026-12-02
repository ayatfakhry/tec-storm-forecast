"""The latitude figure must show every latitude band that is scored."""

import os
import sys

import matplotlib

matplotlib.use("Agg")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from evaluate import BANDS  # noqa: E402
import figures  # noqa: E402


def test_latitude_bands_cover_every_scored_band():
    scored = set(BANDS) - {"global"}
    assert set(figures.LATITUDE_BANDS) == scored
    for band, (label, colour) in figures.LATITUDE_BANDS.items():
        assert label and colour.startswith("#")
