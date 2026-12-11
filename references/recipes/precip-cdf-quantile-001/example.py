"""Minimal runnable example for precip-cdf-quantile-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_precip_cdf_quantile

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(53)
    n = 3000

    def _sim_daily(dry_prob: float, shape: float, scale: float) -> np.ndarray:
        is_wet = rng.random(n) >= dry_prob
        return np.where(is_wet, rng.gamma(shape, scale, size=n), 0.0)

    obs = _sim_daily(0.62, 0.85, 11.5)
    products = {
        "IMERG-Final": _sim_daily(0.58, 0.90, 10.6),
        "ERA5-Land": _sim_daily(0.42, 1.05, 8.2),
        "CHIRPS": _sim_daily(0.60, 0.82, 10.2),
    }
    fig, _, _ = plot_precip_cdf_quantile(obs, products, wet_threshold=0.1, units="mm/day")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
