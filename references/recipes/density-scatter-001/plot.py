"""Parameterized density scatter plotting recipe (density-scatter-001).

Evaluates paired observed vs. predicted precipitation (or hydrological flux)
with Gaussian KDE / 2D-histogram density coloring, 1:1 identity line, OLS
regression line, and exact continuous evaluation metrics (N, CC, RMSE, Bias, KGE'09).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def compute_paired_metrics(observed: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    """Compute exact continuous metrics on pairwise finite arrays."""
    obs = np.asarray(observed, dtype=float).ravel()
    pred = np.asarray(predicted, dtype=float).ravel()
    if obs.shape != pred.shape:
        raise ValueError(f"Shape mismatch: observed {obs.shape} vs predicted {pred.shape}")
    mask = np.isfinite(obs) & np.isfinite(pred)
    obs, pred = obs[mask], pred[mask]
    n = int(obs.size)
    if n < 2:
        raise ValueError(f"Need at least 2 finite paired samples, got {n}")

    diff = pred - obs
    bias = float(np.mean(diff))
    rmse = float(np.sqrt(np.mean(diff ** 2)))
    mae = float(np.mean(np.abs(diff)))
    std_o = float(np.std(obs, ddof=0))
    std_p = float(np.std(pred, ddof=0))
    mean_o = float(np.mean(obs))
    mean_p = float(np.mean(pred))
    cc = float(np.corrcoef(obs, pred)[0, 1]) if (std_o > 0 and std_p > 0) else float("nan")
    alpha = (std_p / std_o) if std_o > 0 else float("nan")
    beta = (mean_p / mean_o) if abs(mean_o) > 1e-12 else float("nan")
    kge_2009 = (
        float(1.0 - np.sqrt((cc - 1.0) ** 2 + (alpha - 1.0) ** 2 + (beta - 1.0) ** 2))
        if np.all(np.isfinite([cc, alpha, beta]))
        else float("nan")
    )
    return {
        "n": float(n),
        "cc": cc,
        "rmse": rmse,
        "mae": mae,
        "bias": bias,
        "kge_2009": kge_2009,
    }


def _estimate_density(x: np.ndarray, y: np.ndarray, method: str = "kde") -> np.ndarray:
    if method == "kde" and x.size <= 8000:
        try:
            from scipy.stats import gaussian_kde

            xy = np.vstack([x, y])
            z = gaussian_kde(xy)(xy)
            return z / max(float(np.max(z)), 1e-12)
        except Exception:
            pass
    # Fast 2D histogram density fallback (handles huge N or singular covariance)
    hist, xedges, yedges = np.histogram2d(x, y, bins=60)
    xi = np.clip(np.searchsorted(xedges, x, side="right") - 1, 0, hist.shape[0] - 1)
    yi = np.clip(np.searchsorted(yedges, y, side="right") - 1, 0, hist.shape[1] - 1)
    z = hist[xi, yi]
    return z / max(float(np.max(z)), 1e-12)


def plot_density_scatter(
    observed: np.ndarray,
    predicted: np.ndarray,
    *,
    ax: plt.Axes | None = None,
    density_method: str = "kde",
    show_metrics: bool = True,
    show_identity_line: bool = True,
    show_regression: bool = True,
    cmap: str = "viridis",
    axis_limits: tuple[float, float] | None = None,
    units: str = "mm/day",
    title: str = "",
    point_size: float = 10.0,
) -> tuple[plt.Figure, plt.Axes, dict[str, float], Any]:
    """Plot a single paired density scatter panel."""
    obs = np.asarray(observed, dtype=float).ravel()
    pred = np.asarray(predicted, dtype=float).ravel()
    metrics = compute_paired_metrics(obs, pred)
    mask = np.isfinite(obs) & np.isfinite(pred)
    obs, pred = obs[mask], pred[mask]

    if ax is None:
        if STYLE_PATH.exists():
            plt.style.use(str(STYLE_PATH))
        fig, ax = plt.subplots(figsize=(4.2, 4.0), constrained_layout=True)
    else:
        fig = ax.figure

    z = _estimate_density(obs, pred, method=density_method)
    order = np.argsort(z)
    sc = ax.scatter(
        obs[order],
        pred[order],
        c=z[order],
        s=point_size,
        cmap=cmap,
        vmin=0.0,
        vmax=1.0,
        edgecolors="none",
        rasterized=True,
    )

    if axis_limits is None:
        lo = min(0.0, float(np.min(obs)), float(np.min(pred)))
        hi = float(np.percentile(np.concatenate([obs, pred]), 99.5)) * 1.08
        axis_limits = (lo, max(hi, lo + 1.0))

    if show_identity_line:
        ax.plot(axis_limits, axis_limits, linestyle="--", color="#333333", linewidth=1.0, label="1:1")

    if show_regression and np.std(obs) > 0:
        slope, intercept = np.polyfit(obs, pred, 1)
        xs = np.array(axis_limits)
        ax.plot(xs, slope * xs + intercept, color="#D55E00", linewidth=1.2, label="OLS")

    ax.set_xlim(axis_limits)
    ax.set_ylim(axis_limits)
    ax.set_aspect("equal", adjustable="box")
    if title:
        ax.set_title(title)

    if show_metrics:
        text = (
            f"N = {int(metrics['n'])}\n"
            f"CC = {metrics['cc']:.2f}\n"
            f"RMSE = {metrics['rmse']:.2f} {units}\n"
            f"Bias = {metrics['bias']:+.2f} {units}\n"
            f"KGE'09 = {metrics['kge_2009']:.2f}"
        )
        ax.text(
            0.04,
            0.96,
            text,
            transform=ax.transAxes,
            va="top",
            ha="left",
            fontsize=7.5,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.85, "edgecolor": "#CCCCCC"},
        )

    return fig, ax, metrics, sc


def plot_multi_product_density_scatter(
    observed: np.ndarray,
    products: Mapping[str, np.ndarray],
    *,
    units: str = "mm/day",
    cmap: str = "viridis",
    density_method: str = "kde",
    figsize: tuple[float, float] = (7.2, 6.2),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Plot a shared-axis multi-panel density scatter comparing products against observations."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    names = list(products.keys())
    n_prod = len(names)
    ncols = 2 if n_prod > 1 else 1
    nrows = int(np.ceil(n_prod / ncols))

    obs_arr = np.asarray(observed, dtype=float).ravel()
    all_vals = [obs_arr[np.isfinite(obs_arr)]]
    for arr in products.values():
        a = np.asarray(arr, dtype=float).ravel()
        all_vals.append(a[np.isfinite(a)])
    merged = np.concatenate(all_vals)
    hi = float(np.percentile(merged, 99.5)) * 1.08
    axis_limits = (0.0, max(hi, 1.0))

    fig, axes = plt.subplots(
        nrows, ncols, figsize=figsize, sharex=True, sharey=True, constrained_layout=True
    )
    axes_arr = np.atleast_1d(axes).ravel()
    metrics_all: dict[str, dict[str, float]] = {}
    last_sc = None

    for idx, name in enumerate(names):
        ax = axes_arr[idx]
        _, _, m, sc = plot_density_scatter(
            obs_arr,
            products[name],
            ax=ax,
            density_method=density_method,
            cmap=cmap,
            axis_limits=axis_limits,
            units=units,
            title=f"({chr(97 + idx)}) {name}",
        )
        metrics_all[name] = m
        last_sc = sc
        if idx // ncols == nrows - 1:
            ax.set_xlabel(f"Observed Precipitation ({units})")
        if idx % ncols == 0:
            ax.set_ylabel(f"Estimated Precipitation ({units})")

    for j in range(n_prod, axes_arr.size):
        axes_arr[j].set_visible(False)

    if last_sc is not None:
        cbar = fig.colorbar(last_sc, ax=axes_arr[:n_prod].tolist(), shrink=0.85, pad=0.02)
        cbar.set_label("Normalized Point Density")

    return fig, axes_arr, metrics_all
