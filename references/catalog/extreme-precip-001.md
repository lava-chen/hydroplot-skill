---
id: extreme-precip-001
title: Extreme precipitation storm event multi-panel spatiotemporal composite
title_zh: 极端降水事件时空演化多面板图

types:
  - multi-panel-composite
  - spatial-map
  - time-series

purposes:
  - extreme-event-analysis
  - spatial-pattern-analysis
  - temporal-dynamics

domains:
  - hydrology
  - precipitation
  - meteorology
  - flood-analysis

data_structure:
  - extreme-event-slice
  - gridded
  - time-series-1d
  - multi-product

layout:
  - multi-panel
  - split-panel
  - shared-colorbar

elements:
  - sequential-colorbar
  - threshold-line
  - basin-boundary
  - station-markers
  - panel-labels
  - metric-annotation

capabilities:
  - extreme-threshold-detection
  - spatial-gridded-rendering
  - multi-panel-synchronization
  - time-series-alignment

requirements:
  - regular-latlon-grid
  - datetime-index
  - consistent-units

limitations:
  - requires-cartopy-for-exact-map-projections
  - unsuitable-for-irregular-swath-without-regridding

libraries:
  - matplotlib
  - numpy

keywords:
  - 极端降水事件
  - 暴雨过程
  - 多面板图
  - extreme precipitation
  - storm event
  - heavy rainfall
  - Rx1day

source:
  title: "A new daily gridded precipitation dataset for the Chinese mainland based on gauge observations"
  authors: "J. Han, C. Miao et al."
  journal: "Earth System Science Data"
  year: 2023
  doi: "10.5194/essd-15-3147-2023"
  url: "https://doi.org/10.5194/essd-15-3147-2023"
  figure_number: "Figure 12"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/extreme-precip-001.png
recipe: recipes/extreme-precip-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Diagnosing how well precipitation products capture an extreme storm event (e.g., typhoon or Mei-yu rainstorm) in both **spatial storm-core accumulation** and **sub-daily/daily peak timing**.

## 2. Why This Visual Encoding
Extreme rainfall errors frequently decouple in space and time (e.g., correct storm total but displaced core, or correct location but damped hourly peak). Combining spatial storm-total maps (top row) with a synchronized storm hyetograph and extreme threshold line (bottom panel) exposes both error modes in one figure.

## 3. Data-to-Visual Mapping
- **Top panels `(a), (b)`**: Total event precipitation (mm) for Reference vs. Product using discrete meteorological bins (`[0, 10, 25, 50, 100, 150, 250] mm`) via `BoundaryNorm` and `extend='max'`, plus peak-station star marker.
- **Bottom panel `(c)`**: Hourly or daily basin-mean hyetograph comparing Reference bars and Product line(s), with a dashed extreme-warning threshold line (e.g., `50 mm/day` or 95th percentile).

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `GridSpec(2, 2, height_ratios=[1.25, 1.0])` where top panels share a discrete `YlGnBu` colorbar and bottom panel spans both columns.

## 5. Key Algorithms & Implementation Notes
- Uses discrete `BoundaryNorm` with `extend='max'` so extreme storm cores (>250 mm) are never washed out by linear scaling.
- Computes and returns peak spatial maximum, spatial core displacement (km, approximate haversine), and peak timing lag (steps).

## 6. Reusable Domain Experience
- Always mark the extreme threshold explicitly and state whether it is an absolute threshold (e.g., `50 mm/day`) or a climatological percentile (e.g., `R95p`).
- Annotate both spatial maximum and basin-mean event total on each map panel.

## 7. Failure Modes & Unsuitable Scenarios
- Unsuitable for multi-decade climatological trend analysis (use return-period or quantile curves instead).

## 8. Alternatives & Trade-offs
- Use `precip-cdf-quantile-001` to evaluate upper-tail statistics across many years rather than a single storm case study.

> **Original Figure Audit (Han et al., 2023, ESSD, Fig. 12)**: 2x2 spatial comparison of mean annual maximum 1-day precipitation (`Rx1day`, 2008–2015) across CGDPA, CN05.1, CMA V2.0, and CHM_PRE with a shared vertical colorbar (`0` to `100 mm/day`, step `10`) and consistent `80°E–120°E`, `20°N–40°N` coordinates.
