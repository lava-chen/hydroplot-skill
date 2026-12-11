"""Parameterized 3xN multi-metric spatial relative performance matrix (spatial-metric-matrix-001).

Reproduces the row-shared symmetric diverging colorbar matrix design of
Zhang et al. (2026, ESSD Preprint, Fig. 5, CC BY 4.0), with polarity-aware
colormap orientation so blue consistently denotes improvement.
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def plot_spatial_metric_matrix(
    lon: np.ndarray,
    lat: np.ndarray,
    row_specs: Sequence[Mapping[str, object]],
    col_names: Sequence[str],
    *,
    figsize: tuple[float, float] = (7.6, 4.6),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Render a rows(metrics) x cols(product pairs) spatial difference matrix.

    Each item in `row_specs`:
        {
            "label": "ΔCC [-]",
            "fields": [2d_array_per_col...],
            "vabs": 0.3,
            "higher_is_better": True,
        }
    """
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    lon_arr = np.asarray(lon, dtype=float)
    lat_arr = np.asarray(lat, dtype=float)
    nrows = len(row_specs)
    ncols = len(col_names)
    mean_lat = float(np.nanmean(lat_arr))
    aspect = 1.0 / max(np.cos(np.deg2rad(mean_lat)), 0.15)

    fig, axes = plt.subplots(
        nrows, ncols, figsize=figsize, sharex=True, sharey=True, constrained_layout=True
    )
    axes = np.atleast_2d(axes)
    summary: dict[str, dict[str, float]] = {}

    panel_idx = 0
    for r_idx, rspec in enumerate(row_specs):
        label = str(rspec["label"])
        fields = rspec["fields"]
        vabs = float(rspec["vabs"])
        higher_better = bool(rspec.get("higher_is_better", True))
        # Orient so blue consistently indicates improvement
        cmap_name = "RdBu" if higher_better else "RdBu_r"
        cmap = plt.get_cmap(cmap_name).copy()
        cmap.set_bad("#B8B8B8")
        norm = mcolors.TwoSlopeNorm(vmin=-vabs, vcenter=0.0, vmax=vabs)

        summary[label] = {}
        last_mesh = None
        for c_idx, cname in enumerate(col_names):
            ax = axes[r_idx, c_idx]
            arr = np.asarray(fields[c_idx], dtype=float)
            mesh = ax.pcolormesh(lon_arr, lat_arr, arr, cmap=cmap, norm=norm, shading="auto")
            last_mesh = mesh
            ax.set_aspect(aspect)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.spines["top"].set_visible(True)
            ax.spines["right"].set_visible(True)
            if r_idx == 0:
                ax.set_title(cname, fontsize=8.5, fontweight="bold", pad=4)
            if c_idx == 0:
                ax.set_ylabel(label, fontsize=8.2, fontweight="bold")
            ax.text(
                0.04,
                0.08,
                f"({chr(97 + panel_idx)})",
                transform=ax.transAxes,
                fontsize=7.5,
                fontweight="bold",
                bbox={"boxstyle": "round,pad=0.15", "facecolor": "white", "alpha": 0.78, "edgecolor": "none"},
            )
            valid = arr[np.isfinite(arr)]
            summary[label][cname] = float(np.mean(valid)) if valid.size else float("nan")
            panel_idx += 1

        if last_mesh is not None:
            fig.colorbar(
                last_mesh,
                ax=axes[r_idx, :].tolist(),
                orientation="vertical",
                shrink=0.88,
                pad=0.015,
                extend="both",
            )

    return fig, axes, summary
