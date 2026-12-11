"""Minimal runnable example for basin-stations-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_basin_stations

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(43)
    lon = np.linspace(102.0, 108.0, 60)
    lat = np.linspace(28.0, 32.5, 48)
    xx, yy = np.meshgrid(lon, lat)

    # Synthetic west-to-east elevation gradient
    dem = 450.0 + 2400.0 * np.exp(-((xx - 102.8) / 3.0) ** 2) + 320.0 * np.sin((yy - 28.0) * 1.4)
    mask = ((xx - 105.0) / 2.5) ** 2 + ((yy - 30.25) / 1.8) ** 2 > 1.0
    dem_masked = np.where(mask, np.nan, dem)

    theta = np.linspace(0, 2 * np.pi, 120)
    poly = np.column_stack([105.0 + 2.5 * np.cos(theta), 30.25 + 1.8 * np.sin(theta)])

    main_river = np.column_stack([np.linspace(102.8, 107.4, 30), 30.4 - 0.35 * np.sin(np.linspace(0, 3.2, 30))])
    trib1 = np.column_stack([np.linspace(103.6, 105.2, 15), np.linspace(31.6, 30.1, 15)])
    trib2 = np.column_stack([np.linspace(104.2, 106.0, 15), np.linspace(28.8, 30.2, 15)])

    # Random stations inside basin
    s_lon, s_lat = [], []
    while len(s_lon) < 32:
        x = rng.uniform(102.6, 107.4)
        y = rng.uniform(28.5, 32.0)
        if ((x - 105.0) / 2.4) ** 2 + ((y - 30.25) / 1.7) ** 2 <= 1.0:
            s_lon.append(x)
            s_lat.append(y)

    fig, _, _ = plot_basin_stations(
        lon,
        lat,
        dem_masked,
        poly,
        np.array(s_lon),
        np.array(s_lat),
        rivers=[main_river, trib1, trib2],
        outlet=(107.4, 30.35),
        scale_km=50.0,
    )
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
