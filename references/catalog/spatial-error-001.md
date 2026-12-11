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
  title: "TPHiPr: a long-term (1979–2020) high-accuracy precipitation dataset (1/30°, daily) for the Third Pole region based on high-resolution atmospheric modeling and dense observations"
  authors: "Y. Jiang et al."
  journal: "Earth System Science Data"
  year: 2023
  doi: "10.5194/essd-15-621-2023"
  url: "https://doi.org/10.5194/essd-15-621-2023"
  figure_number: "Figure 6"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/spatial-error-001.png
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

> **Original Figure Audit (Jiang et al., 2023, ESSD, Fig. 6)**: Combines (a–e) annual precipitation climatology (`200–1800 mm`) with (f–i) relative difference maps (`(Product - TPHiPr) / TPHiPr`) using a strictly zero-centered diverging colorbar (`-80%` to `+80%`, ticks `-80, -40, 0, 40, 80`) over the Third Pole (`65°E–105°E`, `26°N–41°N`).
