"""Minimal runnable example for spatial-comparison-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_spatial_comparison

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(7)
    lon = np.linspace(100.0, 112.0, 48)
    lat = np.linspace(26.0, 34.0, 36)
    xx, yy = np.meshgrid(lon, lat)

    # Synthetic orographic rainfall gradient (SE wet to NW dry)
    base = 750.0 + 480.0 * np.exp(-((xx - 108.5) ** 2 / 18.0 + (yy - 28.5) ** 2 / 10.0))
    base += 140.0 * np.sin((xx - 100.0) * 0.45) * np.cos((yy - 26.0) * 0.45)

    # Mask outside synthetic oval basin
    mask = ((xx - 106.0) / 5.4) ** 2 + ((yy - 30.0) / 3.5) ** 2 > 1.0
    theta = np.linspace(0, 2 * np.pi, 120)
    poly = np.column_stack([106.0 + 5.4 * np.cos(theta), 30.0 + 3.5 * np.sin(theta)])

    fields = {
        "Gauge Reference": np.where(mask, np.nan, base),
        "IMERG-Final": np.where(mask, np.nan, base * 1.03 + rng.normal(0, 25, base.shape)),
        "ERA5-Land": np.where(mask, np.nan, base * 1.09 - 40 + rng.normal(0, 20, base.shape)),
        "CHIRPS": np.where(mask, np.nan, base * 0.94 + rng.normal(0, 30, base.shape)),
    }
    fig, _, _ = plot_spatial_comparison(lon, lat, fields, basin_polygon=poly, units="mm/yr")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
