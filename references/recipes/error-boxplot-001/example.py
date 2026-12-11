"""Minimal runnable example for error-boxplot-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_error_boxplot

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(31)
    grouped = {
        "<500 m\n(n=45)": {
            "IMERG": rng.normal(0.15, 0.45, 45),
            "ERA5": rng.normal(0.45, 0.52, 45),
            "CHIRPS": rng.normal(-0.20, 0.58, 45),
        },
        "500–1500 m\n(n=38)": {
            "IMERG": rng.normal(-0.10, 0.55, 38),
            "ERA5": rng.normal(0.65, 0.60, 38),
            "CHIRPS": rng.normal(-0.45, 0.65, 38),
        },
        "1500–3000 m\n(n=30)": {
            "IMERG": rng.normal(-0.45, 0.70, 30),
            "ERA5": rng.normal(0.85, 0.72, 30),
            "CHIRPS": rng.normal(-0.75, 0.78, 30),
        },
        ">3000 m\n(n=22)": {
            "IMERG": rng.normal(-0.80, 0.85, 22),
            "ERA5": rng.normal(1.10, 0.90, 22),
            "CHIRPS": rng.normal(-1.05, 0.95, 22),
        },
    }
    fig, _, _ = plot_error_boxplot(grouped, reference_line=0.0, ylabel="Station Bias (mm/day)")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
