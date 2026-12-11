---
id: spatial-comparison-001
title: Multi-source precipitation spatial pattern comparison
title_zh: 多源降水产品空间分布对比图

types:
  - spatial-map

purposes:
  - product-comparison
  - spatial-pattern-analysis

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
  - small-multiples

elements:
  - sequential-colorbar
  - basin-boundary
  - panel-labels

capabilities:
  - spatial-gridded-rendering
  - multi-product-comparison
  - map-projection-handling
  - multi-panel-synchronization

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
  - 空间分布图
  - 多源降水空间对比
  - 格点降水
  - spatial comparison
  - gridded precipitation
  - climatology map

source:
  title: "An upgraded high-precision gridded precipitation dataset for the Chinese mainland considering spatial autocorrelation and covariates"
  authors: "J. Hu et al."
  journal: "Earth System Science Data"
  year: 2025
  doi: "10.5194/essd-17-3987-2025"
  url: "https://doi.org/10.5194/essd-17-3987-2025"
  figure_number: "Figure 4"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/spatial-comparison-001.png
recipe: recipes/spatial-comparison-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Comparing the spatial climatology or seasonal mean precipitation fields across a reference dataset (e.g., gauge-interpolated grid) and multiple satellite/reanalysis products over a river basin or region.

## 2. Why This Visual Encoding
Small-multiples gridded maps sharing one common sequential color scale allow immediate visual detection of orographic enhancement, rain shadows, and coastal gradients across products.

## 3. Data-to-Visual Mapping
- **X / Y**: Longitude (°E) and Latitude (°N), aspect-corrected by `1 / cos(radians(mean_lat))`.
- **Fill Color**: Mean precipitation intensity (mm/yr or mm/day) mapped through a perceptually uniform sequential colormap (`YlGnBu`) with `extend='max'`.
- **Overlay**: Optional basin boundary polyline and spatial mean summary annotation.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `1x4` or `2x2` grid with `constrained_layout=True`, single horizontal shared colorbar at bottom, degree-formatted ticks (`°E`, `°N`), and masked out-of-basin areas rendered in neutral light gray.

## 5. Key Algorithms & Implementation Notes
- Enforces identical `(vmin, vmax)` across all panels (computed from the 98th percentile across all products unless explicitly supplied) so visual differences reflect real magnitude differences.
- Uses `pcolormesh(..., shading='auto')` to avoid contour smoothing artifacts on coarse grids.

## 6. Reusable Domain Experience
- Always correct geographic aspect ratio even when Cartopy is not installed (`ax.set_aspect(1.0 / np.cos(np.deg2rad(mean_lat)))`).
- Annotate area-weighted spatial mean (weighted by `cos(lat)`) in each panel corner.

## 7. Failure Modes & Unsuitable Scenarios
- Unsuitable for comparing subtle differences between closely matching products—pair with `spatial-error-001` to expose signed bias.
- Do not use `jet` or `rainbow` colormaps.

## 8. Alternatives & Trade-offs
- Use `spatial-error-001` when the primary goal is diagnosing spatial overestimation/underestimation relative to a reference.

> **Original Figure Audit (Hu et al., 2025, ESSD, Fig. 4)**: 3x2 multi-panel annual precipitation map (2001–2020) comparing CHM_PRE V2, CHM_PRE V1, GSMaP, IMERG, PERSIANN-CDR, and GLDAS over China with a shared horizontal sequential blue colorbar (`0` to `2000 mm`, step `400`, `extend='max'`), `10°` lat/lon dashed graticules, and South China Sea inset boxes.
