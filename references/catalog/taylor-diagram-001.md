---
id: taylor-diagram-001
title: Multi-model hydrological skill Taylor diagram
title_zh: 多模型水文精度评估泰勒图

types:
  - taylor-diagram

purposes:
  - skill-summary
  - model-evaluation
  - product-comparison

domains:
  - hydrology
  - meteorology
  - climate
  - precipitation

data_structure:
  - paired-observations
  - multi-product

layout:
  - single-panel
  - polar-quadrant

elements:
  - std-dev-contours
  - correlation-rays
  - rmsd-contours
  - panel-labels

capabilities:
  - taylor-statistics-computation
  - polar-skill-rendering
  - paired-data-validation
  - multi-product-comparison

requirements:
  - paired-numeric-observations
  - reference-observation-series
  - consistent-units

limitations:
  - hides-bias-magnitude
  - unsuitable-for-negative-correlation-without-semicircle
  - unsuitable-for-unpaired-data

libraries:
  - matplotlib
  - numpy

keywords:
  - 泰勒图
  - 模型综合评估
  - 相关系数 标准差 均方根误差
  - taylor diagram
  - centered RMSD
  - skill summary

source:
  title: "HydroPlot Reference Pattern: Taylor Diagram (following Taylor, 2001)"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-004"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/taylor-diagram-001/preview.png
recipe: recipes/taylor-diagram-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Summarizing three complementary second-order statistics—Pearson correlation ($R$), standard deviation ($\sigma$), and centered root-mean-square difference ($E'$)—across multiple hydrological models or precipitation products in one compact figure.

## 2. Why This Visual Encoding
Taylor diagrams exploit the Law of Cosines ($E'^2 = \sigma_f^2 + \sigma_r^2 - 2\sigma_f\sigma_r R$) to place all candidate models on a single polar plane relative to the observed reference point, making trade-offs between variance reproduction and phase correlation immediately visible.

## 3. Data-to-Visual Mapping
- **Radius**: Standard deviation $\sigma_f$ (or normalized $\hat{\sigma}_f = \sigma_f / \sigma_r$).
- **Angle**: $\theta = \arccos(R)$ from the horizontal axis.
- **Concentric arcs around Reference**: Centered RMSD ($E'$) contours.
- **Markers**: Distinct colorblind-safe Okabe-Ito colors + distinct marker shapes per model/product; optional marker annotation or companion bias readout.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: First-quadrant polar axis (`0°–90°`), automatically expanding to semicircle (`0°–180°`) if any candidate has $R < 0$. Reference standard deviation arc highlighted as a bold dashed line; correlation rays in subtle light gray.

## 5. Key Algorithms & Implementation Notes
- Uses consistent `ddof=0` across $\sigma_r$, $\sigma_f$, and $E'$ so the Law of Cosines holds to floating-point precision (`abs(E_prime - sqrt(sr^2 + sf^2 - 2*sr*sf*R)) < 1e-10`).
- Automatically computes mean bias (`Bias`) alongside Taylor statistics and returns it in the metrics dictionary so users never overlook bias blindness.

## 6. Reusable Domain Experience
- Always check `min(R) < 0` and switch to `extend_negative=True` (`0°–180°`) instead of silently clipping negative correlations.
- Use normalized mode (`normalize=True`) when comparing across basins or seasons with different precipitation magnitudes.

## 7. Failure Modes & Unsuitable Scenarios
- **Bias blindness**: Two models with identical points on a Taylor diagram can have opposite mean biases; never claim overall accuracy without reporting Bias/PBIAS.
- Unsuitable for unpaired datasets.

## 8. Alternatives & Trade-offs
- Pair with `density-scatter-001` or `metric-heatmap-001` to expose bias and categorical detection scores (POD/FAR/CSI).
