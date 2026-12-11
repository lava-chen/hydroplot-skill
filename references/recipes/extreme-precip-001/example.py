"""Minimal runnable example for extreme-precip-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_extreme_precip_event

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    lon = np.linspace(112.0, 118.0, 40)
    lat = np.linspace(32.0, 36.5, 32)
    xx, yy = np.meshgrid(lon, lat)

    ref_total = 25.0 + 275.0 * np.exp(-((xx - 114.6) ** 2 / 1.4 + (yy - 34.4) ** 2 / 0.8))
    prod_total = 28.0 + 215.0 * np.exp(-((xx - 114.9) ** 2 / 1.8 + (yy - 34.2) ** 2 / 1.0))

    steps = np.arange(1, 13)
    ref_series = np.array([4, 12, 28, 62, 118, 94, 52, 30, 18, 9, 5, 2], dtype=float)
    prod_series = np.array([6, 15, 32, 54, 86, 98, 60, 34, 20, 12, 6, 3], dtype=float)

    fig, _, _ = plot_extreme_precip_event(
        lon, lat, ref_total, prod_total, steps, ref_series, prod_series, product_name="IMERG-Early", threshold=50.0
    )
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
