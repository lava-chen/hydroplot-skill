# Uncertainty & Confidence Interval Visualization

## Rules for Honest Uncertainty Representation
1. **Always name the interval type**: Never label a shaded band simply "uncertainty". Specify whether it is:
   - Ensemble spread (e.g., 5th–95th percentile or min–max of $M$ members),
   - Confidence interval of the mean (e.g., 95% bootstrap CI),
   - Prediction interval (includes residual/observation variance),
   - $\pm 1\sigma$ (only appropriate for approximately symmetric distributions; misleading for skewed rainfall).
2. **Nested intervals**: Showing both an inner band (e.g., IQR / 25th–75th percentile, higher alpha `0.35`) and an outer band (e.g., 5th–95th percentile, lower alpha `0.15`) conveys tail asymmetry clearly.
3. **Do not cross zero for non-negative quantities**: Symmetric $\mu \pm 1.96\sigma$ bands on precipitation or discharge often dip below zero. Use empirical quantiles or bootstrap percentiles instead.
4. **Layer order (`zorder`)**: Place outer bands at lowest `zorder`, inner bands above, ensemble median/mean next, and ground-truth observations on top with high contrast.
5. **Coverage check**: When evaluating probabilistic forecasts against observations, compute and annotate empirical coverage (e.g., "% of observations within 90% interval") to verify calibration.
## Authoritative References & Verified Examples
- **Gneiting, T., Balabdaoui, F., & Raftery, A. E. (2007)**. Probabilistic forecasts, calibration and sharpness. *Journal of the Royal Statistical Society: Series B*, 69(2), 243–268. `https://doi.org/10.1111/j.1467-9868.2007.00587.x`
- **Verified Catalog Example**: `uncertainty-band-001` (Lyu et al., 2026, *ESSD Preprint*, Fig. 9: spatial PICP + 5th–95th percentile intervals + intensity-stratified PICP/width).
