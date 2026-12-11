"""Minimal runnable example for precip-timeseries-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_precip_timeseries

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(23)
    days = np.arange(1, 366)
    seasonal = 1.0 + 4.8 * np.exp(-((days - 195.0) / 48.0) ** 2)
    wet_mask = rng.random(days.size) < (0.25 + 0.35 * np.exp(-((days - 195.0) / 60.0) ** 2))
    obs = np.where(wet_mask, rng.gamma(1.4, seasonal), 0.0)

    products = {
        "IMERG-Final": np.clip(obs * 0.96 + rng.normal(0.1, 1.4, days.size) * wet_mask, 0, None),
        "ERA5-Land": np.clip(obs * 1.08 + 0.35 * wet_mask + rng.normal(0, 1.6, days.size) * wet_mask, 0, None),
        "CHIRPS": np.clip(obs * 0.90 + rng.normal(0, 1.9, days.size) * wet_mask, 0, None),
    }
    fig, _, _ = plot_precip_timeseries(days, obs, products, rolling_window=7, wet_season_span=(150, 245))
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
