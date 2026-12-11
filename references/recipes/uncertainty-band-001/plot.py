"""Parameterized probabilistic ensemble uncertainty band recipe (uncertainty-band-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def plot_uncertainty_band(
    time_axis: Sequence,
    ensemble: np.ndarray,
    observed: np.ndarray | None = None,
    *,
    outer_quantiles: tuple[float, float] = (5.0, 95.0),
    inner_quantiles: tuple[float, float] = (25.0, 75.0),
    clamp_non_negative: bool = True,
    ylabel: str = "Streamflow (m³/s)",
    xlabel: str = "Lead Time (days)",
    title: str = "Ensemble Hydrological Forecast with Nested Uncertainty Bands",
    figsize: tuple[float, float] = (7.0, 3.8),
) -> tuple[plt.Figure, plt.Axes, dict[str, float]]:
    """Plot nested empirical quantile bands from ensemble members (shape: [n_members, n_time])."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    ens = np.asarray(ensemble, dtype=float)
    if ens.ndim != 2:
        raise ValueError(f"Expected 2D ensemble [n_members, n_time], got shape {ens.shape}")

    x = np.asarray(time_axis)
    q_lo_out, q_hi_out = np.nanpercentile(ens, outer_quantiles, axis=0)
    q_lo_in, q_hi_in = np.nanpercentile(ens, inner_quantiles, axis=0)
    q_med = np.nanmedian(ens, axis=0)

    if clamp_non_negative:
        q_lo_out = np.maximum(0.0, q_lo_out)
        q_lo_in = np.maximum(0.0, q_lo_in)
        q_med = np.maximum(0.0, q_med)

    fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)

    ax.fill_between(
        x,
        q_lo_out,
        q_hi_out,
        color="#0072B2",
        alpha=0.18,
        label=f"{int(outer_quantiles[0])}th–{int(outer_quantiles[1])}th pct",
        zorder=1,
    )
    ax.fill_between(
        x,
        q_lo_in,
        q_hi_in,
        color="#0072B2",
        alpha=0.38,
        label=f"{int(inner_quantiles[0])}th–{int(inner_quantiles[1])}th pct (IQR)",
        zorder=2,
    )
    ax.plot(x, q_med, color="#0072B2", linewidth=1.8, label="Ensemble median", zorder=3)

    metrics: dict[str, float] = {
        "mean_outer_width": float(np.nanmean(q_hi_out - q_lo_out)),
        "mean_inner_width": float(np.nanmean(q_hi_in - q_lo_in)),
    }

    if observed is not None:
        obs = np.asarray(observed, dtype=float)
        ax.plot(
            x,
            obs,
            color="#111111",
            marker="o",
            markersize=3.2,
            linewidth=1.1,
            label="Observed",
            zorder=5,
        )
        mask = np.isfinite(obs) & np.isfinite(q_lo_out) & np.isfinite(q_hi_out)
        if np.any(mask):
            cov_out = float(np.mean((obs[mask] >= q_lo_out[mask]) & (obs[mask] <= q_hi_out[mask])))
            cov_in = float(np.mean((obs[mask] >= q_lo_in[mask]) & (obs[mask] <= q_hi_in[mask])))
            med_rmse = float(np.sqrt(np.mean((q_med[mask] - obs[mask]) ** 2)))
            metrics["outer_coverage"] = cov_out
            metrics["inner_coverage"] = cov_in
            metrics["median_rmse"] = med_rmse
            ax.text(
                0.98,
                0.95,
                f"Coverage ({int(outer_quantiles[1] - outer_quantiles[0])}%): {cov_out:.1%}\n"
                f"Coverage ({int(inner_quantiles[1] - inner_quantiles[0])}%): {cov_in:.1%}\n"
                f"Median RMSE: {med_rmse:.2f}",
                transform=ax.transAxes,
                ha="right",
                va="top",
                fontsize=7.8,
                bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.88, "edgecolor": "#CCCCCC"},
            )

    if clamp_non_negative:
        ax.set_ylim(bottom=0.0)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.88)

    return fig, ax, metrics
