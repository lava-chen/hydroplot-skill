# Scientific Colormaps & Color-Vision Deficiency (CVD) Design

## Core Principles
1. **Match colormap type to data semantics**:
   - **Sequential** (`YlGnBu`, `Blues`, `viridis`, `cividis`): Monotonic magnitude (precipitation, density, RMSE, elevation).
   - **Diverging** (`BrBG`, `RdBu_r`, `PuOr`): Signed quantities with a meaningful zero/neutral center (bias, anomaly, difference, correlation). Always enforce symmetric bounds (`vmin = -M, vmax = +M`) or `TwoSlopeNorm(vcenter=0)`.
   - **Qualitative** (Okabe-Ito, Paul Tol muted): Unordered categories (products, models, basins).
2. **Strictly forbid `jet`, `rainbow`, and `hsv`**: Non-monotonic luminance introduces false visual contours and fails grayscale printing and deuteranopia/protanopia readers.
3. **Avoid red-green (`RdYlGn`)**: ~8% of males have red-green color-vision deficiency. Use `BrBG` (brown = dry, blue-green = wet) for precipitation bias, and `RdBu_r` for temperature/general errors.
4. **Redundant encoding**: Combine color with line style, marker shape, or hatching so figures remain interpretable in grayscale.
5. **Shared colorbars**: Across multi-panel comparisons of the same variable, use identical `vmin`/`vmax` and a single shared colorbar. Never give each panel a different color scale unless explicitly highlighting per-panel relative patterns and annotating the scale difference.
## Authoritative References & Verified Examples
- **Crameri, F., Shephard, G. E., & Heron, P. J. (2020)**. The misuse of colour in science communication. *Nature Communications*, 11, 5444. `https://doi.org/10.1038/s41467-020-19160-7`
- **Okabe, M., & Ito, K. (2008)**. Color Universal Design (CUD): How to make figures and presentations that are friendly to colorblind people.
- **Verified Catalog Examples**: `spatial-error-001` (Jiang et al., 2023, *ESSD*, Fig. 6: zero-centered relative bias diverging scale), `spatial-metric-matrix-001` (Zhang et al., 2026, *ESSD Preprint*, Fig. 5: polarity-consistent row diverging bars).
