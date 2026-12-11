---
id: error-boxplot-001
title: Grouped precipitation error distribution boxplot and violin plot
title_zh: 分组误差分布箱线与小提琴图

types:
  - boxplot
  - violin-plot

purposes:
  - error-distribution-analysis
  - product-comparison
  - regime-comparison

domains:
  - hydrology
  - precipitation
  - remote-sensing
  - climate

data_structure:
  - categorical-grouped
  - multi-product
  - station

layout:
  - single-panel
  - multi-panel

elements:
  - zero-reference-line
  - panel-labels
  - metric-annotation

capabilities:
  - grouped-distribution-comparison
  - multi-product-comparison
  - metric-calculation

requirements:
  - grouped-numeric-samples
  - consistent-units

limitations:
  - unsuitable-for-multimodal-without-violin-or-points

libraries:
  - matplotlib
  - numpy

keywords:
  - 误差分布
  - 箱线图
  - 小提琴图
  - 分区域误差
  - error boxplot
  - violin plot
  - station bias distribution

source:
  title: "TPHiPr: a long-term (1979–2020) high-accuracy precipitation dataset (1/30°, daily) for the Third Pole region based on high-resolution atmospheric modeling and dense observations"
  authors: "Y. Jiang et al."
  journal: "Earth System Science Data"
  year: 2023
  doi: "10.5194/essd-15-621-2023"
  url: "https://doi.org/10.5194/essd-15-621-2023"
  figure_number: "Figure 4"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/error-boxplot-001.png
recipe: recipes/error-boxplot-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Comparing the distribution of station-level or event-level precipitation errors (Bias, RMSE, or KGE) across multiple products stratified by climate zone, elevation band, or season.

## 2. Why This Visual Encoding
Mean metrics hide spatial heterogeneity and bimodal error behavior across complex terrain. Overlaying a muted violin density envelope with an inner IQR boxplot, median line, and mean diamond reveals skew, spread, and outliers simultaneously.

## 3. Data-to-Visual Mapping
- **X-axis**: Regime / elevation / season group, with side-by-side product offsets.
- **Y-axis**: Error metric (e.g., `Station Bias (mm/day)` or `KGE`), with a prominent dashed horizontal reference line at `y = 0` (for bias) or `y = 1` (for KGE).
- **Color**: Product identity using Okabe-Ito colorblind-safe palette.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: Clean white-filled or soft-alpha boxes with crisp median bar, optional half-violin background, top-center shared legend, and annotated sample size (`n=...`) per group.

## 5. Key Algorithms & Implementation Notes
- Drops NaNs per group/product and returns a full summary table (`n`, `median`, `mean`, `iqr`, `p05`, `p95`).
- Uses `whis=(5, 95)` or standard `1.5*IQR` (explicitly documented in the figure caption/legend).

## 6. Reusable Domain Experience
- Always plot the zero-error reference line (`axhline(0)`) for bias/residual boxplots so systematic over-/under-estimation is immediately legible.
- Always state what the whiskers represent (1.5×IQR vs. 5th–95th percentile).

## 7. Failure Modes & Unsuitable Scenarios
- Plain boxplots without violin or jittered points hide bimodal distributions (e.g., coastal vs. inland stations mixed in one group).

## 8. Alternatives & Trade-offs
- Use `spatial-error-001` when geographic location of errors matters more than statistical distribution by group.

> **Original Figure Audit (Jiang et al., 2023, ESSD, Fig. 4)**: 1x3 station-level error boxplots across 966 independent gauges comparing ERA5_CNN vs. TPHiPr on (a) `Rbias (%)` (`-70` to `140`), (b) `RMSE (mm d^-1)` (`0` to `25`), and (c) `CC` (`0` to `1.0`), using crisp blue boxes, red median bars, and dashed black whiskers.
