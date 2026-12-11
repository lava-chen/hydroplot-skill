---
id: extreme-scatter-001
title: Typhoon hourly extreme precipitation multi-product scatter validation
title_zh: 台风极端小时降水多产品散点验证图

types:
  - scatter

purposes:
  - extreme-event-analysis
  - model-evaluation
  - product-comparison

domains:
  - hydrology
  - precipitation
  - meteorology
  - remote-sensing
  - flood-analysis

data_structure:
  - paired-observations
  - extreme-event-slice
  - station
  - multi-product

layout:
  - multi-panel
  - shared-axis

elements:
  - one-to-one-line
  - regression-line
  - metric-annotation
  - panel-labels

capabilities:
  - paired-data-validation
  - regression-overlay
  - metric-calculation
  - multi-product-comparison

requirements:
  - paired-numeric-observations
  - consistent-units

limitations:
  - unsuitable-for-unpaired-data

libraries:
  - matplotlib
  - numpy

keywords:
  - 台风极端降水
  - 小时降水散点验证
  - AIMERG
  - typhoon precipitation scatter
  - hourly rainfall validation
  - linear regression scatter

source:
  title: "AIMERG: a new Asian precipitation dataset (0.1°/half-hourly, 2000–2015) by calibrating the GPM-era IMERG at a daily scale using APHRODITE"
  authors: "Z. Ma et al."
  journal: "Earth System Science Data"
  year: 2020
  doi: "10.5194/essd-12-1525-2020"
  url: "https://doi.org/10.5194/essd-12-1525-2020"
  figure_number: "Figure 12"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/extreme-scatter-001.png
recipe: recipes/extreme-scatter-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Evaluating hourly rain-rate accuracy of multiple satellite precipitation products (`IMERG`, `GSMaP`, `AIMERG`) against ground rain-gauge observations during an intense typhoon landfall event (Typhoon Chan-hom, 11 July 2015, Zhejiang, China).

## 2. Why This Visual Encoding
A horizontal `1x3` row of equal-aspect square scatter plots with identical `[0, 20] mm h⁻¹` limits allows direct comparison of slope compression (underestimation of hourly convective peaks), relative bias reduction, and scatter spread across three competing products.

## 3. Data-to-Visual Mapping
- **X-axis**: `Gauge (mm h⁻¹)` (`0` to `20`, step `5`).
- **Y-axis**: `<Product> (mm h⁻¹)` (`0` to `20`, step `5`), equal aspect (`aspect='equal'`).
- **Points**: Small hollow black circles (`facecolors='none'`, `edgecolors='black'`, `alpha=0.55`, `s=6`) revealing overplotting density in grayscale print.
- **Lines**: Solid black 1:1 diagonal (`y = x`) and dotted gray OLS linear regression line (`y = a x + b`).
- **Annotation**: Upper-left compact block showing `y = ax + b`, `CC`, `Bias (%)`, `RMSE`, and `MAE`.

## 4. Layout, Typography, Color & Hierarchy
- **Inferred from original CC BY 4.0 figure**:
  - `1x3` square panels with top/right spines removed, bold serif panel titles (`IMERG 2015 Chan-hom`), bottom centered `(a)`, `(b)`, `(c)` labels, and clean `[0, 5, 10, 15, 20]` ticks.
- **Project-authored refinement**: Adds a subtle semi-transparent white background box (`alpha=0.82`) behind the upper-left statistics text so scattered high-intensity points never obscure the metric digits (fixing a minor legibility overlap visible in the original figure).

## 5. Key Algorithms & Implementation Notes
- Computes pairwise finite mask, OLS slope/intercept, Pearson `CC`, relative `Bias (%) = 100 * sum(P - O) / sum(O)`, `RMSE`, and `MAE`.
- Enforces identical square limits across all panels (`axis_limit` auto-rounded or user-specified).

## 6. Reusable Domain Experience
- Hollow grayscale circles (`facecolors='none'`) remain readable in monochrome print and expose point density without requiring a colorbar when comparing 3 products side by side.
- Always put a light opaque/semi-transparent `bbox` behind corner metric text on scatter plots.

## 7. Failure Modes & Unsuitable Scenarios
- For >50,000 points, hollow markers saturate into solid black near the origin; switch to `density-scatter-001` (KDE/hexbin).

## 8. Alternatives & Trade-offs
- Use `density-scatter-001` when color density encoding and `KGE'09` are preferred for very large multi-year datasets.
