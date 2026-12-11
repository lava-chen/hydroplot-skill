---
id: precip-pdf-intensity-001
title: Precipitation intensity frequency and volume PDF on log-intensity axis
title_zh: 对数强度轴降水频率与水量双概率密度分布图

types:
  - pdf-histogram
  - quantile-plot

purposes:
  - probability-distribution-analysis
  - tail-behavior-analysis
  - product-comparison

domains:
  - hydrology
  - precipitation
  - meteorology
  - remote-sensing

data_structure:
  - zero-inflated-positive
  - multi-product
  - station

layout:
  - multi-panel
  - shared-axis

elements:
  - panel-labels
  - metric-annotation

capabilities:
  - zero-precipitation-handling
  - log-scale-tail-rendering
  - multi-product-comparison
  - multi-panel-synchronization

requirements:
  - non-negative-values
  - consistent-units

limitations:
  - distorts-zeros-on-pure-log-scale

libraries:
  - matplotlib
  - numpy

keywords:
  - 降水频率分布
  - 降水水量分布
  - 对数降水强度
  - TPHiPr
  - PDF frequency volume
  - drizzle bias
  - precipitation intensity distribution

source:
  title: "TPHiPr: a long-term (1979–2020) high-accuracy precipitation dataset (1/30°, daily) for the Third Pole region based on high-resolution atmospheric modeling and dense observations"
  authors: "Y. Jiang et al."
  journal: "Earth System Science Data"
  year: 2023
  doi: "10.5194/essd-15-621-2023"
  url: "https://doi.org/10.5194/essd-15-621-2023"
  figure_number: "Figure 15"
  license: "CC BY 4.0"
  implementation_origin: "original-figure-ccby4-with-project-authored-reproduction"

image: images/precip-pdf-intensity-001.png
recipe: recipes/precip-pdf-intensity-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Diagnosing both **light-rain overestimation ("drizzle bias")** and **heavy-rain underestimation** across multiple gridded precipitation datasets (`ERA5L`, `IMERG`, `MSWEP V2`, `AERA5`, `TPHiPr`) against rain-gauge observations (`OBS`) over complex terrain (Third Pole).

## 2. Why This Visual Encoding
A single precipitation PDF by event count (`PDF_frequency`) is dominated by light rain (`0.1–5 mm/day`), hiding errors in heavy-rain water volume. Pairing `PDF_frequency (%)` (top) with `PDF_volume (%)` (bottom, weighted by rainfall amount) on a shared logarithmic intensity axis exposes both drizzle bias at `0.1–1 mm/day` and missing heavy-rain volume at `20–80 mm/day`.

## 3. Data-to-Visual Mapping
- **X-axis (shared log scale)**: `Precipitation intensity (mm d⁻¹)` with explicit meteorological bin ticks `[0.1, 1, 5, 10, 20, 40, 80]`.
- **Panel `(a)` Y-axis**: `PDF_frequency (%)` (`0–25%`, tick step `5`) — percentage of total days falling in each intensity bin.
- **Panel `(b)` Y-axis**: `PDF_volume (%)` (`0–35%`, ticks `0, 10, 20, 30`) — percentage of total precipitation volume contributed by each intensity bin.
- **Series encoding**: Distinct solid vs. dashed lines (`OBS` solid black, `TPHiPr` solid blue, `IMERG` solid red, `ERA5L` dashed blue, `AERA5` dashed red, `MSWEP V2` dashed black).

## 4. Layout, Typography, Color & Hierarchy
- **Inferred from original CC BY 4.0 figure**:
  - `2x1` vertical stack (`figsize ~(4.4, 5.2)`), closed 4-sided spines with inward major & minor log ticks on all four sides, serif font, bold lines (`linewidth ~1.8`), unified frameless legend inside top-right of panel `(a)`, left-aligned panel titles `(a) PDF_frequency` and `(b) PDF_volume`.
- **Project-authored reproduction**: Parameterized `plot_precip_pdf_intensity()` that computes exact bin-wise `PDF_frequency` and `PDF_volume` directly from raw daily precipitation arrays (handling zeros via explicit wet threshold `>= 0.1 mm/day`).

## 5. Key Algorithms & Implementation Notes
- Defines non-uniform log-spaced intensity bin edges (e.g., `[0.1, 0.5, 2.0, 7.5, 15.0, 30.0, 60.0, inf]` anchored at bin centers `[0.1, 1, 5, 10, 20, 40, 80]`).
- `PDF_frequency[k] = 100 * count(bin_k) / N_total_days` (so sum across wet bins equals wet-day frequency, keeping dry days transparent!).
- `PDF_volume[k] = 100 * sum(P in bin_k) / sum(P_all)` (sums to ~100% across wet bins).

## 6. Reusable Domain Experience
- Always show `PDF_frequency` and `PDF_volume` together on a log intensity axis when evaluating satellite/reanalysis precipitation products; models with good total annual mean often have severe compensating errors (too much drizzle + too little heavy rain).

## 7. Failure Modes & Unsuitable Scenarios
- Never include `P = 0` on the log-X axis; start the lowest bin at the wet-day threshold (`0.1 mm/day`).

## 8. Alternatives & Trade-offs
- Use `precip-cdf-quantile-001` when continuous bin-free exceedance curves and Q-Q tail diagnostics are preferred over discrete intensity bins.
