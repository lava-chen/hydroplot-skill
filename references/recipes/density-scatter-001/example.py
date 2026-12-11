"""Minimal runnable example for density-scatter-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_multi_product_density_scatter

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(42)
    obs = rng.gamma(shape=1.3, scale=8.0, size=1200)
    products = {
        "IMERG-Final": np.clip(obs * 0.94 + rng.normal(0.0, 2.8, obs.size), 0.0, None),
        "ERA5-Land": np.clip(obs * 0.86 + 1.2 + rng.normal(0.0, 3.6, obs.size), 0.0, None),
        "CHIRPS": np.clip(obs * 0.90 + rng.normal(0.0, 4.1, obs.size), 0.0, None),
        "CMORPH": np.clip(obs * 0.82 + rng.normal(0.0, 4.8, obs.size), 0.0, None),
    }
    fig, _, _ = plot_multi_product_density_scatter(obs, products, units="mm/day")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
