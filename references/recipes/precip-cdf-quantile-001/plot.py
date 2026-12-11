"""Parameterized zero-aware precipitation exceedance & Q-Q plot recipe (precip-cdf-quantile-001)."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"]


def plot_precip_cdf_quantile(
    observed: np.ndarray,
    products: Mapping[str, np.ndarray],
    *,
    wet_threshold: float = 0.1,
    units: str = "mm/day",
    figsize: tuple[float, float] = (7.4, 3.8),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, float]]]:
    """Plot wet-day exceedance probability (log-y) and empirical Q-Q plot with dry-day accounting."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    obs_all = np.asarray(observed, dtype=float).ravel()
    obs_all = obs_all[np.isfinite(obs_all)]
    obs_dry_frac = float(np.mean(obs_all < wet_threshold))
    obs_wet = np.sort(obs_all[obs_all >= wet_threshold])
    if obs_wet.size < 10:
        raise ValueError("Need at least 10 wet-day observations.")

    fig, axes = plt.subplots(1, 2, figsize=figsize, constrained_layout=True)
    ax_exc, ax_qq = axes

    # Weibull exceedance probability: 1 - rank / (N + 1)
    obs_exc = 1.0 - (np.arange(1, obs_wet.size + 1) / (obs_wet.size + 1.0))
    ax_exc.plot(obs_wet, obs_exc, color="#111111", linewidth=1.8, label=f"Observed (dry={obs_dry_frac:.0%})", zorder=4)

    q_grid = np.linspace(0.05, 0.995, 200)
    obs_q = np.quantile(obs_wet, q_grid)
    key_q = [0.90, 0.95, 0.99]
    obs_key_q = np.quantile(obs_wet, key_q)

    metrics: dict[str, dict[str, float]] = {
        "Observed": {
            "dry_fraction": obs_dry_frac,
            "p95": float(obs_key_q[1]),
            "p99": float(obs_key_q[2]),
        }
    }

    max_q_val = float(obs_q[-1])
    for idx, (name, raw_arr) in enumerate(products.items()):
        arr = np.asarray(raw_arr, dtype=float).ravel()
        arr = arr[np.isfinite(arr)]
        dry_frac = float(np.mean(arr < wet_threshold))
        wet = np.sort(arr[arr >= wet_threshold])
        color = OKABE_ITO[idx % len(OKABE_ITO)]

        exc = 1.0 - (np.arange(1, wet.size + 1) / (wet.size + 1.0))
        ax_exc.plot(wet, exc, color=color, linewidth=1.4, label=f"{name} (dry={dry_frac:.0%})", zorder=3)

        prod_q = np.quantile(wet, q_grid)
        prod_key_q = np.quantile(wet, key_q)
        max_q_val = max(max_q_val, float(prod_q[-1]))

        ax_qq.plot(obs_q, prod_q, color=color, linewidth=1.5, label=name, zorder=3)
        ax_qq.scatter(obs_key_q, prod_key_q, color=color, s=24, edgecolors="white", linewidths=0.5, zorder=5)

        metrics[name] = {
            "dry_fraction": dry_frac,
            "p95": float(prod_key_q[1]),
            "p99": float(prod_key_q[2]),
        }

    ax_exc.set_yscale("log")
    ax_exc.set_xlabel(f"Wet-Day Intensity ({units}, P ≥ {wet_threshold})")
    ax_exc.set_ylabel("Exceedance Probability  1 − F(x)")
    ax_exc.set_title("(a) Wet-Day Exceedance Curve", loc="left")
    ax_exc.legend(loc="upper right", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.88)

    lim = (0.0, max_q_val * 1.06)
    ax_qq.plot(lim, lim, color="#333333", linestyle="--", linewidth=1.0, label="1:1")
    for q_label, xq in zip(["P90", "P95", "P99"], obs_key_q):
        ax_qq.axvline(xq, color="#CCCCCC", linestyle=":", linewidth=0.8, zorder=1)
        ax_qq.text(xq, lim[1] * 0.96, q_label, ha="center", va="top", fontsize=7.0, color="#555555")
    ax_qq.set_xlim(lim)
    ax_qq.set_ylim(lim)
    ax_qq.set_aspect("equal", adjustable="box")
    ax_qq.set_xlabel(f"Observed Quantiles ({units})")
    ax_qq.set_ylabel(f"Product Quantiles ({units})")
    ax_qq.set_title("(b) Wet-Day Q-Q Plot (P90 / P95 / P99)", loc="left")
    ax_qq.legend(loc="lower right", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.88)

    return fig, axes, metrics
