---
id: ablation-comparison-001
title: Multi-metric ablation study delta comparison chart
title_zh: 多指标消融实验对比图

types:
  - bar-comparison
  - lollipop-chart

purposes:
  - ablation-study
  - model-evaluation

domains:
  - hydrology
  - precipitation
  - remote-sensing
  - geoscience

data_structure:
  - categorical-grouped
  - multivariate-matrix

layout:
  - multi-panel
  - shared-axis

elements:
  - zero-reference-line
  - metric-annotation
  - panel-labels

capabilities:
  - delta-effect-calculation
  - baseline-comparison
  - multi-panel-synchronization

requirements:
  - baseline-reference-row
  - numeric-metric-matrix
  - consistent-units

limitations:
  - unsuitable-for-non-additive-ablations-without-ci

libraries:
  - matplotlib
  - numpy

keywords:
  - 消融实验
  - 模块贡献
  - 对比实验
  - ablation study
  - delta comparison
  - baseline comparison

source:
  title: "HydroPlot Reference Pattern: Multi-Metric Ablation Study Comparison"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-008"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/ablation-comparison-001/preview.png
recipe: recipes/ablation-comparison-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Quantifying the marginal contribution of each model component, data source, or preprocessing step (e.g., removing terrain correction, radar fusion, or bias adjustment) relative to a full model or baseline across multiple hydrological metrics.

## 2. Why This Visual Encoding
Raw bar charts starting at zero often compress small but scientifically meaningful KGE/RMSE gains into nearly indistinguishable bar heights. Plotting horizontal signed deltas (`Variant − Baseline`) with error bars (cross-validation or bootstrap CI) and exact value labels makes improvements vs. degradations immediately scannable.

## 3. Data-to-Visual Mapping
- **Y-axis**: Experiment variants (shared across panels, ordered from baseline/full model to ablated variants).
- **X-axis**: Signed change $\Delta$ relative to reference (`ΔKGE`, `ΔRMSE`, `ΔCSI`), centered at `x = 0`.
- **Color**: Direction of effect (beneficial vs. detrimental, respecting metric polarity `higher_is_better=True/False`) using CVD-safe blue (`#0072B2`) vs. vermillion (`#D55E00`).

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: `1x3` horizontal panels sharing the variant Y-axis, dashed vertical zero line, optional horizontal CI whiskers, and right/left value labels (`+0.042`, `-0.31`).

## 5. Key Algorithms & Implementation Notes
- Explicitly accepts `higher_is_better` boolean per metric so a negative `ΔRMSE` is colored as an improvement (blue) while a negative `ΔKGE` is colored as a degradation (vermillion).
- Prints the baseline absolute score in each panel subtitle (e.g., `ΔRMSE (mm/day) | Full = 4.12`).

## 6. Reusable Domain Experience
- Always show the absolute baseline value alongside deltas so readers can judge relative magnitude.
- Include uncertainty bars across folds/basins/seeds so noise is not mistaken for a component gain.

## 7. Failure Modes & Unsuitable Scenarios
- Unsuitable if variants were evaluated on different test splits or sample sizes.

## 8. Alternatives & Trade-offs
- Use `metric-heatmap-001` when comparing a 2D grid of model configurations rather than 1D ablations against one baseline.
