# Publication Figure Export Standards

## File Formats & Resolution
- **Vector formats (`PDF`, `SVG`, `EPS`)**: Preferred for line plots, scatter plots (with rasterized dense point layers via `rasterized=True`), boxplots, Taylor diagrams, and schematic maps.
- **Raster formats (`PNG`, `TIFF`)**: Required for web previews, dense spatial rasters, and visual inspection by agents. Use **>= 300 DPI** (600 DPI for line-art TIFF).
- **TrueType font embedding**: Set `pdf.fonttype = 42` and `ps.fonttype = 42` so text remains editable and never renders as Type 3 bitmaps.

## Pre-Delivery Checklist
1. **No clipped labels**: Save with `bbox_inches='tight', pad_inches=0.05` and verify no axis title, colorbar label, or panel letter touches the canvas edge.
2. **Readable font sizes**: At final print width, body tick labels >= 7–8 pt, axis labels >= 8–9 pt, titles >= 9–10 pt.
3. **Explicit units**: Every axis and colorbar representing a physical quantity must include units in brackets or parentheses (e.g., `Precipitation (mm/day)`, `Bias (%)`).
4. **White opaque background**: Set `facecolor='white'` (avoid unintended transparent backgrounds that break dark-mode viewers).
5. **Reproducibility**: Save the exact plotting script alongside the figure, pin random seeds if any jitter/bootstrap is used, and record the HydroPlot catalog ID(s) referenced.
## Authoritative References & Verified Examples
- **AGU Graphics Requirements & EGU Copernicus Publications Guidelines**: >=300 DPI for raster/halftone figures, >=600 DPI for monochrome line art, embedded TrueType fonts (`pdf.fonttype = 42`), explicit physical units on every axis/colorbar.
- **Automated Gate**: Always run `python3 scripts/check_figure.py <figure>` followed by direct visual inspection.
