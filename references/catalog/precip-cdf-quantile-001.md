---
id: precip-cdf-quantile-001
title: Precipitation exceedance probability and wet-day quantile comparison
title_zh: 降水概率分布与分位数对比图

types:
  - ecdf-plot
  - qq-plot
  - quantile-plot

purposes:
  - probability-distribution-analysis
  - tail-behavior-analysis
  - product-comparison

domains:
  - hydrology
  - precipitation
  - climate
  - remote-sensing

data_structure:
  - zero-inflated-positive
  - multi-product
  - paired-observations

layout:
  - multi-panel
  - split-panel

elements:
  - one-to-one-line
  - quantile-markers
  - threshold-line
  - panel-labels
  - metric-annotation

capabilities:
  - zero-precipitation-handling
  - ecdf-and-quantile-calculation
  - log-scale-tail-rendering
  - multi-product-comparison

requirements:
  - non-negative-values
  - consistent-units

limitations:
  - distorts-zeros-on-pure-log-scale

libraries:
  - matplotlib
  - numpy

keywords:
  - 降水概率分布
  - 累积分布
  - 分位数图
  - 超越概率
  - 零降水处理
  - precipitation CDF
  - exceedance probability
  - Q-Q plot

source:
  title: "HydroPlot Reference Pattern: Zero-Aware Precipitation Exceedance & Q-Q Plot"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-012"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/precip-cdf-quantile-001/preview.png
recipe: recipes/precip-cdf-quantile-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Evaluating whether satellite, reanalysis, or bias-corrected precipitation products accurately reproduce both **dry-day frequency** and **upper-tail heavy rainfall quantiles** (e.g., 90th, 95th, 99th percentiles).

## 2. Why This Visual Encoding
Daily precipitation is zero-inflated and heavy-tailed. Naive histograms hide extreme tail behavior and break on log scales when zeros are present. Pairing a wet-day complementary CDF (exceedance probability $1 - F(x)$ on log-y scale) with an empirical Q-Q plot (highlighting P90, P95, P99) separates light-rain drizzle bias from heavy-rain underestimation.

## 3. Data-to-Visual Mapping
- **Panel `(a)`**: Wet-day ($P \ge \tau$) exceedance probability $1 - F(x)$ (log-scale Y) vs. precipitation intensity (mm/day, X), plus an inset/table annotation of dry-day fraction ($P < \tau$) per product.
- **Panel `(b)`**: Wet-day empirical Q-Q plot (`Observed Quantiles` vs `Product Quantiles`, equal axes) with dashed 1:1 identity line and highlighted P90/P95/P99 markers.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `1x2` side-by-side layout with `constrained_layout=True`, Okabe-Ito colorblind-safe curves, explicit wet-day threshold (`tau = 0.1 mm/day`) in subtitle/legend, and clean `(a)` / `(b)` labels.

## 5. Key Algorithms & Implementation Notes
- Separates dry days (`x < wet_threshold`) before computing conditional wet-day ECDF and quantiles, avoiding `log(0)` errors and silent zero-dropping bias.
- Uses Weibull plotting positions `1 - (rank / (N + 1))` for exceedance probability so the maximum value remains finite on the log-y axis.

## 6. Reusable Domain Experience
- Always report dry-day fraction alongside wet-day intensity distributions; a product with severe "drizzle bias" (too many tiny wet days) looks misleadingly different if dry-day frequency is omitted.
- Highlight P95 and P99 on Q-Q plots so extreme-tail bias is quantitatively readable.

## 7. Failure Modes & Unsuitable Scenarios
- Never apply raw `log(P)` to zero-containing rainfall arrays without thresholding or adding explicit dry-day reporting.

## 8. Alternatives & Trade-offs
- Use `density-scatter-001` when evaluating exact day-to-day temporal pairing rather than marginal distribution agreement.
