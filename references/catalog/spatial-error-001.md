---
id: spatial-error-001
title: Spatial precipitation bias and error distribution map
title_zh: 降水空间误差分布图

types:
  - spatial-error-map
  - spatial-map

purposes:
  - spatial-error-diagnosis
  - model-evaluation
  - product-comparison

domains:
  - hydrology
  - precipitation
  - remote-sensing
  - meteorology

data_structure:
  - gridded
  - multi-product

layout:
  - multi-panel
  - shared-axis
  - shared-colorbar

elements:
  - diverging-colorbar
  - basin-boundary
  - panel-labels
  - metric-annotation

capabilities:
  - spatial-gridded-rendering
  - symmetric-diverging-scaling
  - map-projection-handling
  - metric-calculation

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
  - 空间误差分布图
  - 偏差分布
  - 空间偏差
  - spatial error
  - bias map
  - diverging colorbar
  - BrBG

source:
  title: "HydroPlot Reference Pattern: Spatial Precipitation Error Distribution"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-003"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/spatial-error-001/preview.png
recipe: recipes/spatial-error-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Diagnosing where satellite or reanalysis precipitation products systematically overestimate (wet bias) or underestimate (dry bias) relative to a spatial reference field across complex terrain or climate zones.

## 2. Why This Visual Encoding
Human vision struggles to detect small signed differences between two side-by-side sequential maps. Plotting the difference field (`Product - Reference` or relative bias `%`) with a strictly zero-centered diverging colormap (`BrBG`) immediately separates dry bias (brown) from wet bias (blue-green).

## 3. Data-to-Visual Mapping
- **X / Y**: Longitude (°E) and Latitude (°N) with latitude-corrected aspect ratio.
- **Fill Color**: Signed bias (`mm/day` or `%`) mapped via `BrBG` with symmetric bounds `[-vabs, +vabs]` using `TwoSlopeNorm(vcenter=0.0)` and `extend='both'`.
- **Annotation**: Spatial mean bias and spatial RMSE in each panel corner.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `1x3` shared-axis layout, single bottom diverging colorbar with explicit `0` tick, muted basin boundary in charcoal (`#333333`).

## 5. Key Algorithms & Implementation Notes
- Computes symmetric limit `vabs` from the 98th percentile of `|bias|` across all panels so zero always maps to exact neutral white/off-white.
- Avoids red-green colormaps (`RdYlGn`) to preserve color-vision deficiency (CVD) accessibility.

## 6. Reusable Domain Experience
- Always state the sign convention explicitly on the colorbar label (e.g., `Bias: Product − Reference (mm/day)`).
- Never use asymmetric `vmin`/`vmax` without `TwoSlopeNorm(vcenter=0)`, otherwise zero shifts off-center and visually fabricates bias.

## 7. Failure Modes & Unsuitable Scenarios
- Relative bias (`%`) explodes in hyper-arid grid cells where reference precipitation approaches zero; use absolute bias (`mm/day`) or mask cells below a reference threshold.

## 8. Alternatives & Trade-offs
- Pair with `spatial-comparison-001` (raw climatology) and `error-boxplot-001` (distribution by elevation/climate zone).
