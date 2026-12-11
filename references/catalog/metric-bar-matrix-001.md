---
id: metric-bar-matrix-001
title: Six-metric continuous and categorical precipitation bar comparison with bootstrap CI
title_zh: 连续与分类六指标降水精度柱状对比图（含 Bootstrap 误差棒）

types:
  - bar-comparison

purposes:
  - multi-metric-summary
  - model-evaluation
  - product-comparison

domains:
  - hydrology
  - precipitation
  - remote-sensing
  - meteorology

data_structure:
  - multivariate-matrix
  - multi-product

layout:
  - multi-panel
  - matrix-grid

elements:
  - metric-annotation
  - panel-labels
  - zero-reference-line

capabilities:
  - multi-product-comparison
  - metric-calculation
  - multi-panel-synchronization

requirements:
  - numeric-metric-matrix
  - consistent-units

limitations:
  - unsuitable-for-unnormalized-cross-metric-colors

libraries:
  - matplotlib
  - numpy

keywords:
  - 六指标对比
  - 柱状对比图
  - 连续与分类指标
  - Bootstrap 误差棒
  - CC RB RMSE POD FAR CSI
  - multi-metric bar chart

source:
  title: "A multidimensional daily precipitation dataset (1998-2024) over the Third Pole with uncertainty estimates and precipitation phase information"
  authors: "Lyu et al."
  journal: "Earth System Science Data (Preprint)"
  year: 2026
  doi: "10.5194/essd-2026-377"
  url: "https://doi.org/10.5194/essd-2026-377"
  figure_number: "Figure 5"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/metric-bar-matrix-001.png
recipe: recipes/metric-bar-matrix-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Simultaneously comparing multiple precipitation products (`CRISP`, `IMERG`, `GSMaP`, `ERA5`, `TPHiPr`) across both **continuous error metrics** (`CC`, `RB (%)`, `RMSE`) and **categorical rain/no-rain detection metrics** (`POD`, `FAR`, `CSI`) with bootstrap uncertainty bars.

## 2. Why This Visual Encoding
A 2×3 panel matrix separates continuous metrics (top row) from categorical detection metrics (bottom row), letting each metric use its natural physical scale and units while preserving product identity via a single unified bottom color legend.

## 3. Data-to-Visual Mapping
- **Top row `(a)–(c)`**: `CC` (`0.5–0.8`), `RB (%)` (`-15` to `15`, with explicit `0` horizontal line), `RMSE (mm)` (`7–13`).
- **Bottom row `(d)–(f)`**: `POD` (`0.80–1.00`), `FAR` (`0.1–0.55`), `CSI` (`0.45–0.75`).
- **Bars + Error bars**: Distinct product colors with thin black bar borders and bootstrap CI whiskers (10,000 resamples in the original paper).

## 4. Layout, Typography, Color & Hierarchy
- **Inferred from original CC BY 4.0 figure**: 2×3 grid with subtle dotted gridlines, closed 4-sided spines, no redundant x-tick labels under bars, and a single 5-column horizontal legend centered below row 2.
- **Project-authored reproduction**: Parameterized `plot_metric_bar_matrix()` supporting arbitrary product lists, custom metric specs, explicit zero lines for signed bias metrics, and optional CVD-safe palette override.

## 5. Key Algorithms & Implementation Notes
- Explicitly draws a solid `y = 0` baseline whenever a metric spans negative and positive values (such as `RB (%)`).

## 6. Reusable Domain Experience
- Always include uncertainty bars (e.g., bootstrap CI across days or stations) when reporting aggregate metrics so readers can tell whether small differences between products are statistically meaningful.

## 7. Failure Modes & Unsuitable Scenarios
- Truncated y-axes (`CC` starting at `0.5`) improve visual separation across close products, but must always be clearly legible and never used to exaggerate negligible noise without error bars.

## 8. Alternatives & Trade-offs
- Use `error-boxplot-002` when full spatial/station distributions (medians + IQRs) matter more than basin-mean bootstrap summaries.
