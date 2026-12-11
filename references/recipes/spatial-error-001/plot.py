"""Parameterized spatial precipitation error/bias map recipe (spatial-error-001).

Enforces strictly zero-centered diverging colormap (BrBG) with symmetric bounds
or TwoSlopeNorm(vcenter=0.0) so dry vs. wet bias is never distorted.
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def _format_lon(x: float, _pos: int) -> str:
    return f"{abs(x):.0f}°{'E' if x >= 0 else 'W'}"


def _format_lat(y: float, _pos: int) -> str:
    return f"{abs(y):.0f}°{'N' if y >= 0 else 'S'}"


def plot_spatial_error(
    lon: np.ndarray,
    lat: np.ndarray,
    reference: np.ndarray,
    products: Mapping[str, np.ndarray],
    *,
    basin_polygon: np.ndarray | None = None,
    units: str = "mm/day",
    cmap: str = "BrBG",
    vabs: float | None = None,
    figsize: tuple[float, float] = (7.4, 3.2),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Plot spatial bias (Product - Reference) maps with zero-centered diverging color scale."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    lon_arr = np.asarray(lon, dtype=float)
    lat_arr = np.asarray(lat, dtype=float)
    ref_arr = np.asarray(reference, dtype=float)
    names = list(products.keys())
    n_panels = len(names)

    diffs = {name: np.asarray(products[name], dtype=float) - ref_arr for name in names}
    all_abs = np.concatenate([np.abs(d[np.isfinite(d)]) for d in diffs.values()])
    if vabs is None:
        vabs = max(float(np.percentile(all_abs, 98.0)), 1e-6)
    norm = mcolors.TwoSlopeNorm(vmin=-vabs, vcenter=0.0, vmax=vabs)

    mean_lat = float(np.nanmean(lat_arr))
    aspect = 1.0 / max(np.cos(np.deg2rad(mean_lat)), 0.15)

    fig, axes = plt.subplots(
        1, n_panels, figsize=figsize, sharex=True, sharey=True, constrained_layout=True
    )
    axes_arr = np.atleast_1d(axes).ravel()
    cmap_obj = plt.get_cmap(cmap).copy()
    cmap_obj.set_bad("#EFEFEF")

    stats: dict[str, dict[str, float]] = {}
    last_mesh = None
    for idx, name in enumerate(names):
        ax = axes_arr[idx]
        d = diffs[name]
        mesh = ax.pcolormesh(lon_arr, lat_arr, d, cmap=cmap_obj, norm=norm, shading="auto")
        last_mesh = mesh
        if basin_polygon is not None:
            ax.plot(basin_polygon[:, 0], basin_polygon[:, 1], color="#222222", linewidth=1.0)

        valid = d[np.isfinite(d)]
        mean_bias = float(np.mean(valid))
        srmse = float(np.sqrt(np.mean(valid ** 2)))
        stats[name] = {"mean_bias": mean_bias, "spatial_rmse": srmse}

        ax.set_aspect(aspect)
        ax.set_title(f"({chr(97 + idx)}) {name} − Ref")
        ax.xaxis.set_major_formatter(plt.FuncFormatter(_format_lon))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(_format_lat))
        ax.text(
            0.03,
            0.05,
            f"Bias: {mean_bias:+.2f}\nRMSE: {srmse:.2f}",
            transform=ax.transAxes,
            fontsize=7.3,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "alpha": 0.85, "edgecolor": "#CCCCCC"},
        )

    if last_mesh is not None:
        cbar = fig.colorbar(
            last_mesh,
            ax=axes_arr.tolist(),
            orientation="horizontal",
            shrink=0.65,
            pad=0.06,
            extend="both",
        )
        cbar.set_label(f"Bias: Product − Reference ({units})  [Dry ← 0 → Wet]")

    return fig, axes_arr, stats
