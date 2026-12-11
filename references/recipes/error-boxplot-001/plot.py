"""Parameterized grouped error distribution boxplot + violin recipe (error-boxplot-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"]


def plot_error_boxplot(
    grouped_data: Mapping[str, Mapping[str, np.ndarray]],
    *,
    reference_line: float | None = 0.0,
    ylabel: str = "Station Bias (mm/day)",
    title: str = "Error Distribution Across Elevation Bands",
    show_violin: bool = True,
    figsize: tuple[float, float] = (7.2, 4.0),
) -> tuple[plt.Figure, plt.Axes, dict[str, dict[str, dict[str, float]]]]:
    """Plot grouped boxplots with optional muted violin envelope and zero reference line."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    groups = list(grouped_data.keys())
    products = list(next(iter(grouped_data.values())).keys())
    n_groups = len(groups)
    n_prod = len(products)

    fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
    if reference_line is not None:
        ax.axhline(reference_line, color="#333333", linestyle="--", linewidth=1.0, zorder=1)

    group_width = 0.76
    step = group_width / max(1, n_prod)
    summary: dict[str, dict[str, dict[str, float]]] = {}

    legend_handles = []
    for p_idx, prod in enumerate(products):
        color = OKABE_ITO[p_idx % len(OKABE_ITO)]
        positions = []
        samples_list = []
        for g_idx, grp in enumerate(groups):
            raw = np.asarray(grouped_data[grp][prod], dtype=float).ravel()
            valid = raw[np.isfinite(raw)]
            pos = g_idx - group_width / 2.0 + step * (p_idx + 0.5)
            positions.append(pos)
            samples_list.append(valid)
            summary.setdefault(grp, {})[prod] = {
                "n": float(valid.size),
                "median": float(np.median(valid)) if valid.size else float("nan"),
                "mean": float(np.mean(valid)) if valid.size else float("nan"),
                "iqr": float(np.percentile(valid, 75) - np.percentile(valid, 25)) if valid.size else float("nan"),
            }

        if show_violin:
            vp = ax.violinplot(
                samples_list,
                positions=positions,
                widths=step * 0.85,
                showmeans=False,
                showmedians=False,
                showextrema=False,
            )
            for body in vp["bodies"]:
                body.set_facecolor(color)
                body.set_edgecolor("none")
                body.set_alpha(0.22)

        bp = ax.boxplot(
            samples_list,
            positions=positions,
            widths=step * 0.42,
            patch_artist=True,
            showfliers=False,
            whis=(5, 95),
            medianprops={"color": "#111111", "linewidth": 1.4},
            whiskerprops={"color": color, "linewidth": 1.0},
            capprops={"color": color, "linewidth": 1.0},
            boxprops={"facecolor": "white", "edgecolor": color, "linewidth": 1.2},
            zorder=3,
        )
        means = [float(np.mean(s)) if s.size else np.nan for s in samples_list]
        ax.scatter(positions, means, marker="D", s=18, color=color, zorder=4)
        legend_handles.append(
            plt.Line2D([0], [0], color=color, linewidth=5, alpha=0.6, label=prod)
        )

    ax.set_xticks(np.arange(n_groups))
    ax.set_xticklabels(groups)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(handles=legend_handles, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=n_prod)
    ax.text(
        0.99,
        0.02,
        "Boxes: IQR; whiskers: 5th–95th pct; diamonds: mean",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.2,
        color="#555555",
    )
    return fig, ax, summary
