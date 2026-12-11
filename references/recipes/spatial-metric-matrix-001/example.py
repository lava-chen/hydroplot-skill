"""Runnable example for spatial-metric-matrix-001 (Zhang et al. 2026, ESSD Preprint, Fig. 5)."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_spatial_metric_matrix

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(2026)
    lon = np.linspace(70.0, 135.0, 52)
    lat = np.linspace(18.0, 52.0, 32)
    xx, yy = np.meshgrid(lon, lat)
    mask = ((xx - 103.0) / 28.0) ** 2 + ((yy - 35.0) / 15.0) ** 2 > 1.0

    def _field(bias: float, scale: float) -> np.ndarray:
        f = bias + scale * np.sin((xx - 80.0) * 0.12) * np.cos((yy - 20.0) * 0.14) + rng.normal(0, scale * 0.35, xx.shape)
        return np.where(mask, np.nan, f)

    cols = ["Merged − ERA5", "Merged − IMERG", "Merged − CMORPH", "Merged − MSWEP"]
    row_specs = [
        {"label": "ΔCC [-]", "vabs": 0.3, "higher_is_better": True, "fields": [_field(0.11, 0.08), _field(0.08, 0.07), _field(0.14, 0.09), _field(0.05, 0.06)]},
        {"label": "ΔRMSE (mm/d)", "vabs": 2.0, "higher_is_better": False, "fields": [_field(-0.75, 0.55), _field(-0.55, 0.45), _field(-0.95, 0.60), _field(-0.35, 0.40)]},
        {"label": "Δ|ME| (mm/d)", "vabs": 0.4, "higher_is_better": False, "fields": [_field(-0.14, 0.12), _field(-0.08, 0.10), _field(-0.16, 0.12), _field(-0.06, 0.09)]},
    ]
    fig, _, _ = plot_spatial_metric_matrix(lon, lat, row_specs, cols)
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
