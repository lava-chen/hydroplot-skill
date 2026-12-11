"""Parameterized extreme precipitation storm event multi-panel recipe (extreme-precip-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib.colors as mcolors
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"
DEFAULT_LEVELS = [0, 10, 25, 50, 100, 150, 250]


def plot_extreme_precip_event(
    lon: np.ndarray,
    lat: np.ndarray,
    ref_total: np.ndarray,
    prod_total: np.ndarray,
    time_steps: Sequence,
    ref_series: np.ndarray,
    prod_series: np.ndarray,
    *,
    product_name: str = "Satellite Product",
    threshold: float = 50.0,
    levels: Sequence[float] = DEFAULT_LEVELS,
    spatial_units: str = "mm",
    rate_units: str = "mm/day",
    figsize: tuple[float, float] = (7.4, 5.8),
) -> tuple[plt.Figure, dict[str, plt.Axes], dict[str, float]]:
    """Plot spatial storm accumulation (top) and synchronized hyetograph (bottom)."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    lon_arr = np.asarray(lon, dtype=float)
    lat_arr = np.asarray(lat, dtype=float)
    ref_tot = np.asarray(ref_total, dtype=float)
    prod_tot = np.asarray(prod_total, dtype=float)
    ref_ts = np.asarray(ref_series, dtype=float)
    prod_ts = np.asarray(prod_series, dtype=float)
    t_arr = np.asarray(time_steps)

    cmap = plt.get_cmap("YlGnBu").copy()
    cmap.set_bad("#EFEFEF")
    norm = mcolors.BoundaryNorm(boundaries=levels, ncolors=cmap.N, extend="max")
    mean_lat = float(np.nanmean(lat_arr))
    aspect = 1.0 / max(np.cos(np.deg2rad(mean_lat)), 0.15)

    fig = plt.figure(figsize=figsize, constrained_layout=True)
    gs = gridspec.GridSpec(2, 2, figure=fig, height_ratios=[1.25, 1.0])
    ax_ref = fig.add_subplot(gs[0, 0])
    ax_prod = fig.add_subplot(gs[0, 1], sharex=ax_ref, sharey=ax_ref)
    ax_ts = fig.add_subplot(gs[1, :])

    # Peak locations
    ref_peak_idx = np.unravel_index(int(np.nanargmax(ref_tot)), ref_tot.shape)
    prod_peak_idx = np.unravel_index(int(np.nanargmax(prod_tot)), prod_tot.shape)

    mesh = None
    for ax, field, label, pidx in [
        (ax_ref, ref_tot, "(a) Gauge Reference Event Total", ref_peak_idx),
        (ax_prod, prod_tot, f"(b) {product_name} Event Total", prod_peak_idx),
    ]:
        mesh = ax.pcolormesh(lon_arr, lat_arr, field, cmap=cmap, norm=norm, shading="auto")
        px = lon_arr[pidx[1]] if lon_arr.ndim == 1 else lon_arr[pidx]
        py = lat_arr[pidx[0]] if lat_arr.ndim == 1 else lat_arr[pidx]
        ax.plot(px, py, marker="*", markersize=9, color="#D55E00", markeredgecolor="white", zorder=5)
        ax.set_aspect(aspect)
        ax.set_title(label)
        ax.text(
            0.03,
            0.05,
            f"Max: {np.nanmax(field):.0f} {spatial_units}\nMean: {np.nanmean(field):.1f} {spatial_units}",
            transform=ax.transAxes,
            fontsize=7.4,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "alpha": 0.86, "edgecolor": "#CCCCCC"},
        )

    if mesh is not None:
        cbar = fig.colorbar(
            mesh, ax=[ax_ref, ax_prod], orientation="vertical", shrink=0.92, pad=0.02, extend="max"
        )
        cbar.set_label(f"Event Total ({spatial_units})")

    # Bottom hyetograph
    ax_ts.bar(t_arr, ref_ts, width=0.65, color="#0072B2", alpha=0.55, label="Reference", zorder=2)
    ax_ts.plot(t_arr, prod_ts, color="#D55E00", marker="o", markersize=3.8, linewidth=1.6, label=product_name, zorder=4)
    ax_ts.axhline(threshold, color="#CC79A7", linestyle="--", linewidth=1.2, label=f"Extreme threshold ({threshold:.0f} {rate_units})", zorder=3)
    ax_ts.set_ylabel(f"Basin Mean Rate ({rate_units})")
    ax_ts.set_xlabel("Event Step")
    ax_ts.set_ylim(bottom=0.0)
    ax_ts.set_title("(c) Synchronized Storm Hyetograph", loc="left")
    ax_ts.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.88)

    metrics = {
        "ref_spatial_max": float(np.nanmax(ref_tot)),
        "prod_spatial_max": float(np.nanmax(prod_tot)),
        "ref_peak_rate": float(np.nanmax(ref_ts)),
        "prod_peak_rate": float(np.nanmax(prod_ts)),
        "peak_lag_steps": float(int(np.nanargmax(prod_ts)) - int(np.nanargmax(ref_ts))),
    }
    return fig, {"ref_map": ax_ref, "prod_map": ax_prod, "hyetograph": ax_ts}, metrics
