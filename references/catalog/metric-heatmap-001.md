---
id: metric-heatmap-001
title: Multi-metric evaluation matrix heatmap across basins and products
title_zh: 多指标多产品评价矩阵热力图

types:
  - heatmap

purposes:
  - multi-metric-summary
  - model-evaluation
  - product-comparison

domains:
  - hydrology
  - precipitation
  - meteorology
  - geoscience

data_structure:
  - multivariate-matrix
  - multi-product

layout:
  - single-panel
  - matrix-grid

elements:
  - sequential-colorbar
  - diverging-colorbar
  - significance-marker
  - metric-annotation

capabilities:
  - matrix-annotation
  - significance-testing-overlay
  - multi-product-comparison
  - symmetric-diverging-scaling

requirements:
  - numeric-metric-matrix
  - consistent-units

limitations:
  - unsuitable-for-unnormalized-cross-metric-colors

libraries:
  - matplotlib
  - numpy

keywords:
  - 多指标热力图
  - 矩阵热力图
  - 精度汇总
  - 显著性标记
  - metric heatmap
  - evaluation matrix
  - KGE NSE POD CSI

source:
  title: "HydroPlot Reference Pattern: Multi-Metric Evaluation Heatmap"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-006"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/metric-heatmap-001/preview.png
recipe: recipes/metric-heatmap-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Summarizing evaluation metrics across multiple products (rows) and multiple basins, seasons, or metrics (columns) in a single compact table-like graphic with optional statistical significance markers.

## 2. Why This Visual Encoding
Tables of 40–100 numbers make cross-basin and cross-product patterns hard to spot. Color-encoding normalized performance while printing exact numeric values inside each cell combines visual pattern recognition with exact quantitative precision.

## 3. Data-to-Visual Mapping
- **Rows**: Products or models.
- **Columns**: Basins, climate zones, seasons, or normalized metrics.
- **Cell Fill**: Metric value mapped to a sequential (`YlGnBu`) or zero-centered diverging (`BrBG` / `RdBu_r`) colormap.
- **Cell Text**: Formatted value (`0.84`) + optional significance marker (`*`, `**`) or best-in-column bold highlight, with automatic contrast-aware text color (white on dark cells, dark gray on light cells).

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: Clean white cell borders (`linewidth=1.5`), rotated column labels only when needed, single right-side colorbar with explicit metric name & units.

## 5. Key Algorithms & Implementation Notes
- Computes relative luminance of each cell's RGBA color (`0.299 R + 0.587 G + 0.114 B`) to switch cell text between white and `#1A1A1A` automatically.
- Supports column-wise normalization (`normalize_by="column"`) when columns represent heterogeneous metrics (e.g., `KGE`, `RMSE`, `CSI`), while always printing the true unnormalized values in the cells.

## 6. Reusable Domain Experience
- Never map heterogeneous metrics with different units (`RMSE` in mm/day vs `CC` in [-1, 1]) onto a single unnormalized color scale.
- Clearly note whether higher or lower values are better (e.g., `RMSE ↓`, `KGE ↑`).

## 7. Failure Modes & Unsuitable Scenarios
- Unsuitable for comparing distributions or variance across stations (cell values hide spread; pair with `error-boxplot-001`).

## 8. Alternatives & Trade-offs
- Use `ablation-comparison-001` when emphasizing incremental deltas relative to a single baseline model.
