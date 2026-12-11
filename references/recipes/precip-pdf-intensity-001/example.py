"""Runnable reproduction example for precip-pdf-intensity-001 (Jiang et al. 2023, ESSD, Fig. 15)."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_precip_pdf_intensity

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def _sim_daily(rng: np.random.Generator, n: int, dry_prob: float, log_mu: float, log_sigma: float) -> np.ndarray:
    is_wet = rng.random(n) >= dry_prob
    vals = np.exp(rng.normal(log_mu, log_sigma, size=n))
    return np.where(is_wet, vals, 0.0)


def main() -> None:
    rng = np.random.default_rng(2023)
    n = 40000
    datasets = {
        "ERA5L": _sim_daily(rng, n, 0.44, 0.72, 1.32),
        "IMERG": _sim_daily(rng, n, 0.62, 0.78, 1.48),
        "MSWEP V2": _sim_daily(rng, n, 0.47, 0.62, 1.35),
        "AERA5": _sim_daily(rng, n, 0.50, 0.55, 1.28),
        "TPHiPr": _sim_daily(rng, n, 0.52, 0.75, 1.42),
        "OBS": _sim_daily(rng, n, 0.68, 1.12, 1.40),
    }
    fig, _, _ = plot_precip_pdf_intensity(datasets)
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
