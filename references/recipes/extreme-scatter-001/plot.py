"""Parameterized 1x3 extreme storm hourly scatter validation recipe (extreme-scatter-001).

Reproduces the 1x3 square scatter layout, hollow-circle markers, 1:1 & OLS lines,
and compact metric block of Ma et al. (2020, ESSD, Fig. 12, CC BY 4.0), with an
added subtle translucent bbox behind the metric text to prevent point occlusion.
"""

from __future__ import annotations

from typing import Mapping

import matplotlib.pyplot as plt
import numpy as np


def compute_storm_scatter_metrics(observed: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    obs = np.asarray(observed, dtype=float).ravel()
    pred = np.asarray(predicted, dtype=float).ravel()
    mask = np.isfinite(obs) & np.isfinite(pred)
    obs, pred = obs[mask], pred[mask]
    if obs.size < 2:
        raise ValueError("Need at least 2 finite paired points.")
    slope, intercept = np.polyfit(obs, pred, 1)
    cc = float(np.corrcoef(obs, pred)[0, 1]) if (np.std(obs) > 0 and np.std(pred) > 0) else float("nan")
    rel_bias_pct = 100.0 * float(np.sum(pred - obs)) / max(float(np.sum(obs)), 1e-12)
    rmse = float(np.sqrt(np.mean((pred - obs) ** 2)))
    mae = float(np.mean(np.abs(pred - obs)))
    return {
        "n": float(obs.size),
        "slope": float(slope),
        "intercept": float(intercept),
        "cc": cc,
        "bias_pct": rel_bias_pct,
        "rmse": rmse,
        "mae": mae,
    }


def plot_extreme_storm_scatter(
    observed: np.ndarray,
    products: Mapping[str, np.ndarray],
    *,
    event_label: str = "2015 Chan-hom",
    axis_limit: float = 20.0,
    tick_step: float = 5.0,
    units: str = r"mm h$^{-1}$",
    figsize: tuple[float, float] = (7.6, 2.85),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Render 1xN square hourly storm validation scatter plots."""
    names = list(products.keys())
    n_panels = len(names)
    obs_arr = np.asarray(observed, dtype=float).ravel()

    with plt.rc_context(
        {
            "font.family": "serif",
            "font.serif": ["DejaVu Serif", "Times New Roman"],
            "font.size": 8.5,
            "axes.linewidth": 0.85,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
        }
    ):
        fig, axes = plt.subplots(1, n_panels, figsize=figsize, constrained_layout=True)
        axes_arr = np.atleast_1d(axes).ravel()
        metrics_all: dict[str, dict[str, float]] = {}
        ticks = np.arange(0.0, axis_limit + 1e-9, tick_step)

        for idx, name in enumerate(names):
            ax = axes_arr[idx]
            pred_arr = np.asarray(products[name], dtype=float).ravel()
            m = compute_storm_scatter_metrics(obs_arr, pred_arr)
            metrics_all[name] = m
            mask = np.isfinite(obs_arr) & np.isfinite(pred_arr)

            ax.scatter(
                obs_arr[mask],
                pred_arr[mask],
                s=7.5,
                facecolors="none",
                edgecolors="#111111",
                linewidths=0.55,
                alpha=0.55,
                rasterized=True,
                zorder=2,
            )
            ax.plot([0, axis_limit], [0, axis_limit], color="#111111", linewidth=0.85, zorder=3)
            xs = np.array([0.0, axis_limit])
            ax.plot(
                xs,
                m["slope"] * xs + m["intercept"],
                color="#777777",
                linestyle=":",
                linewidth=1.0,
                zorder=3,
            )

            sign = "+" if m["intercept"] >= 0 else "-"
            txt = (
                f"y = {m['slope']:.2f}x {sign} {abs(m['intercept']):.2f}\n"
                f"CC = {m['cc']:.2f}\n"
                f"Bias = {m['bias_pct']:+.2f}%\n"
                f"RMSE = {m['rmse']:.2f}\n"
                f"MAE = {m['mae']:.2f}"
            )
            ax.text(
                0.04,
                0.96,
                txt,
                transform=ax.transAxes,
                va="top",
                ha="left",
                fontsize=7.3,
                fontweight="bold",
                bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "alpha": 0.84, "edgecolor": "none"},
                zorder=4,
            )

            ax.set_xlim(0.0, axis_limit)
            ax.set_ylim(0.0, axis_limit)
            ax.set_xticks(ticks)
            ax.set_yticks(ticks)
            ax.set_aspect("equal", adjustable="box")
            ax.set_xlabel(f"Gauge ({units})\n({chr(97 + idx)})", fontweight="bold")
            ax.set_ylabel(f"{name} ({units})", fontweight="bold")
            ax.set_title(f"{name} {event_label}", fontsize=9.0, fontweight="bold", pad=5)

    return fig, axes_arr, metrics_all
