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
