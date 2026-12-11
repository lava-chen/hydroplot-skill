"""Runnable reproduction example for extreme-scatter-001 (Ma et al. 2020, ESSD, Fig. 12)."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_extreme_storm_scatter

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(2020)
    n = 1600
    gauge = np.clip(rng.gamma(shape=0.95, scale=3.6, size=n), 0.0, 20.0)
    products = {
        "IMERG": np.clip(0.41 * gauge + 0.19 + rng.normal(0.0, 1.85, n), 0.0, 20.0),
        "GSMaP": np.clip(0.43 * gauge + 0.88 + rng.normal(0.0, 2.35, n), 0.0, 20.0),
        "AIMERG": np.clip(0.63 * gauge + 0.50 + rng.normal(0.0, 2.10, n), 0.0, 20.0),
    }
    fig, _, _ = plot_extreme_storm_scatter(
        gauge, products, event_label="2015 Chan-hom", axis_limit=20.0, tick_step=5.0
    )
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
