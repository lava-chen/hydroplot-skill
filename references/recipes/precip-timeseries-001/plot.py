"""Parameterized precipitation time series & cumulative curve recipe (precip-timeseries-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]
LINESTYLES = ["-", "--", "-.", ":"]


def _rolling_mean(arr: np.ndarray, window: int) -> np.ndarray:
    if window <= 1:
        return arr.copy()
    out = np.full_like(arr, np.nan, dtype=float)
    half = window // 2
    for i in range(arr.size):
        lo = max(0, i - half)
        hi = min(arr.size, i + half + 1)
        seg = arr[lo:hi]
        valid = seg[np.isfinite(seg)]
        if valid.size > 0:
            out[i] = float(np.mean(valid))
    return out


def plot_precip_timeseries(
    dates: Sequence,
    observed: np.ndarray,
    products: Mapping[str, np.ndarray],
    *,
    rolling_window: int = 7,
    wet_season_span: tuple | None = None,
    units: str = "mm/day",
    figsize: tuple[float, float] = (7.2, 4.8),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Plot paired precipitation time series (top) and cumulative precipitation (bottom)."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    obs = np.asarray(observed, dtype=float)
    x = np.arange(obs.size) if len(dates) != obs.size else np.asarray(dates)

    fig, axes = plt.subplots(
        2, 1, figsize=figsize, sharex=True, height_ratios=[1.2, 1.0], constrained_layout=True
    )
    ax_top, ax_bot = axes

    if wet_season_span is not None:
        for ax in axes:
            ax.axvspan(wet_season_span[0], wet_season_span[1], color="#E3F2FD", alpha=0.55, zorder=0)

    # Top panel: observed daily bars + smoothed product lines
    ax_top.bar(x, np.where(np.isfinite(obs), obs, 0.0), width=1.0, color="#B0C4DE", alpha=0.7, label="Gauge (daily)", zorder=1)
    obs_smooth = _rolling_mean(obs, rolling_window)
    ax_top.plot(x, obs_smooth, color="#111111", linewidth=1.6, label=f"Gauge ({rolling_window}d mean)", zorder=4)

    # Common valid mask for fair cumulative comparison
    common_mask = np.isfinite(obs)
    for arr in products.values():
        common_mask &= np.isfinite(np.asarray(arr, dtype=float))

    obs_cum = np.cumsum(np.where(common_mask, obs, 0.0))
    ax_bot.plot(x, obs_cum, color="#111111", linewidth=1.8, label="Gauge", zorder=4)

    metrics: dict[str, dict[str, float]] = {}
    for idx, (name, raw_arr) in enumerate(products.items()):
        arr = np.asarray(raw_arr, dtype=float)
        color = OKABE_ITO[idx % len(OKABE_ITO)]
        ls = LINESTYLES[idx % len(LINESTYLES)]
        ax_top.plot(x, _rolling_mean(arr, rolling_window), color=color, linestyle=ls, linewidth=1.4, label=name, zorder=3)

        cum = np.cumsum(np.where(common_mask, arr, 0.0))
        pbias = 100.0 * (float(cum[-1]) - float(obs_cum[-1])) / max(float(obs_cum[-1]), 1e-9)
        valid_o, valid_p = obs[common_mask], arr[common_mask]
        cc = float(np.corrcoef(valid_o, valid_p)[0, 1]) if valid_o.size > 1 else float("nan")
        rmse = float(np.sqrt(np.mean((valid_p - valid_o) ** 2)))
        metrics[name] = {"cc": cc, "rmse": rmse, "pbias_pct": pbias}
        ax_bot.plot(x, cum, color=color, linestyle=ls, linewidth=1.5, label=f"{name} ({pbias:+.1f}%)", zorder=3)

    ax_top.set_ylabel(f"Precipitation ({units})")
    ax_top.set_ylim(bottom=0)
    ax_top.set_title("(a) Daily & Rolling-Mean Precipitation", loc="left")
    ax_top.legend(loc="upper right", ncol=2, frameon=True, facecolor="white", framealpha=0.85)

    ax_bot.set_ylabel("Cumulative Precipitation (mm)")
    ax_bot.set_xlabel("Time")
    ax_bot.set_ylim(bottom=0)
    ax_bot.set_title("(b) Cumulative Precipitation Volume (Common Valid Days)", loc="left")
    ax_bot.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.85)

    return fig, axes, metrics
