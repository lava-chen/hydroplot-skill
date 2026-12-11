"""Runnable example for metric-bar-matrix-001 (Lyu et al. 2026, ESSD Preprint, Fig. 5)."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_metric_bar_matrix

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    products = ["CRISP", "IMERG", "GSMaP", "ERA5", "TPHiPr"]
    metrics = {
        "CC": {"values": [0.77, 0.59, 0.70, 0.55, 0.63], "ci": [0.008, 0.010, 0.011, 0.009, 0.012], "ylim": (0.5, 0.8), "ylabel": "CC"},
        "RB": {"values": [12.8, -0.5, -11.2, 10.6, 1.8], "ci": [0.8, 0.7, 0.9, 0.8, 0.6], "ylim": (-15, 15), "ylabel": "RB (%)"},
        "RMSE": {"values": [8.4, 10.8, 9.5, 12.4, 10.3], "ci": [0.18, 0.22, 0.20, 0.24, 0.21], "ylim": (7, 13), "ylabel": "RMSE (mm/d)"},
        "POD": {"values": [0.91, 0.85, 0.83, 0.96, 0.93], "ci": [0.005, 0.006, 0.006, 0.004, 0.005], "ylim": (0.80, 1.00), "ylabel": "POD"},
        "FAR": {"values": [0.25, 0.42, 0.27, 0.52, 0.43], "ci": [0.006, 0.008, 0.006, 0.009, 0.008], "ylim": (0.10, 0.56), "ylabel": "FAR"},
        "CSI": {"values": [0.70, 0.52, 0.63, 0.47, 0.55], "ci": [0.007, 0.008, 0.009, 0.007, 0.008], "ylim": (0.45, 0.75), "ylabel": "CSI"},
    }
    fig, _, _ = plot_metric_bar_matrix(products, metrics)
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
