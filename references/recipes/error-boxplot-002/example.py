"""Runnable reproduction example for error-boxplot-002 (Hu et al. 2025, ESSD, Fig. 6)."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_horizontal_boxplot_matrix

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(2025)
    n = 300

    overall = {
        "Absolute error (mm/d)": {
            "CHM_PRE V2": rng.gamma(0.7, 0.75, n),
            "CHM_PRE V1": rng.gamma(0.7, 1.15, n),
            "GSMaP": rng.gamma(0.65, 2.2, n),
            "IMERG": rng.gamma(0.68, 2.35, n),
            "PERSIANN-CDR": rng.gamma(0.75, 3.2, n),
            "GLDAS": rng.gamma(0.70, 2.8, n),
        },
        "KGE": {
            "CHM_PRE V2": np.clip(rng.normal(0.74, 0.16, n), -0.3, 1.0),
            "CHM_PRE V1": np.clip(rng.normal(0.64, 0.18, n), -0.3, 1.0),
            "GSMaP": np.clip(rng.normal(0.41, 0.16, n), -0.3, 1.0),
            "IMERG": np.clip(rng.normal(0.36, 0.17, n), -0.3, 1.0),
            "PERSIANN-CDR": np.clip(rng.normal(0.20, 0.17, n), -0.3, 1.0),
            "GLDAS": np.clip(rng.normal(0.23, 0.18, n), -0.3, 1.0),
        },
        "RSD": {
            "CHM_PRE V2": np.clip(rng.normal(0.88, 0.11, n), 0.2, 1.3),
            "CHM_PRE V1": np.clip(rng.normal(0.78, 0.11, n), 0.2, 1.3),
            "GSMaP": np.clip(rng.normal(0.81, 0.10, n), 0.2, 1.3),
            "IMERG": np.clip(rng.normal(0.83, 0.14, n), 0.2, 1.3),
            "PERSIANN-CDR": np.clip(rng.normal(0.65, 0.18, n), 0.2, 1.3),
            "GLDAS": np.clip(rng.normal(0.77, 0.18, n), 0.2, 1.3),
        },
    }

    regions = ["NWC", "IM", "NC", "SCC", "NEC", "SWC", "QT"]
    ae_scales = [0.45, 0.28, 1.25, 1.45, 0.16, 0.25, 0.95]
    kge_means = [0.64, 0.72, 0.76, 0.68, 0.66, 0.42, 0.63]
    rsd_means = [0.81, 0.86, 0.89, 0.85, 0.83, 0.75, 0.82]

    regional = {"Absolute error (mm/d)": {}, "KGE": {}, "RSD": {}}
    for r, ae_s, km, rm in zip(regions, ae_scales, kge_means, rsd_means):
        regional["Absolute error (mm/d)"][r] = (
            rng.gamma(0.65, ae_s * 0.82, 180),
            rng.gamma(0.65, ae_s * 1.15, 180),
        )
        spread_k = 0.34 if r == "SWC" else 0.16
        regional["KGE"][r] = (
            np.clip(rng.normal(km, spread_k, 180), -0.8, 1.0),
            np.clip(rng.normal(km - 0.08, spread_k * 1.08, 180), -0.8, 1.0),
        )
        spread_r = 0.22 if r == "SWC" else 0.11
        regional["RSD"][r] = (
            np.clip(rng.normal(rm, spread_r, 180), 0.2, 1.3),
            np.clip(rng.normal(rm - 0.08, spread_r * 1.05, 180), 0.2, 1.3),
        )

    metric_specs = [
        {"top_xlim": (-0.3, 8.8), "top_xticks": [0.0, 2.5, 5.0, 7.5], "bot_xlim": (-0.2, 4.7), "bot_xticks": [0, 2, 4]},
        {"top_xlim": (-0.3, 1.08), "top_xticks": [0.0, 0.5, 1.0], "bot_xlim": (-0.85, 1.08), "bot_xticks": [-0.5, 0.0, 0.5, 1.0]},
        {"top_xlim": (0.15, 1.28), "top_xticks": [0.5, 1.0], "bot_xlim": (0.15, 1.32), "bot_xticks": [0.5, 1.0]},
    ]

    fig, _, _ = plot_horizontal_boxplot_matrix(overall, regional, metric_specs=metric_specs)
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
