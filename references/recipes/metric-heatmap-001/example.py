"""Minimal runnable example for metric-heatmap-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_metric_heatmap

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rows = ["IMERG-Final", "ERA5-Land", "CHIRPS", "CMORPH", "Fused (Ours)"]
    cols = ["Upper Basin", "Mid Basin", "Lower Basin", "Alpine Zone", "Wet Season", "Dry Season"]
    matrix = np.array(
        [
            [0.74, 0.81, 0.84, 0.62, 0.83, 0.69],
            [0.71, 0.77, 0.79, 0.68, 0.78, 0.72],
            [0.66, 0.74, 0.78, 0.54, 0.75, 0.61],
            [0.61, 0.70, 0.74, 0.49, 0.72, 0.56],
            [0.82, 0.88, 0.90, 0.75, 0.89, 0.79],
        ]
    )
    sig = np.array(
        [
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["**", "**", "*", "**", "**", "*"],
        ],
        dtype=object,
    )
    fig, _, _ = plot_metric_heatmap(
        matrix,
        rows,
        cols,
        significance=sig,
        colorbar_label="KGE'09 (* p<0.05, ** p<0.01 vs best baseline)",
        title="Multi-Basin Precipitation Product Skill (KGE'09)",
    )
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
