---
id: uncertainty-band-001
title: Probabilistic ensemble forecast with nested uncertainty bands
title_zh: 集合预报嵌套不确定性区间图

types:
  - uncertainty-band
  - time-series

purposes:
  - uncertainty-quantification
  - model-evaluation
  - temporal-dynamics

domains:
  - hydrology
  - precipitation
  - meteorology
  - flood-analysis

data_structure:
  - ensemble-forecast
  - time-series-1d
  - paired-observations

layout:
  - single-panel

elements:
  - confidence-band
  - ensemble-spread
  - metric-annotation

capabilities:
  - ensemble-quantile-bands
  - time-series-alignment
  - metric-calculation

requirements:
  - ensemble-members-or-bounds
  - datetime-index
  - non-negative-values
  - consistent-units

limitations:
  - unsuitable-for-non-calibrated-intervals

libraries:
  - matplotlib
  - numpy

keywords:
  - 不确定性区间图
  - 置信区间
  - 集合预报
  - 误差带
  - uncertainty band
  - ensemble spread
  - prediction interval
  - empirical coverage

source:
  title: "A multidimensional daily precipitation dataset (1998-2024) over the Third Pole with uncertainty estimates and precipitation phase information"
  authors: "Lyu et al."
  journal: "Earth System Science Data (Preprint)"
  year: 2026
  doi: "10.5194/essd-2026-377"
  url: "https://doi.org/10.5194/essd-2026-377"
  figure_number: "Figure 9"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/uncertainty-band-001.png
recipe: recipes/uncertainty-band-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Communicating predictive uncertainty in hydrological streamflow or precipitation ensemble forecasts alongside observed ground truth, while quantifying empirical interval coverage and sharpness.

## 2. Why This Visual Encoding
Plotting 30–50 individual ensemble spaghetti lines obscures the central tendency and observation trajectory. Nested empirical quantile bands (5th–95th outer band + 25th–75th IQR inner band) layered beneath the ensemble median and observed markers communicate both spread and tail asymmetry cleanly.

## 3. Data-to-Visual Mapping
- **X-axis**: Time / lead time.
- **Y-axis**: Non-negative physical flux (e.g., `Streamflow (m³/s)` or `Precipitation (mm/day)`), clamped at `y >= 0`.
- **Shaded Bands**: Outer 5th–95th percentile (`alpha=0.18`) and inner 25th–75th percentile (`alpha=0.38`) in `#0072B2`.
- **Lines/Markers**: Ensemble median (solid blue line) and observed reference (dark charcoal circles/line at highest `zorder`).

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: Single clean panel with explicit legend naming exact quantiles (`5th–95th pct`, `25th–75th pct (IQR)`, `Ensemble median`, `Observed`) and an upper-right calibration box reporting empirical 90% coverage, 50% coverage, and median RMSE.

## 5. Key Algorithms & Implementation Notes
- Computes empirical quantiles directly across ensemble members (`np.nanpercentile`), avoiding symmetric `mean ± 1.96*std` bands that falsely dip below zero for skewed hydrological variables.
- Computes exact empirical coverage: fraction of valid observations falling inside `[q05, q95]` and `[q25, q75]`.

## 6. Reusable Domain Experience
- Never label a shaded band vaguely as "uncertainty"—always specify exact quantile bounds or CI definition.
- Always report empirical coverage alongside visual bands to detect under-dispersed (overconfident) ensembles.

## 7. Failure Modes & Unsuitable Scenarios
- Unsuitable if bounds were computed from uncalibrated parametric Gaussian assumptions on heavily skewed rainfall.

## 8. Alternatives & Trade-offs
- Use `precip-timeseries-001` when comparing 2–4 distinct deterministic products rather than an ensemble distribution.

> **Original Figure Audit (Lyu et al., 2026, ESSD Preprint, Fig. 9)**: 3-row uncertainty calibration composite: (a) spatial PICP (%) across gauges, (b) daily station time series with 5th–95th percentile prediction intervals framing observations, and (c) dual-axis bar+line chart of PICP (%) vs. average interval width (`mm/day`) stratified by precipitation intensity.
