"""Parameterized study area catchment DEM & gauge network map recipe (basin-stations-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def _format_lon(x: float, _pos: int) -> str:
    return f"{abs(x):.1f}°{'E' if x >= 0 else 'W'}"


def _format_lat(y: float, _pos: int) -> str:
    return f"{abs(y):.1f}°{'N' if y >= 0 else 'S'}"


def _truncate_cmap(name: str, lo: float = 0.25, hi: float = 1.0) -> mcolors.Colormap:
    base = plt.get_cmap(name)
    return mcolors.LinearSegmentedColormap.from_list(
        f"{name}_land", base(np.linspace(lo, hi, 256))
    )


def plot_basin_stations(
    lon: np.ndarray,
    lat: np.ndarray,
    dem: np.ndarray,
    basin_polygon: np.ndarray,
    stations_lon: np.ndarray,
    stations_lat: np.ndarray,
    *,
    rivers: Sequence[np.ndarray] | None = None,
    outlet: tuple[float, float] | None = None,
    scale_km: float = 50.0,
    title: str = "Study Catchment Elevation & Rain-Gauge Network",
    figsize: tuple[float, float] = (6.6, 5.2),
) -> tuple[plt.Figure, plt.Axes, dict[str, float]]:
    """Render a study-area catchment map with clipped land DEM, rivers, gauges, scale bar, and north arrow."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    lon_arr = np.asarray(lon, dtype=float)
    lat_arr = np.asarray(lat, dtype=float)
    dem_arr = np.asarray(dem, dtype=float)
    s_lon = np.asarray(stations_lon, dtype=float)
    s_lat = np.asarray(stations_lat, dtype=float)

    mean_lat = float(np.nanmean(lat_arr))
    aspect = 1.0 / max(np.cos(np.deg2rad(mean_lat)), 0.15)

    fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
    land_cmap = _truncate_cmap("terrain", 0.25, 0.98)
    land_cmap.set_bad("#F5F5F5")

    mesh = ax.pcolormesh(lon_arr, lat_arr, dem_arr, cmap=land_cmap, shading="auto", zorder=1)
    ax.plot(basin_polygon[:, 0], basin_polygon[:, 1], color="#222222", linewidth=1.6, label="Basin boundary", zorder=3)

    if rivers:
        for i, r in enumerate(rivers):
            ax.plot(
                r[:, 0],
                r[:, 1],
                color="#0072B2",
                linewidth=1.3 if i == 0 else 0.85,
                label="River network" if i == 0 else None,
                zorder=4,
            )

    ax.scatter(
        s_lon,
        s_lat,
        s=28,
        color="#D55E00",
        edgecolors="white",
        linewidths=0.6,
        label=f"Rain gauges (n={s_lon.size})",
        zorder=5,
    )

    if outlet is not None:
        ax.scatter(
            [outlet[0]],
            [outlet[1]],
            s=65,
            marker="^",
            color="#111111",
            edgecolors="white",
            linewidths=0.7,
            label="Basin outlet",
            zorder=6,
        )

    ax.set_aspect(aspect)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_format_lon))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_format_lat))
    ax.set_title(title)

    # Scale bar in bottom-left
    km_per_deg_lon = 111.32 * max(np.cos(np.deg2rad(mean_lat)), 0.15)
    bar_deg = scale_km / km_per_deg_lon
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    bx0 = xlim[0] + 0.06 * (xlim[1] - xlim[0])
    by0 = ylim[0] + 0.08 * (ylim[1] - ylim[0])
    ax.plot([bx0, bx0 + bar_deg], [by0, by0], color="#111111", linewidth=2.5, zorder=7)
    ax.text(bx0 + bar_deg / 2.0, by0 + 0.025 * (ylim[1] - ylim[0]), f"{scale_km:.0f} km", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    # North arrow in top-right
    ax.annotate(
        "N",
        xy=(0.94, 0.94),
        xytext=(0.94, 0.82),
        xycoords="axes fraction",
        textcoords="axes fraction",
        ha="center",
        va="center",
        fontsize=9,
        fontweight="bold",
        arrowprops={"arrowstyle": "-|>", "color": "#111111", "lw": 1.4},
    )

    cbar = fig.colorbar(mesh, ax=ax, shrink=0.88, pad=0.02)
    cbar.set_label("Elevation (m a.s.l.)")
    ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.9)

    metrics = {
        "n_stations": float(s_lon.size),
        "dem_min_m": float(np.nanmin(dem_arr)),
        "dem_max_m": float(np.nanmax(dem_arr)),
        "dem_mean_m": float(np.nanmean(dem_arr)),
    }
    return fig, ax, metrics
