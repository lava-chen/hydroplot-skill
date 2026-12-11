"""Minimal runnable example for ablation-comparison-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_ablation_comparison

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    variants = [
        "Full Model (Base)",
        "w/o Terrain Features",
        "w/o Radar Fusion",
        "w/o Bias Correction",
        "Single Satellite Only",
    ]
    metrics = {
        "KGE'09": {
            "values": [0.86, 0.81, 0.78, 0.74, 0.69],
            "ci": [0.00, 0.012, 0.015, 0.018, 0.022],
            "higher_is_better": True,
            "unit": "",
        },
        "RMSE": {
            "values": [3.85, 4.22, 4.55, 4.92, 5.40],
            "ci": [0.00, 0.14, 0.18, 0.21, 0.25],
            "higher_is_better": False,
            "unit": "mm/day",
        },
        "CSI": {
            "values": [0.71, 0.68, 0.63, 0.64, 0.56],
            "ci": [0.00, 0.010, 0.014, 0.015, 0.020],
            "higher_is_better": True,
            "unit": "",
        },
    }
    fig, _, _ = plot_ablation_comparison(variants, metrics, baseline_index=0)
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
