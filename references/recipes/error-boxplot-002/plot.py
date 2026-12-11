"""Parameterized 2x3 horizontal boxplot matrix recipe (error-boxplot-002).

Reproduces the structural layout, inward ticks, pastel palette, and overall-vs-regional
comparison design of Hu et al. (2025, ESSD, Fig. 6, CC BY 4.0).
"""

from __future__ import annotations

from typing import Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np

DEFAULT_DATASET_COLORS = [
    "#8DD3C7",  # mint green (upgraded V2)
    "#FFFFB3",  # pale yellow (previous V1)
    "#BEBADA",  # lavender
    "#FB8072",  # salmon
    "#80B1D3",  # steel blue
    "#FDB462",  # pastel orange
]


def plot_horizontal_boxplot_matrix(
    overall_data: Mapping[str, Mapping[str, np.ndarray]],
    regional_data: Mapping[str, Mapping[str, tuple[np.ndarray, np.ndarray]]],
    *,
    metric_specs: Sequence[dict] | None = None,
    dataset_colors: Sequence[str] = DEFAULT_DATASET_COLORS,
    pair_colors: tuple[str, str] = ("#8DD3C7", "#FFFFB3"),
    figsize: tuple[float, float] = (7.4, 6.2),
) -> tuple[plt.Figure, np.ndarray, dict]:
    """Plot a 2x3 horizontal boxplot matrix (top: all datasets, bottom: V2 vs V1 by region).

    Parameters
    ----------
    overall_data : dict[metric_name, dict[dataset_name, 1d_array]]
    regional_data : dict[metric_name, dict[region_name, (primary_arr, baseline_arr)]]
    """
    metric_names = list(overall_data.keys())
    n_cols = len(metric_names)
    datasets = list(next(iter(overall_data.values())).keys())
    regions = list(next(iter(regional_data.values())).keys())

    with plt.rc_context(
        {
            "font.family": "serif",
            "font.serif": ["DejaVu Serif", "Times New Roman"],
            "font.size": 8.5,
            "axes.linewidth": 0.85,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "axes.spines.top": True,
            "axes.spines.right": True,
            "axes.grid": False,
        }
    ):
        fig, axes = plt.subplots(
            2,
            n_cols,
            figsize=figsize,
            gridspec_kw={"height_ratios": [1.0, 1.25], "hspace": 0.22, "wspace": 0.06},
        )
        axes = np.atleast_2d(axes)
        summary: dict = {"overall": {}, "regional": {}}

        # Top row: overall datasets
        y_top = np.arange(len(datasets))
        for c_idx, m_name in enumerate(metric_names):
            ax = axes[0, c_idx]
            series = []
            summary["overall"][m_name] = {}
            for d_name in datasets:
                arr = np.asarray(overall_data[m_name][d_name], dtype=float).ravel()
                valid = arr[np.isfinite(arr)]
                series.append(valid)
                summary["overall"][m_name][d_name] = {
                    "median": float(np.median(valid)),
                    "iqr": float(np.percentile(valid, 75) - np.percentile(valid, 25)),
                }

            bp = ax.boxplot(
                series,
                positions=y_top,
                vert=False,
                widths=0.56,
                patch_artist=True,
                showfliers=False,
                medianprops={"color": "#111111", "linewidth": 1.0},
                whiskerprops={"color": "#111111", "linewidth": 0.9},
                capprops={"color": "#111111", "linewidth": 0.9},
                boxprops={"edgecolor": "#111111", "linewidth": 0.9},
            )
            for idx_b, patch in enumerate(bp["boxes"]):
                patch.set_facecolor(dataset_colors[idx_b % len(dataset_colors)])

            ax.invert_yaxis()
            ax.set_yticks(y_top)
            if c_idx == 0:
                ax.set_yticklabels(datasets)
                ax.set_ylabel("Dataset", fontweight="bold")
            else:
                ax.set_yticklabels([])
            ax.set_title(f"({chr(97 + c_idx)}) {m_name}", fontsize=9.0, pad=5)
            if metric_specs and c_idx < len(metric_specs):
                spec = metric_specs[c_idx]
                if "top_xlim" in spec:
                    ax.set_xlim(spec["top_xlim"])
                if "top_xticks" in spec:
                    ax.set_xticks(spec["top_xticks"])

        # Bottom row: paired regional comparison (primary on top, baseline below)
        y_reg = np.arange(len(regions))
        offset = 0.18
        for c_idx, m_name in enumerate(metric_names):
            ax = axes[1, c_idx]
            pri_list, base_list = [], []
            summary["regional"][m_name] = {}
            for r_name in regions:
                a1, a2 = regional_data[m_name][r_name]
                v1 = np.asarray(a1, dtype=float).ravel()
                v2 = np.asarray(a2, dtype=float).ravel()
                v1, v2 = v1[np.isfinite(v1)], v2[np.isfinite(v2)]
                pri_list.append(v1)
                base_list.append(v2)
                summary["regional"][m_name][r_name] = {
                    "primary_median": float(np.median(v1)),
                    "baseline_median": float(np.median(v2)),
                }

            for vals, pos_shift, color in [
                (pri_list, -offset, pair_colors[0]),
                (base_list, +offset, pair_colors[1]),
            ]:
                bp = ax.boxplot(
                    vals,
                    positions=y_reg + pos_shift,
                    vert=False,
                    widths=0.30,
                    patch_artist=True,
                    showfliers=False,
                    medianprops={"color": "#111111", "linewidth": 0.9},
                    whiskerprops={"color": "#111111", "linewidth": 0.85},
                    capprops={"color": "#111111", "linewidth": 0.85},
                    boxprops={"facecolor": color, "edgecolor": "#111111", "linewidth": 0.85},
                )

            ax.invert_yaxis()
            ax.set_yticks(y_reg)
            if c_idx == 0:
                ax.set_yticklabels(regions)
                ax.set_ylabel("Regions", fontweight="bold")
            else:
                ax.set_yticklabels([])
            ax.set_title(f"({chr(97 + n_cols + c_idx)}) {m_name}", fontsize=9.0, pad=5)
            if metric_specs and c_idx < len(metric_specs):
                spec = metric_specs[c_idx]
                if "bot_xlim" in spec:
                    ax.set_xlim(spec["bot_xlim"])
                if "bot_xticks" in spec:
                    ax.set_xticks(spec["bot_xticks"])

        fig.supxlabel("Scores", fontsize=9.5, fontweight="bold", y=0.02)

    return fig, axes, summary
