"""Parameterized multi-metric ablation study delta comparison recipe (ablation-comparison-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"


def plot_ablation_comparison(
    variants: Sequence[str],
    metrics: Mapping[str, Mapping[str, object]],
    *,
    baseline_index: int = 0,
    figsize: tuple[float, float] = (7.4, 3.6),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Plot horizontal signed deltas (Variant - Baseline) across multiple metrics.

    Each entry in `metrics` is a dict:
        {
            "values": Sequence[float],
            "ci": Optional[Sequence[float]],   # half-width CI per variant
            "higher_is_better": bool,
            "unit": str,
        }
    """
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    metric_names = list(metrics.keys())
    n_metrics = len(metric_names)
    fig, axes = plt.subplots(1, n_metrics, figsize=figsize, sharey=True, constrained_layout=True)
    axes_arr = np.atleast_1d(axes).ravel()

    y_pos = np.arange(len(variants))
    deltas_out: dict[str, dict[str, float]] = {}

    for idx, m_name in enumerate(metric_names):
        ax = axes_arr[idx]
        spec = metrics[m_name]
        vals = np.asarray(spec["values"], dtype=float)
        ci = np.asarray(spec["ci"], dtype=float) if spec.get("ci") is not None else None
        higher_better = bool(spec.get("higher_is_better", True))
        unit = str(spec.get("unit", ""))

        base_val = float(vals[baseline_index])
        deltas = vals - base_val
        deltas_out[m_name] = {v: float(d) for v, d in zip(variants, deltas)}

        colors = []
        for i, d in enumerate(deltas):
            if i == baseline_index or abs(d) < 1e-12:
                colors.append("#888888")
            else:
                improved = (d > 0) if higher_better else (d < 0)
                colors.append("#0072B2" if improved else "#D55E00")

        ax.axvline(0.0, color="#222222", linestyle="--", linewidth=1.0, zorder=1)
        ax.barh(
            y_pos,
            deltas,
            xerr=ci,
            height=0.58,
            color=colors,
            alpha=0.88,
            error_kw={"ecolor": "#333333", "elinewidth": 1.0, "capsize": 2.5},
            zorder=3,
        )

        max_abs = max(float(np.max(np.abs(deltas))), 1e-6)
        pad = max_abs * 0.08
        for i, d in enumerate(deltas):
            ha = "left" if d >= 0 else "right"
            offset = pad if d >= 0 else -pad
            if ci is not None:
                offset = (ci[i] + pad) if d >= 0 else -(ci[i] + pad)
            label = "Base" if i == baseline_index else f"{d:+.3f}"
            ax.text(d + offset, i, label, va="center", ha=ha, fontsize=7.5, color="#222222")

        ax.set_xlim(-max_abs * 1.48, max_abs * 1.48)
        unit_str = f" ({unit})" if unit else ""
        arrow = "↑" if higher_better else "↓"
        ax.set_xlabel(f"Δ{m_name}{unit_str} [{arrow} better]")
        ax.set_title(f"({chr(97 + idx)}) {m_name} | Base={base_val:.2f}", fontsize=9.0)

    axes_arr[0].set_yticks(y_pos)
    axes_arr[0].set_yticklabels(variants)
    axes_arr[0].invert_yaxis()

    return fig, axes_arr, deltas_out
