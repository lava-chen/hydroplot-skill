---
id: spatial-metric-matrix-001
title: Multi-metric spatial relative performance matrix across paired products
title_zh: 多指标空间相对性能差异矩阵图

types:
  - spatial-error-map
  - spatial-map

purposes:
  - multi-metric-summary
  - spatial-error-diagnosis
  - product-comparison

domains:
  - hydrology
  - precipitation
  - remote-sensing
  - climate

data_structure:
  - gridded
  - multi-product
  - multivariate-matrix

layout:
  - multi-panel
  - matrix-grid
  - shared-axis

elements:
  - diverging-colorbar
  - panel-labels

capabilities:
  - spatial-gridded-rendering
  - symmetric-diverging-scaling
  - multi-panel-synchronization
  - multi-product-comparison

requirements:
  - regular-latlon-grid
  - valid-crs-metadata
  - consistent-units

limitations:
  - unsuitable-for-irregular-swath-without-regridding
  - requires-cartopy-for-exact-map-projections

libraries:
  - matplotlib
  - numpy

keywords:
  - 空间性能矩阵
  - 相对误差空间分布
  - SUPER v2
  - spatial metric matrix
  - CC RMSE ME difference map
  - row-shared diverging colorbar

source:
  title: "SUPER v2: A 3-Hourly Global Precipitation Dataset Optimized for Sparse Data Challenges"
  authors: "Zhang et al."
  journal: "Earth System Science Data (Preprint)"
  year: 2026
  doi: "10.5194/essd-2025-792"
  url: "https://doi.org/10.5194/essd-2025-792"
  figure_number: "Figure 5"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/spatial-metric-matrix-001.png
recipe: recipes/spatial-metric-matrix-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Diagnosing spatially where a merged precipitation product (`SUPER v2`) outperforms or underperforms four parent/benchmark products (`ERA5`, `IMERG`, `CMORPH`, `MSWEP`) across three metrics (`ΔCC`, `ΔRMSE`, `Δ|ME|`) simultaneously.

## 2. Why This Visual Encoding
A 3×4 matrix (rows = metrics, columns = pairwise product comparisons) with **one zero-centered diverging colorbar per row** compresses 12 spatial diagnostic maps into a single page while allowing immediate cross-metric spatial comparison.

## 3. Data-to-Visual Mapping
- **Columns (4 comparisons)**: `Merged − ERA5`, `Merged − IMERG`, `Merged − CMORPH`, `Merged − MSWEP`.
- **Rows (3 metrics, each with its own symmetric diverging scale)**:
  - Row 1: `ΔCC [-]` (`-0.3` to `+0.3`, blue = improvement)
  - Row 2: `ΔRMSE (mm d⁻¹)` (`-2` to `+2`, blue = lower RMSE / improvement)
  - Row 3: `Δ|ME| (mm d⁻¹)` (`-0.4` to `+0.4`, blue = lower absolute error / improvement)
- **Data-sparse mask**: Regions lacking dense independent gauge observations are shaded neutral gray.

## 4. Layout, Typography, Color & Hierarchy
- **Inferred from original CC BY 4.0 figure**: 3×4 compact grid (`wspace ~0.04, hspace ~0.08`), column headers along top row only, metric labels along left column only, one vertical diverging colorbar (`RdBu` / `RdBu_r` oriented so blue consistently means target dataset wins) at the right end of each row.
- **Project-authored reproduction**: Parameterized `plot_spatial_metric_matrix()` supporting per-row symmetric `TwoSlopeNorm(vcenter=0)` and polarity-aware colormap flipping so blue consistently denotes improvement across metrics with opposite polarities (`CC ↑` vs `RMSE ↓`).

## 5. Key Algorithms & Implementation Notes
- Flips `RdBu` vs `RdBu_r` per row according to `higher_is_better` so readers never get confused by inverted color semantics between `CC` and `RMSE`.

## 6. Reusable Domain Experience
- When displaying heterogeneous metrics in rows (`CC`, `RMSE`, `ME`), always use **row-specific colorbars** with strictly symmetric zero-centered bounds, and orient color polarity consistently (e.g., blue = proposed model better).

## 7. Failure Modes & Unsuitable Scenarios
- Using the same colormap orientation for `ΔCC` (positive = better) and `ΔRMSE` (negative = better) causes severe cognitive confusion.

## 8. Alternatives & Trade-offs
- Use `spatial-error-001` when diagnosing a single metric (e.g., precipitation bias) across fewer products.
