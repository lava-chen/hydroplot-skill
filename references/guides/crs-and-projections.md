# Coordinate Reference Systems (CRS) & Map Projections

## Rules for Geoscience Spatial Figures
1. **Never plot raw lon/lat with `aspect='auto'`**: Stretching longitude and latitude equally distorts mid/high-latitude basins. At latitude $\phi$, set `aspect = 1.0 / cos(radians(mean_lat))` as a minimum fallback when Cartopy is unavailable, or use a true equal-area/conformal projection with Cartopy.
2. **Choose projection by analytical goal**:
   - **Area-sensitive quantities** (basin area, spatial precipitation volume, snow cover extent): Use equal-area projections (Albers Equal Area, Lambert Azimuthal Equal Area).
   - **Regional mid-latitude synoptic/basin maps**: Lambert Conformal Conic or Albers Equal Area centered on the study domain.
   - **Global/tropical gridded comparisons**: Robinson, Equal Earth, or Plate Carrée (only when explicitly comparing regular lat-lon grids).
3. **Explicit CRS metadata**: Always check whether vector boundaries (shapefiles/GeoJSON) and raster grids share the same CRS (`EPSG:4326` vs. projected UTM/Albers) before overlaying. Reproject rather than assuming alignment.
4. **Grid cell center vs. edge**: For `pcolormesh`, pass cell edges (`shading='flat'`) or explicitly use `shading='nearest'`/`'auto'` with cell centers; off-by-half-pixel shifts corrupt station-to-grid overlays.
5. **Essential cartographic elements**: Latitude/longitude gridlines with degree symbols (`°N`, `°E`), clear units on the colorbar, scale bar or geographic extent context, and basin/river hierarchy that does not obscure the data field.
