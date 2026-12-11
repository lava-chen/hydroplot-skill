"""Parameterized multi-source spatial precipitation comparison recipe (spatial-comparison-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def _format_lon(x: float, _pos: int) -> str:
    return f"{abs(x):.0f}°{'E' if x >= 0 else 'W'}"


def _format_lat(y: float, _pos: int) -> str:
    return f"{abs(y):.0f}°{'N' if y >= 0 else 'S'}"


def area_weighted_mean(field: np.ndarray, lat: np.ndarray) -> float:
    """Compute cosine-latitude area-weighted spatial mean ignoring NaNs."""
    arr = np.asarray(field, dtype=float)
    lat_arr = np.asarray(lat, dtype=float)
    weights = np.cos(np.deg2rad(lat_arr))
    if weights.ndim == 1:
        weights = np.broadcast_to(weights[:, None], arr.shape)
    mask = np.isfinite(arr) & np.isfinite(weights)
    if not np.any(mask):
        return float("nan")
    return float(np.sum(arr[mask] * weights[mask]) / np.sum(weights[mask]))


def plot_spatial_comparison(
    lon: np.ndarray,
    lat: np.ndarray,
    fields: Mapping[str, np.ndarray],
    *,
    basin_polygon: np.ndarray | None = None,
    units: str = "mm/yr",
    cmap: str = "YlGnBu",
    vmin: float | None = 0.0,
    vmax: float | None = None,
    figsize: tuple[float, float] = (7.4, 5.4),
) -> tuple[plt.Figure, np.ndarray, dict[str, float]]:
    """Plot multi-panel gridded precipitation climatology with shared sequential scale."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    lon_arr = np.asarray(lon, dtype=float)
    lat_arr = np.asarray(lat, dtype=float)
    names = list(fields.keys())
    n_panels = len(names)
    ncols = 2 if n_panels > 1 else 1
    nrows = int(np.ceil(n_panels / ncols))

    valid_vals = np.concatenate(
        [np.asarray(f, dtype=float)[np.isfinite(f)] for f in fields.values()]
    )
    if vmax is None:
        vmax = float(np.percentile(valid_vals, 98.0))
    if vmin is None:
        vmin = float(np.min(valid_vals))

    mean_lat = float(np.nanmean(lat_arr))
    aspect = 1.0 / max(np.cos(np.deg2rad(mean_lat)), 0.15)

    fig, axes = plt.subplots(
        nrows, ncols, figsize=figsize, sharex=True, sharey=True, constrained_layout=True
    )
    axes_arr = np.atleast_1d(axes).ravel()
    cmap_obj = plt.get_cmap(cmap).copy()
    cmap_obj.set_bad("#EFEFEF")

    spatial_means: dict[str, float] = {}
    last_mesh = None
    for idx, name in enumerate(names):
        ax = axes_arr[idx]
        arr = np.asarray(fields[name], dtype=float)
        mesh = ax.pcolormesh(
            lon_arr, lat_arr, arr, cmap=cmap_obj, vmin=vmin, vmax=vmax, shading="auto"
        )
        last_mesh = mesh
        if basin_polygon is not None:
            ax.plot(basin_polygon[:, 0], basin_polygon[:, 1], color="#222222", linewidth=1.1)

        smean = area_weighted_mean(arr, lat_arr)
        spatial_means[name] = smean
        ax.set_aspect(aspect)
        ax.set_title(f"({chr(97 + idx)}) {name}")
        ax.xaxis.set_major_formatter(plt.FuncFormatter(_format_lon))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(_format_lat))
        ax.text(
            0.03,
            0.05,
            f"Mean: {smean:.0f} {units}",
            transform=ax.transAxes,
            fontsize=7.5,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "alpha": 0.85, "edgecolor": "#CCCCCC"},
        )

    for j in range(n_panels, axes_arr.size):
        axes_arr[j].set_visible(False)

    if last_mesh is not None:
        cbar = fig.colorbar(
            last_mesh,
            ax=axes_arr[:n_panels].tolist(),
            orientation="horizontal",
            shrink=0.72,
            pad=0.04,
            extend="max",
        )
        cbar.set_label(f"Mean Annual Precipitation ({units})")

    return fig, axes_arr, spatial_means
