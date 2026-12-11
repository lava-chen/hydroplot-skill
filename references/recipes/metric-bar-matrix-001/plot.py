"""Parameterized 2x3 continuous & categorical metric bar matrix recipe (metric-bar-matrix-001).

Reproduces the 2x3 layout, bootstrap error bars, and unified bottom legend of
Lyu et al. (2026, ESSD Preprint, Fig. 5, CC BY 4.0).
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"
OKABE_ITO = ["#D55E00", "#009E73", "#E69F00", "#0072B2", "#56B4E9", "#CC79A7"]


def plot_metric_bar_matrix(
    products: Sequence[str],
    metrics: Mapping[str, Mapping[str, object]],
    *,
    colors: Sequence[str] = OKABE_ITO,
    figsize: tuple[float, float] = (7.4, 4.6),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Render a 2x3 multi-metric bar chart with bootstrap error bars and unified bottom legend."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    metric_names = list(metrics.keys())
    n_metrics = len(metric_names)
    ncols = 3
    nrows = int(np.ceil(n_metrics / ncols))
    x = np.arange(len(products))

    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, constrained_layout=True)
    axes_arr = np.atleast_1d(axes).ravel()
    summary: dict[str, dict[str, float]] = {}

    handles = []
    for idx, m_name in enumerate(metric_names):
        ax = axes_arr[idx]
        spec = metrics[m_name]
        vals = np.asarray(spec["values"], dtype=float)
        err = np.asarray(spec["ci"], dtype=float) if spec.get("ci") is not None else None
        ylim = spec.get("ylim")
        ylabel = str(spec.get("ylabel", m_name))

        bars = ax.bar(
            x,
            vals,
            yerr=err,
            width=0.52,
            color=[colors[i % len(colors)] for i in range(len(products))],
            edgecolor="#222222",
            linewidth=0.7,
            error_kw={"ecolor": "#222222", "elinewidth": 0.9, "capsize": 2.2},
            zorder=3,
        )
        if idx == 0:
            handles = list(bars)

        if np.any(vals < 0) and np.any(vals > 0):
            ax.axhline(0.0, color="#222222", linewidth=0.85, zorder=2)

        if ylim is not None:
            ax.set_ylim(ylim)
        ax.set_xticks([])
        ax.set_ylabel(ylabel)
        ax.set_title(f"({chr(97 + idx)})", loc="left", fontsize=9.0, fontweight="bold")
        ax.spines["top"].set_visible(True)
        ax.spines["right"].set_visible(True)
        summary[m_name] = {p: float(v) for p, v in zip(products, vals)}

    for j in range(n_metrics, axes_arr.size):
        axes_arr[j].set_visible(False)

    fig.legend(
        handles,
        list(products),
        loc="outside lower center",
        ncol=len(products),
        frameon=False,
        fontsize=8.5,
    )
    return fig, axes_arr, summary
