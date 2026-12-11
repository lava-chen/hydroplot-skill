"""Minimal runnable example for spatial-error-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_spatial_error

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(11)
    lon = np.linspace(100.0, 112.0, 48)
    lat = np.linspace(26.0, 34.0, 36)
    xx, yy = np.meshgrid(lon, lat)
    mask = ((xx - 106.0) / 5.4) ** 2 + ((yy - 30.0) / 3.5) ** 2 > 1.0
    theta = np.linspace(0, 2 * np.pi, 120)
    poly = np.column_stack([106.0 + 5.4 * np.cos(theta), 30.0 + 3.5 * np.sin(theta)])

    ref = np.where(mask, np.nan, 3.2 + 1.5 * np.exp(-((xx - 108.0) ** 2 + (yy - 29.0) ** 2) / 14.0))
    products = {
        "IMERG-Final": ref + np.where(mask, np.nan, 0.35 * np.sin((xx - 104.0) * 0.6) + rng.normal(0, 0.12, ref.shape)),
        "ERA5-Land": ref + np.where(mask, np.nan, 0.55 - 0.15 * (xx - 106.0) + rng.normal(0, 0.14, ref.shape)),
        "CHIRPS": ref + np.where(mask, np.nan, -0.42 + 0.12 * (yy - 30.0) + rng.normal(0, 0.15, ref.shape)),
    }
    fig, _, _ = plot_spatial_error(lon, lat, ref, products, basin_polygon=poly, units="mm/day")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
