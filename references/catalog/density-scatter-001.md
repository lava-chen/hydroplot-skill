---
id: density-scatter-001
title: Multi-product precipitation evaluation density scatter
title_zh: 多源降水产品精度验证密度散点图

types:
  - scatter
  - density-scatter

purposes:
  - model-evaluation
  - product-comparison

domains:
  - hydrology
  - precipitation
  - remote-sensing

data_structure:
  - paired-observations
  - station
  - gridded
  - multi-product

layout:
  - multi-panel
  - shared-axis
  - shared-colorbar

elements:
  - density-colorbar
  - one-to-one-line
  - regression-line
  - metric-annotation
  - panel-labels

capabilities:
  - kernel-density-estimation
  - hexbin-aggregation
  - paired-data-validation
  - regression-overlay
  - metric-calculation
  - multi-product-comparison

requirements:
  - paired-numeric-observations
  - consistent-units

limitations:
  - unsuitable-for-unpaired-data
  - unsuitable-for-small-sample-kde

libraries:
  - matplotlib
  - numpy
  - scipy

keywords:
  - 降水精度验证
  - 密度散点图
  - 多源降水产品
  - precipitation validation
  - density scatter
  - KDE scatter
  - KGE RMSE CC

source:
  title: "HydroPlot Reference Pattern: Multi-product Precipitation Density Scatter"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-001"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/density-scatter-001/preview.png
recipe: recipes/density-scatter-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Evaluating multiple satellite/reanalysis precipitation products (e.g., IMERG, ERA5-Land, CHIRPS, CMORPH) against paired rain-gauge observations to diagnose systematic bias, scatter dispersion, and high-intensity underestimation.

## 2. Why This Visual Encoding
Daily or sub-daily gauge–satellite datasets contain thousands to millions of paired points. Standard scatter plots suffer from severe overplotting near low rainfall intensities, hiding where the bulk of the distribution sits. Encoding point density via Gaussian KDE or hexbinning reveals both the high-density core and upper-tail outliers simultaneously.

## 3. Data-to-Visual Mapping
- **X-axis**: Gauge-observed precipitation (mm/day).
- **Y-axis**: Product-estimated precipitation (mm/day), forced to identical limits as X.
- **Color**: Normalized local point density (`viridis`), sorted so high-density points draw on top.
- **Overlays**: Dashed 1:1 identity line (`y = x`), solid OLS regression line, and an upper-left metric box (`N`, `CC`, `RMSE`, `Bias`, `KGE'09`).

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `2x2` or `1xN` shared-axis grid with `constrained_layout=True`, `aspect='equal'`, single shared density colorbar, bold `(a)`, `(b)`, ... panel labels, and `hydroplot.mplstyle` typography.

## 5. Key Algorithms & Implementation Notes
- Pairwise finite mask (`np.isfinite(obs) & np.isfinite(pred)`) applied before computing all metrics and density.
- Uses `scipy.stats.gaussian_kde` for `N <= 8000` (with automatic fallback to 2D histogram density or `hexbin` for very large `N` or singular covariance).
- Exact KGE'09 formula: $1 - \sqrt{(r-1)^2 + (\sigma_p/\sigma_o - 1)^2 + (\mu_p/\mu_o - 1)^2}$.

## 6. Reusable Domain Experience
- Always sort scatter points by ascending density before calling `ax.scatter` so dense cores are not buried beneath sparse tails.
- Report wet-day threshold if dry days are excluded; never silently drop zeros without stating so.

## 7. Failure Modes & Unsuitable Scenarios
- Unsuitable for unpaired datasets or `N < 30` (KDE bandwidth becomes noisy; use plain scatter).
- Do not allow independent axis limits across product panels, which visually hides bias differences.

## 8. Alternatives & Trade-offs
- Use `taylor-diagram-001` when summarizing >6 products in a single compact panel (at the cost of hiding bias).
- Use `precip-cdf-quantile-001` when evaluating marginal tail distributions without requiring exact day-to-day pairing.
