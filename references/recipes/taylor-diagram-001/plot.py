"""Parameterized Taylor Diagram recipe (taylor-diagram-001).

Strictly follows Taylor (2001) Law of Cosines using centered RMSD (E')
with consistent ddof=0, automatic semicircle expansion for negative correlations,
and explicit mean Bias reporting to mitigate Taylor diagram bias blindness.
"""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[3] / "assets" / "styles" / "hydroplot.mplstyle"
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#333333"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X"]


def compute_taylor_stats(
    reference: np.ndarray,
    model: np.ndarray,
    *,
    normalize: bool = False,
) -> dict[str, float]:
    """Compute exact Taylor statistics (std_ref, std_mod, corr, crmsd, bias)."""
    r = np.asarray(reference, dtype=float).ravel()
    m = np.asarray(model, dtype=float).ravel()
    if r.shape != m.shape:
        raise ValueError(f"Shape mismatch: {r.shape} vs {m.shape}")
    mask = np.isfinite(r) & np.isfinite(m)
    r, m = r[mask], m[mask]
    if r.size < 2:
        raise ValueError("Need at least 2 finite paired observations.")

    std_r = float(np.std(r, ddof=0))
    std_m = float(np.std(m, ddof=0))
    corr = float(np.corrcoef(r, m)[0, 1]) if (std_r > 0 and std_m > 0) else 0.0
    corr = float(np.clip(corr, -1.0, 1.0))
    bias = float(np.mean(m - r))
    crmsd = float(np.sqrt(np.mean(((m - np.mean(m)) - (r - np.mean(r))) ** 2)))

    if normalize and std_r > 0:
        return {
            "std_ref": 1.0,
            "std_mod": std_m / std_r,
            "corr": corr,
            "crmsd": crmsd / std_r,
            "bias": bias,
        }
    return {
        "std_ref": std_r,
        "std_mod": std_m,
        "corr": corr,
        "crmsd": crmsd,
        "bias": bias,
    }


def plot_taylor_diagram(
    reference: np.ndarray,
    models: Mapping[str, np.ndarray],
    *,
    normalize: bool = True,
    units: str = "mm/day",
    title: str = "Taylor Diagram",
    figsize: tuple[float, float] = (5.4, 4.8),
) -> tuple[plt.Figure, plt.Axes, dict[str, dict[str, float]]]:
    """Render a Taylor diagram on a polar axis, auto-expanding to semicircle if any R < 0."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))

    stats: dict[str, dict[str, float]] = {
        name: compute_taylor_stats(reference, arr, normalize=normalize)
        for name, arr in models.items()
    }
    has_negative = any(s["corr"] < 0 for s in stats.values())
    std_ref = next(iter(stats.values()))["std_ref"]
    max_std = max([std_ref] + [s["std_mod"] for s in stats.values()]) * 1.25

    fig = plt.figure(figsize=figsize, constrained_layout=True)
    ax = fig.add_subplot(111, projection="polar")
    ax.set_thetamin(0)
    ax.set_thetamax(180 if has_negative else 90)
    ax.set_rmax(max_std)

    corr_ticks = (
        [-0.95, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95, 0.99]
        if has_negative
        else [0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95, 0.99]
    )
    ax.set_thetagrids(
        [np.degrees(np.arccos(c)) for c in corr_ticks],
        labels=[f"{c:.2f}".rstrip("0").rstrip(".") if c != 0 else "0" for c in corr_ticks],
    )
    ax.grid(True, linestyle="--", alpha=0.45, color="#AAAAAA")

    # Reference standard deviation arc
    theta_arc = np.linspace(0, np.pi if has_negative else np.pi / 2, 200)
    ax.plot(theta_arc, np.full_like(theta_arc, std_ref), linestyle="--", color="#222222", linewidth=1.1)

    # Centered RMSD contours centered at (std_ref, 0)
    rs, ts = np.meshgrid(
        np.linspace(0, max_std, 120),
        np.linspace(0, np.pi if has_negative else np.pi / 2, 120),
    )
    crmsd_grid = np.sqrt(np.maximum(0.0, std_ref ** 2 + rs ** 2 - 2.0 * std_ref * rs * np.cos(ts)))
    levels = np.linspace(0.25 * std_ref, 1.5 * std_ref, 6)
    cs = ax.contour(ts, rs, crmsd_grid, levels=levels, colors="#009E73", linestyles=":", linewidths=0.9)
    ax.clabel(cs, inline=True, fontsize=7.5, fmt="%.2f")

    # Reference star
    ax.plot(0.0, std_ref, marker="*", markersize=11, color="#111111", linestyle="none", label="Reference", zorder=6)

    for idx, (name, s) in enumerate(stats.items()):
        theta = np.arccos(s["corr"])
        color = OKABE_ITO[idx % len(OKABE_ITO)]
        marker = MARKERS[idx % len(MARKERS)]
        ax.plot(
            theta,
            s["std_mod"],
            marker=marker,
            markersize=7.5,
            color=color,
            markeredgecolor="white",
            markeredgewidth=0.6,
            linestyle="none",
            label=f"{name} (Bias={s['bias']:+.2f})",
            zorder=5,
        )

    ylabel = "Normalized Standard Deviation" if normalize else f"Standard Deviation ({units})"
    ax.set_xlabel(ylabel, labelpad=20)
    ax.tick_params(axis="x", pad=6)
    ax.set_title(title, pad=18)
    ax.legend(loc="upper right", bbox_to_anchor=(1.32, 1.02), frameon=True, facecolor="white", framealpha=0.9)

    return fig, ax, stats
