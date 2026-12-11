"""Minimal runnable example for uncertainty-band-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_uncertainty_band

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(37)
    t = np.arange(1, 31)
    true_hydro = 120.0 + 380.0 * np.exp(-((t - 12.0) / 4.2) ** 2) + 140.0 * np.exp(-((t - 22.0) / 3.5) ** 2)
    # 50 ensemble members with spread growing slightly at peak & lead time
    spread = 0.08 * true_hydro + 1.8 * t
    ens = np.clip(true_hydro[None, :] + rng.normal(0.0, spread[None, :], size=(50, t.size)), 0.0, None)
    obs = np.clip(true_hydro + rng.normal(0.0, 0.07 * true_hydro), 0.0, None)

    fig, _, _ = plot_uncertainty_band(t, ens, observed=obs, ylabel="Streamflow (m³/s)", xlabel="Forecast Lead Time (days)")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
