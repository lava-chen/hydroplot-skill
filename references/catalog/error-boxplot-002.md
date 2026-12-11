---
id: error-boxplot-002
title: Multi-metric horizontal boxplot matrix across datasets and subregions
title_zh: 多数据集与分区域多指标水平箱线图矩阵

types:
  - boxplot

purposes:
  - model-evaluation
  - product-comparison
  - error-distribution-analysis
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
  - multi-panel
  - shared-axis
  - matrix-grid

elements:
  - panel-labels
  - metric-annotation

capabilities:
  - grouped-distribution-comparison
  - multi-product-comparison
  - multi-panel-synchronization

requirements:
  - grouped-numeric-samples
  - consistent-units

limitations:
  - unsuitable-for-multimodal-without-violin-or-points

libraries:
  - matplotlib
  - numpy

keywords:
  - 水平箱线图
  - 多指标多区域对比
  - CHM_PRE V2
  - horizontal boxplot matrix
  - KGE RSD MAE
  - regional accuracy comparison

source:
  title: "An upgraded high-precision gridded precipitation dataset for the Chinese mainland considering spatial autocorrelation and covariates"
  authors: "J. Hu et al."
  journal: "Earth System Science Data"
  year: 2025
  doi: "10.5194/essd-17-3987-2025"
  url: "https://doi.org/10.5194/essd-17-3987-2025"
  figure_number: "Figure 6"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/error-boxplot-002.png
recipe: recipes/error-boxplot-002/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Comparing multiple gridded precipitation datasets overall (top row: 6 products) and performing a focused head-to-head comparison between an upgraded dataset (`CHM_PRE V2`) and its predecessor (`CHM_PRE V1`) across 7 climate subregions (bottom row) on three complementary metrics: Absolute Error (`mm/d`), `KGE`, and Relative Standard Deviation (`RSD`).

## 2. Why This Visual Encoding
Horizontal boxplots make long dataset and subregion labels effortlessly readable without rotated text. Stacking an overall 6-product row above a paired 2-product regional row in a 2×3 matrix lets readers scan both broad benchmark ranking and regional upgrade gains in one compact view.

## 3. Data-to-Visual Mapping
- **Columns (3 metrics)**:
  - Col 1: `Absolute error (mm/d)` (ideal = `0`)
  - Col 2: `KGE` (ideal = `1.0`)
  - Col 3: `RSD` (ideal = `1.0`)
- **Top row `(a)–(c)`**: Y-axis lists 6 datasets (`CHM_PRE V2`, `CHM_PRE V1`, `GSMaP`, `IMERG`, `PERSIANN-CDR`, `GLDAS`), each filled with a distinct pastel Set3/ColorBrewer color.
- **Bottom row `(d)–(f)`**: Y-axis lists 7 climate regions (`NWC`, `IM`, `NC`, `SCC`, `NEC`, `SWC`, `QT`), each showing paired horizontal boxes for V2 (`#8DD3C7` mint green) above V1 (`#FFFFB3` pale yellow).

## 4. Layout, Typography, Color & Hierarchy
- **Inferred from original CC BY 4.0 figure**:
  - 2×3 grid with shared Y-axes within each row (`sharey='row'`), full 4-sided black spines (`linewidth ~0.8`), inward-pointing ticks (`direction='in'`), serif typography (`Times New Roman` / `DejaVu Serif`), no fliers (`showfliers=False`), and black box/whisker outlines.
  - Observed X-axis ticks: `(a)` `0.0, 2.5, 5.0, 7.5`; `(b)` `0.0, 0.5, 1.0`; `(c)` `0.5, 1.0`; `(d)` `0, 2, 4`; `(e)` `-0.5, 0.0, 0.5, 1.0`; `(f)` `0.5, 1.0`.
  - Centered shared bottom label `Scores`.
- **Project-authored reproduction**: Parameterized `plot_horizontal_boxplot_matrix()` accepting arbitrary datasets, regions, and metric columns while reproducing the exact 2×3 structural layout, inward ticks, and paired pastel palette.

## 5. Key Algorithms & Implementation Notes
- Uses `ax.boxplot(..., vert=False, patch_artist=True, showfliers=False)` with explicit Y offsets (`+0.18` / `-0.18`) in the bottom row for clean paired boxes.
- Drops NaNs per series and returns median/IQR summaries for all datasets and regions.

## 6. Reusable Domain Experience
- Putting the upgraded product (`V2`) consistently at the top of both rows and keeping its color (`#8DD3C7`) identical across top and bottom rows creates strong visual continuity without repeating a legend.

## 7. Failure Modes & Unsuitable Scenarios
- Hiding fliers (`showfliers=False`) keeps extreme-error panels readable, but requires reporting whisker definitions (e.g., `1.5×IQR`) in the caption.

## 8. Alternatives & Trade-offs
- Use `error-boxplot-001` when vertical violin+boxplot overlays are needed to inspect multimodality.
