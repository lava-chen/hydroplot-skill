---
id: basin-stations-001
title: Study area catchment elevation and rain-gauge network map
title_zh: 流域地形高程与站点空间分布图

types:
  - basin-station-map
  - spatial-map

purposes:
  - study-area-overview
  - spatial-pattern-analysis

domains:
  - hydrology
  - catchment-hydrology
  - geoscience
  - precipitation

data_structure:
  - dem-elevation
  - spatial-vector
  - station

layout:
  - single-panel
  - inset-map

elements:
  - elevation-shading
  - basin-boundary
  - river-network
  - station-markers
  - scale-bar
  - north-arrow
  - sequential-colorbar

capabilities:
  - study-area-cartography
  - map-projection-handling
  - spatial-gridded-rendering

requirements:
  - polygon-or-point-coordinates
  - valid-crs-metadata
  - consistent-units

limitations:
  - requires-cartopy-for-exact-map-projections

libraries:
  - matplotlib
  - numpy

keywords:
  - 研究区概况图
  - 流域图
  - 站点分布
  - 地形高程
  - study area map
  - catchment DEM
  - rain gauge network

source:
  title: "HydroPlot Reference Pattern: Catchment Elevation & Gauge Network Map"
  authors: "HydroPlot Skill Contributors"
  journal: "HydroPlot Synthetic Benchmark"
  year: 2026
  doi: ""
  url: ""
  figure_number: "Ref-011"
  license: "MIT"
  implementation_origin: "project-authored-reference"

image: recipes/basin-stations-001/preview.png
recipe: recipes/basin-stations-001/plot.py

recipe_status: verified
---

## 1. Scientific Problem Addressed
Introducing the physical geography of a study watershed—elevation gradient (DEM), basin boundary, main river network, hydrological outlet, and rain-gauge station density—in Section 2 (Study Area & Data) of a hydrology manuscript.

## 2. Why This Visual Encoding
Hydrological precipitation errors strongly depend on elevation, orographic barriers, and gauge density. Layering DEM shading, crisp basin boundary, blue river channels, and high-contrast gauge markers (optionally sized/colored by elevation or record length) communicates terrain-network context in one map.

## 3. Data-to-Visual Mapping
- **Background Raster**: Terrain elevation (m a.s.l.) using clipped `terrain` colormap (avoiding ocean blues for land-only basins).
- **Vectors**: Basin boundary (solid charcoal `#222222`), river network (deep blue `#0072B2`), rain gauges (vermillion `#D55E00` circles with white edge), and basin outlet (black triangle).
- **Cartographic Aids**: Latitude-corrected aspect ratio, degree-formatted coordinates, scale bar (km), north arrow, and optional regional locator inset.

## 4. Layout, Typography, Color & Hierarchy
- Project-authored defaults: Single main map with muted elevation ramp so foreground rivers and stations pop clearly; clean legend inside an unobscured corner; elevation colorbar labeled `Elevation (m a.s.l.)`.

## 5. Key Algorithms & Implementation Notes
- Slices `terrain` colormap to `[0.25, 1.0]` when minimum elevation is above sea level so low-elevation valleys are not mistakenly colored ocean blue.
- Computes scale-bar degree length accurately at mean basin latitude (`1° lon ≈ 111.32 * cos(lat) km`).

## 6. Reusable Domain Experience
- Always verify vector and raster CRS match (`EPSG:4326` vs projected UTM/Albers) before plotting.
- Keep station marker sizes legible without burying the river network; report total station count `N` in the legend.

## 7. Failure Modes & Unsuitable Scenarios
- Without Cartopy, large continental basins (>20° latitude span) suffer projection distortion; switch to Cartopy Albers Equal Area for continental domains.

## 8. Alternatives & Trade-offs
- Pair with `error-boxplot-001` stratified by elevation band when analyzing terrain-dependent precipitation bias.
