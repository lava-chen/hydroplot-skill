"""End-to-end HydroPlot Skill workflow example: Multi-product Precipitation Evaluation.

Demonstrates the complete closed loop:
1. Programmatic capability-aware retrieval (`scripts/search.py`)
2. Composing two verified recipes (`density-scatter-001` + `taylor-diagram-001`)
   on the exact same paired station dataset (including realistic NaNs and dry days)
3. Rendering 300 DPI publication figures
4. Running automated technical verification (`scripts/check_figure.py`)
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent / "output"
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from check_figure import check_figure
from search import search_catalog


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Capability-aware retrieval
    search_res = search_catalog(
        query="多源降水产品精度验证 密度散点图 泰勒图",
        purposes=["model-evaluation", "product-comparison"],
        data_structures=["paired-observations"],
        capabilities=["paired-data-validation", "metric-calculation"],
        top_k=3,
    )
    print("Top retrieved references:", [r["id"] for r in search_res["results"]])

    # Step 2: Synthetic paired station benchmark dataset with realistic NaNs
    rng = np.random.default_rng(2026)
    n = 1500
    obs = np.where(rng.random(n) < 0.55, 0.0, rng.gamma(1.2, 9.0, n))
    obs[rng.choice(n, size=40, replace=False)] = np.nan  # 2.7% missing gauge days

    products = {
        "IMERG-Final": np.clip(obs * 0.95 + rng.normal(0.0, 2.5, n), 0.0, None),
        "ERA5-Land": np.clip(obs * 0.88 + 0.8 + rng.normal(0.0, 3.2, n), 0.0, None),
        "CHIRPS": np.clip(obs * 0.91 + rng.normal(0.0, 3.8, n), 0.0, None),
        "Fused-Product": np.clip(obs * 0.98 + rng.normal(0.0, 1.8, n), 0.0, None),
    }

    # Step 3: Compose extreme-scatter-001 (Ma et al., 2020 ESSD) + taylor-diagram-001 (Lyu et al., 2026 ESSD Preprint)
    sc_mod = _load_module(REPO_ROOT / "references/recipes/extreme-scatter-001/plot.py", "sc_plot")
    td_mod = _load_module(REPO_ROOT / "references/recipes/taylor-diagram-001/plot.py", "td_plot")

    fig1, _, sc_metrics = sc_mod.plot_extreme_storm_scatter(
        obs,
        {k: products[k] for k in ["IMERG-Final", "ERA5-Land", "Fused-Product"]},
        event_label="Benchmark Evaluation",
        axis_limit=40.0,
        tick_step=10.0,
        units="mm/day",
    )
    fig1_path = OUT_DIR / "fig1_scatter_validation.png"
    fig1.savefig(fig1_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig1)

    fig2, _, td_metrics = td_mod.plot_taylor_diagram(
        obs, products, normalize=True, title="Multi-Product Precipitation Skill (Taylor Diagram)"
    )
    fig2_path = OUT_DIR / "fig2_taylor_diagram.png"
    fig2.savefig(fig2_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig2)

    # Step 4: Automated technical verification
    rep1 = check_figure(fig1_path)
    rep2 = check_figure(fig2_path)
    summary = {
        "cited_catalog_ids": ["extreme-scatter-001", "taylor-diagram-001"],
        "scatter_metrics": sc_metrics,
        "taylor_metrics": td_metrics,
        "automated_checks": {
            fig1_path.name: rep1["automated_pass"],
            fig2_path.name: rep2["automated_pass"],
        },
    }
    (OUT_DIR / "verification_report.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved figures and verification report to {OUT_DIR}")


if __name__ == "__main__":
    main()
