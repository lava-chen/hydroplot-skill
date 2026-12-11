"""Parameterized multi-metric evaluation heatmap recipe (metric-heatmap-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def plot_metric_heatmap(
    matrix: np.ndarray,
    row_labels: Sequence[str],
    col_labels: Sequence[str],
    *,
    significance: np.ndarray | None = None,
    cmap: str = "YlGnBu",
    diverging_center: float | None = None,
    normalize_by: str | None = None,
    fmt: str = ".2f",
    colorbar_label: str = "KGE'09",
    title: str = "Multi-Basin Evaluation Matrix",
    figsize: tuple[float, float] = (6.6, 3.8),
) -> tuple[plt.Figure, plt.Axes, dict[str, float]]:
    """Render an annotated evaluation matrix heatmap with contrast-aware text."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    vals = np.asarray(matrix, dtype=float)
    if vals.ndim != 2:
        raise ValueError(f"Expected 2D matrix, got shape {vals.shape}")

    display_vals = vals.copy()
    if normalize_by == "column":
        col_min = np.nanmin(vals, axis=0, keepdims=True)
        col_max = np.nanmax(vals, axis=0, keepdims=True)
        denom = np.where((col_max - col_min) > 1e-12, col_max - col_min, 1.0)
        display_vals = (vals - col_min) / denom

    fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)

    norm = None
    if diverging_center is not None:
        vabs = float(np.nanmax(np.abs(display_vals - diverging_center)))
        vabs = max(vabs, 1e-6)
        norm = mcolors.TwoSlopeNorm(
            vmin=diverging_center - vabs, vcenter=diverging_center, vmax=diverging_center + vabs
        )

    im = ax.imshow(display_vals, cmap=cmap, norm=norm, aspect="auto")
    ax.grid(False)

    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_yticks(np.arange(len(row_labels)))
    ax.set_xticklabels(col_labels, rotation=20, ha="right")
    ax.set_yticklabels(row_labels)

    # White gridlines between cells
    ax.set_xticks(np.arange(-0.5, len(col_labels), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(row_labels), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=1.6)
    ax.tick_params(which="minor", bottom=False, left=False)

    cmap_obj = im.cmap
    norm_obj = im.norm
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            v = vals[i, j]
            if not np.isfinite(v):
                ax.text(j, i, "—", ha="center", va="center", color="#666666", fontsize=8.5)
                continue
            rgba = cmap_obj(norm_obj(display_vals[i, j]))
            luminance = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            txt_color = "#FFFFFF" if luminance < 0.52 else "#1A1A1A"
            sig = ""
            if significance is not None and significance[i, j]:
                sig = str(significance[i, j])
            ax.text(
                j,
                i,
                f"{v:{fmt}}{sig}",
                ha="center",
                va="center",
                color=txt_color,
                fontsize=8.5,
                fontweight="bold" if sig else "normal",
            )

    cbar = fig.colorbar(im, ax=ax, shrink=0.9, pad=0.03)
    cbar.set_label(colorbar_label if normalize_by != "column" else f"{colorbar_label} (col-normalized)")
    ax.set_title(title)

    summary = {
        "min": float(np.nanmin(vals)),
        "max": float(np.nanmax(vals)),
        "mean": float(np.nanmean(vals)),
    }
    return fig, ax, summary
