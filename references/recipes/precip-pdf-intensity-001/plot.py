"""Parameterized log-intensity precipitation frequency & volume PDF recipe (precip-pdf-intensity-001).

Reproduces the dual-panel log-X PDF_frequency / PDF_volume layout and tick design
of Jiang et al. (2023, ESSD, Fig. 15, CC BY 4.0).
"""

from __future__ import annotations

from typing import Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np

DEFAULT_BIN_CENTERS = [0.1, 1.0, 5.0, 10.0, 20.0, 40.0, 80.0]
DEFAULT_BIN_EDGES = [0.1, 0.5, 2.5, 7.5, 15.0, 30.0, 60.0, np.inf]

DEFAULT_STYLES: dict[str, dict[str, object]] = {
    "ERA5L": {"color": "#0000FF", "linestyle": (0, (5, 4)), "linewidth": 1.8},
    "IMERG": {"color": "#E60000", "linestyle": "-", "linewidth": 1.8},
    "MSWEP V2": {"color": "#111111", "linestyle": (0, (5, 4)), "linewidth": 1.8},
    "AERA5": {"color": "#E60000", "linestyle": (0, (5, 4)), "linewidth": 1.8},
    "TPHiPr": {"color": "#0000FF", "linestyle": "-", "linewidth": 1.8},
    "OBS": {"color": "#111111", "linestyle": "-", "linewidth": 2.0},
}


def compute_intensity_pdfs(
    precip: np.ndarray,
    *,
    bin_edges: Sequence[float] = DEFAULT_BIN_EDGES,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Compute PDF_frequency (% of all days) and PDF_volume (% of total rain) per intensity bin."""
    arr = np.asarray(precip, dtype=float).ravel()
    arr = arr[np.isfinite(arr)]
    n_total = max(1, arr.size)
    total_vol = float(np.sum(arr[arr >= bin_edges[0]]))
    dry_frac = float(np.mean(arr < bin_edges[0]))

    edges = np.asarray(bin_edges, dtype=float)
    n_bins = edges.size - 1
    pdf_freq = np.zeros(n_bins, dtype=float)
    pdf_vol = np.zeros(n_bins, dtype=float)

    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (arr >= lo) & (arr < hi)
        pdf_freq[i] = 100.0 * float(np.sum(mask)) / n_total
        pdf_vol[i] = 100.0 * float(np.sum(arr[mask])) / max(total_vol, 1e-12)

    return pdf_freq, pdf_vol, dry_frac


def plot_precip_pdf_intensity(
    datasets: Mapping[str, np.ndarray],
    *,
    bin_centers: Sequence[float] = DEFAULT_BIN_CENTERS,
    bin_edges: Sequence[float] = DEFAULT_BIN_EDGES,
    styles: Mapping[str, Mapping[str, object]] | None = None,
    units: str = r"mm d$^{-1}$",
    figsize: tuple[float, float] = (4.6, 5.4),
) -> tuple[plt.Figure, np.ndarray, dict[str, dict[str, object]]]:
    """Render 2x1 PDF_frequency and PDF_volume curves on a shared log-intensity X-axis."""
    style_map = dict(DEFAULT_STYLES)
    if styles:
        style_map.update(styles)

    centers = np.asarray(bin_centers, dtype=float)
    fallback_colors = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#111111"]

    with plt.rc_context(
        {
            "font.family": "serif",
            "font.serif": ["DejaVu Serif", "Times New Roman"],
            "font.size": 9.0,
            "axes.linewidth": 0.9,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.top": True,
            "ytick.right": True,
            "axes.spines.top": True,
            "axes.spines.right": True,
            "axes.grid": False,
        }
    ):
        fig, axes = plt.subplots(2, 1, figsize=figsize, sharex=False, constrained_layout=True)
        ax_f, ax_v = axes
        summary: dict[str, dict[str, object]] = {}

        for idx, (name, raw_arr) in enumerate(datasets.items()):
            pdf_f, pdf_v, dry_frac = compute_intensity_pdfs(raw_arr, bin_edges=bin_edges)
            st = dict(
                style_map.get(
                    name,
                    {"color": fallback_colors[idx % len(fallback_colors)], "linestyle": "-", "linewidth": 1.6},
                )
            )
            ax_f.plot(centers, pdf_f, label=name, **st)
            ax_v.plot(centers, pdf_v, label=name, **st)
            summary[name] = {
                "dry_fraction": round(dry_frac, 4),
                "wet_day_freq_pct": round(float(np.sum(pdf_f)), 2),
                "volume_sum_pct": round(float(np.sum(pdf_v)), 2),
            }

        tick_labels = [f"{c:g}" for c in centers]
        for ax in axes:
            ax.set_xscale("log")
            ax.set_xlim(centers[0], centers[-1] * 1.15)
            ax.set_xticks(centers)
            ax.set_xticklabels(tick_labels)
            ax.tick_params(which="both", top=True, right=True, direction="in")

        ax_f.set_ylim(0, 25)
        ax_f.set_yticks([0, 5, 10, 15, 20, 25])
        ax_f.set_ylabel("PDF_frequency (%)")
        ax_f.set_title("(a) PDF_frequency", loc="left", fontsize=9.5, pad=4)
        ax_f.legend(loc="upper right", frameon=False, handlelength=2.4, fontsize=8.5)

        ax_v.set_ylim(0, 35)
        ax_v.set_yticks([0, 10, 20, 30])
        ax_v.set_ylabel("PDF_volume (%)")
        ax_v.set_xlabel(f"Precipitation intensity ({units})")
        ax_v.set_title("(b) PDF_volume", loc="left", fontsize=9.5, pad=4)

    return fig, axes, summary
