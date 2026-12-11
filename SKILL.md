---
name: hydroplot-skill
description: >
  Searchable, executable, and verifiable scientific plotting workflow for hydrology,
  meteorology, remote sensing, and geoscience figures. Activate when the user asks to
  create, reproduce, diagnose, or improve publication-grade plots for precipitation
  evaluation, spatial gridded maps, Taylor diagrams, hydrological time series, error
  distributions, extreme events, basin/station maps, or uncertainty bands. Provides
  capability-aware reference retrieval, parameterized plotting recipes, domain
  statistical constraints, and two-stage scientific + visual verification.
license: MIT
compatibility: Python >= 3.10 (core retrieval/validation uses stdlib only; plotting recipes require matplotlib/numpy and optional scipy/cartopy).
metadata:
  version: "0.1.0"
  domains: "hydrology, meteorology, remote-sensing, geoscience"
---

# HydroPlot Skill — Scientific Plotting Procedure

## 1. Core Workflow (Follow in Order)

```text
Understand scientific question
  -> Inspect real input data (schema, units, NaNs, CRS, sample size)
  -> Determine scientific purpose & required capabilities
  -> Retrieve candidate references via scripts/search.py
  -> Inspect candidate catalog/preview & check compatibility
  -> Select or compose parameterized recipe(s) + load relevant guide(s)
  -> Adapt recipe to real data & execute script
  -> Run scripts/check_figure.py (automated technical check)
  -> Inspect rendered image directly (visual + scientific check)
  -> Targeted fixes only for concrete defects
  -> Deliver figure + reproducible script + cited catalog ID(s)
```

## 2. Capability-Aware Retrieval (L2)

Never search only by chart name (e.g., "scatter"). Extract **purpose**, **data structure**, and **required capabilities** from the user's real data first, then run:

```bash
python scripts/search.py \
  --query "<bilingual scientific query>" \
  --purpose <purpose> \
  --data <data_structure> \
  --capability <capability> \
  --top-k 5 \
  --format json
```

- Inspect at most the top 3–5 candidates to keep context focused.
- Read `catalog_path` and view the actual preview/reference image before choosing. Never choose by title alone.
- Check `requirements` and `incompatibilities`. Do **not** force-fit an incompatible template.
- **Fallback**: If no catalog entry fits (`total_returned == 0` or incompatible data), fall back to general scientific plotting using `assets/styles/hydroplot.mplstyle`, `assets/palettes/hydro_palettes.yaml`, and the relevant guide(s) in `references/guides/`.

## 3. On-Demand Resource Loading (Progressive Disclosure)

Load only what the current task requires:
- **Style & palettes**: `assets/styles/hydroplot.mplstyle`, `assets/palettes/hydro_palettes.yaml`.
- **Domain guides** (`references/guides/`):
  - `precipitation-metrics.md` — CC, RMSE, MAE, Bias, PBIAS, NSE, KGE, POD/FAR/CSI definitions & wet-day thresholds.
  - `taylor-diagram.md` — Centered RMSD law of cosines, bias blindness, negative-$R$ semicircle rule.
  - `crs-and-projections.md` — Aspect ratio, equal-area vs. conformal projections, pixel center alignment.
  - `extreme-precipitation.md` — ETCCDI indices, upper-tail colorbins, return-period uncertainty.
  - `probability-and-zeros.md` — Zero-inflated rainfall, dry-day fraction, ECDF/exceedance/Q-Q rules.
  - `uncertainty-and-ci.md` — Interval semantics, nested quantiles, non-negative bounds, empirical coverage.
  - `color-and-cvd.md` — Sequential/diverging/qualitative mapping, CVD safety, forbidden colormaps.
  - `multi-panel-layout.md` — `constrained_layout`, shared axes/colorbars, journal column widths.
  - `export-standards.md` — 300+ DPI raster, editable vector PDF/SVG (`pdf.fonttype=42`), opaque background.
- **Executable recipes**: `references/recipes/<id>/plot.py` and `example.py`. Compose multiple recipes when a multi-panel figure spans distinct visual encodings.

## 4. Non-Negotiable Scientific Constraints

1. **Data before aesthetics**: Inspect actual data ranges, units, missing values, and sample size ($N$) before plotting. Never invent or alter statistics to match a reference visual.
2. **Explicit definitions**: Report $N$, units, rain/no-rain threshold (e.g., `0.1 mm/day`), KGE variant (`2009` vs `2012`), and interval meaning (e.g., `5th–95th percentile` vs `95% bootstrap CI`).
3. **Color discipline**: Never use `jet`, `rainbow`, or `RdYlGn`. Bias/error maps MUST use a zero-centered diverging colormap (`BrBG` or `RdBu_r`) with symmetric limits or `TwoSlopeNorm(vcenter=0)`.
4. **Spatial integrity**: Never plot lat/lon grids with `aspect='auto'`; use Cartopy projection or `aspect = 1 / cos(radians(mean_lat))`.
5. **Zero-inflation**: Never take raw `log(P)` on zero-containing precipitation without separating dry days or using exceedance curves.
6. **Provenance**: Record the HydroPlot catalog ID(s) used (or note "no matching catalog entry; general plotting used").

## 5. Two-Stage Verification (L4)

A visually pleasing figure can still be scientifically wrong. Always perform both stages:

1. **Automated technical check**:
   ```bash
   python scripts/check_figure.py <output_figure.png>
   ```
2. **Direct visual & scientific inspection**:
   - Open and inspect the rendered image for text overlap, clipped labels, readable font sizes, shared axis/colorbar consistency, and clear information hierarchy.
   - Re-verify units, sample alignment, zero-centering, and metric consistency against the data.
   - Fix **only** concrete defects found; do not loop unnecessarily once all scientific and visual checks pass.
