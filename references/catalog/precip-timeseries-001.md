---
id: precip-timeseries-001
title: Multi-product precipitation time series with seasonal highlighting
title_zh: 多产品降水时间序列对比图

types:
  - time-series
  - hydrograph

purposes:
  - temporal-dynamics
  - product-comparison
  - regime-comparison

domains:
  - hydrology
  - precipitation
  - hydrometeorology

data_structure:
  - time-series-1d
  - multi-product
  - paired-observations

layout:
  - multi-panel
  - shared-axis

elements:
  - zero-reference-line
  - panel-labels
  - metric-annotation

capabilities:
  - time-series-alignment
  - rolling-window-smoothing
  - seasonal-highlighting
  - multi-product-comparison
  - metric-calculation

requirements:
  - datetime-index
  - consistent-units

limitations:
  - unsuitable-for-high-missing-rate-without-gap-handling

libraries:
  - matplotlib
  - numpy

keywords:
  - 降水时间序列
  - 逐日降水
  - 过程线
  - 累积降水
  - precipitation time series
  - hydrograph
  - wet season

source:
  title: "HydroPlot Reference Pattern: Multi-product Precipitation Time Series"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-005"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/precip-timeseries-001/preview.png
recipe: recipes/precip-timeseries-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Comparing temporal evolution, storm peak timing, dry-spell persistence, and cumulative precipitation bias across rain-gauge observations and multiple satellite/reanalysis products over a hydrological year or wet season.

## 2. Why This Visual Encoding
Daily precipitation is spiky and zero-inflated; plotting multiple dense lines on one panel causes visual clutter. Pairing a top hyetograph / smoothed daily series (with wet-season shading) and a bottom cumulative precipitation curve exposes both peak-timing errors and persistent volume drift.

## 3. Data-to-Visual Mapping
- **Top panel**: Reference daily precipitation as subtle light-blue bars + product rolling-mean or daily lines (Okabe-Ito colors + distinct linestyles), with optional wet-season shaded span.
- **Bottom panel**: Cumulative precipitation (mm) over the identical time axis, making systematic wet/dry drift unmistakable.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `2x1` vertical `shared-axis` layout (`height_ratios=[1.2, 1.0]`), unified horizontal legend above top panel, explicit date tick formatting, and bold `(a)` / `(b)` labels.

## 5. Key Algorithms & Implementation Notes
- Handles missing timestamps cleanly without drawing false straight bridges across NaN gaps (`np.isfinite` masking; cumulative panel skips NaN only when explicitly aligned on common valid days).
- Computes and returns per-product `CC`, `RMSE`, and cumulative `PBIAS (%)`.

## 6. Reusable Domain Experience
- Never connect across long missing-data gaps with continuous lines; leave breaks visible.
- Pairing instantaneous intensity with cumulative volume immediately distinguishes timing error (peaks shifted) from volume bias (cumulative curves diverging).

## 7. Failure Modes & Unsuitable Scenarios
- Plotting >5 raw daily series as overlapping lines on a single axis becomes unreadable; aggregate to pentad/monthly or use small multiples.

## 8. Alternatives & Trade-offs
- Use `uncertainty-band-001` when displaying an ensemble of >5 members rather than individual named products.
