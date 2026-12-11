# HydroPlot Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[中文文档 (README.zh-CN.md)](README.zh-CN.md) | [Reference Index](references/INDEX.md) | [Evaluation Framework](evals/README.md) | [Contributing](CONTRIBUTING.md)

**HydroPlot Skill** is an open-source, harness-agnostic **Agent Skill** for scientific visualization in **hydrology, meteorology, remote sensing, and geoscience**.

Rather than a plotting wrapper library or a static gallery of prompts, HydroPlot Skill is a **searchable, executable, verifiable, and evolvable knowledge system** built around plain Git-friendly files, zero-dependency Python tooling, and SQLite FTS5.

---

## Real Closed-Loop Output (Verified Locally)

The repository ships with **15 verified scientific plotting knowledge units** (12 synthetic hydrological reference patterns + 3 CC BY 4.0 *Earth System Science Data* literature figures with original crops and parameterized reproductions) and a complete end-to-end example ([`examples/multi_product_precip_evaluation/`](examples/multi_product_precip_evaluation/)) that runs capability-aware retrieval, composes `density-scatter-001` and `taylor-diagram-001` on paired gauge/satellite data with missing values, exports 300 DPI figures, and verifies them with `scripts/check_figure.py`.

| Multi-Product Density Scatter (`density-scatter-001`) | Normalized Taylor Diagram (`taylor-diagram-001`) |
|---|---|
| ![Density Scatter](references/recipes/density-scatter-001/preview.png) | ![Taylor Diagram](references/recipes/taylor-diagram-001/preview.png) |

| Extreme Storm Composite (`extreme-precip-001`) | Catchment Elevation & Gauge Network (`basin-stations-001`) |
|---|---|
| ![Extreme Precipitation](references/recipes/extreme-precip-001/preview.png) | ![Basin Stations](references/recipes/basin-stations-001/preview.png) |

See all 15 catalog entries and 9 domain guides in [`references/INDEX.md`](references/INDEX.md).

---

## Design Principles

Grounded in the [Agent Skills specification](https://agentskills.io), **SkillsBench** (`arXiv:2602.12670`), **ChartMimic** (`arXiv:2406.09961`), and **MatPlotAgent** (`arXiv:2402.11453`):

1. **Progressive Disclosure**: Compact YAML frontmatter (`L0`) -> focused `SKILL.md` procedure (`L1`) -> on-demand retrieval of only top-K catalog entries, recipes, and guides (`L2`–`L3`).
2. **Ultra-Lightweight Core**: All core scripts (`search.py`, `validate.py`, `build_index.py`, `add.py`, `check_figure.py`) run on **Python 3.10+ standard library alone** (zero mandatory third-party dependencies). Plotting libraries (`matplotlib`, `numpy`, `scipy`) are only needed when executing recipes.
3. **Capability-Aware Retrieval**: Matches not only bilingual keywords/synonyms (SQLite FTS5/BM25 with pure-Python fallback), but also scientific purpose, data structure compatibility, required capabilities, and explicit limitation conflicts.
4. **Executable Recipes over Freehand Guessing**: Parameterized Python functions with exact hydrological metric formulas, NaN handling, CVD-safe palettes, and verified 300 DPI previews.
5. **Two-Stage Evidence-Based Verification**: Separates automated technical checks (`scripts/check_figure.py`) from mandatory direct visual and scientific inspection.

---

## Installation & Usage

### Install as an Agent Skill (Harness-Agnostic)

Clone or symlink this repository into your agent's skills directory (compatible with any Agent Skills–compliant harness):

```bash
git clone https://github.com/lava-chen/hydroplot-skill.git
# Example: place or symlink into your agent's skills/ directory
ln -s /path/to/hydroplot-skill ~/.agents/skills/hydroplot-skill
```

### Run Core Tools Directly (Zero External Dependencies)

```bash
# 1. Capability-aware retrieval (EN or ZH)
python3 scripts/search.py \
  --query "多源降水产品精度验证" \
  --purpose model-evaluation \
  --data paired-observations \
  --capability kernel-density-estimation \
  --top-k 5 \
  --format json

# 2. Validate catalog schema, taxonomy, paths, licenses, and SKILL.md
python3 scripts/validate.py

# 3. Rebuild deterministic references/INDEX.md
python3 scripts/build_index.py

# 4. Run automated technical checks on any rendered figure
python3 scripts/check_figure.py references/recipes/density-scatter-001/preview.png
```

### Optional Plotting Dependencies

```bash
pip install -e ".[core,plotting]"
```

---

## Measured Retrieval Evaluation Results

Run deterministically via `python3 evals/runners/run_retrieval_eval.py` against the 15-unit catalog on the held-out test split (`evals/retrieval/test_queries.json`, `K=3`):

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.621 | 0.424 | 0.818 | 0.731 | 0.900 | 0.030 | 1.000 |
| `bm25` | 0.697 | 0.530 | 0.849 | 0.768 | 0.909 | 0.000 | 1.000 |
| `bm25_struct` | 0.773 | 0.455 | 0.909 | 0.848 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.727 | 0.455 | 0.909 | 0.819 | 1.000 | 0.091 | 1.000 |
| `capability_aware` | **0.803** | **0.485** | **0.955** | **0.886** | **1.000** | 0.030 | **1.000** |

Raw outputs are stored in [`evals/results/retrieval_benchmark.json`](evals/results/retrieval_benchmark.json) and [`evals/results/retrieval_summary.md`](evals/results/retrieval_summary.md).

---

## Known Limitations & Roadmap

- **Synthetic Starter Catalog**: The initial 12 verified recipes use MIT-licensed project-authored synthetic benchmarks so the public repository is 100% redistributable. Real open-access (CC-BY) and link-only literature references (e.g., from Zotero libraries) can be added incrementally via `scripts/add.py` without modifying `SKILL.md` or `search.py`.
- **End-to-End LLM Ablation (`S00`–`S05`)**: The full task suite, scientific hard-gate rubric, and dry-run manifest (`evals/results/plotting_eval_manifest.json`) are implemented and verified, while live multi-model `S00`–`S05` runs require external LLM API credentials and are not yet executed.
- **Cartopy Fallback**: Spatial recipes default to latitude-corrected `pcolormesh` (`aspect = 1 / cos(mean_lat)`) to keep dependencies minimal; continental-scale maps should enable Cartopy equal-area projections.

---

## License

- Original code, scripts, styles, guides, and synthetic recipes: **MIT License** ([`LICENSE`](LICENSE)).
- Third-party figures and external publications referenced in `references/catalog/` retain their respective licenses as recorded in `source.license`.
