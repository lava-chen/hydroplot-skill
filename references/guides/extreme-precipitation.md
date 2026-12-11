# Extreme Precipitation Statistical Visualization

## Core Principles
1. **Define extremes unambiguously**: State the exact index (e.g., ETCCDI `Rx1day`, `Rx5day`, `R95pTOT`, `R99pTOT`, or fixed threshold $\ge 50\text{ mm/day}$) and the base period for percentile thresholds.
2. **Avoid clipping the upper tail**: When showing spatial maps or time series of extreme storms, use `extend='max'` on the colorbar and non-linear/discrete bins (e.g., `[0, 10, 25, 50, 100, 150, 250] mm`) so heavy storm cores are resolved without washing out moderate rain.
3. **Combine space and time**: Single-snapshot maps hide storm propagation; pure basin-mean time series hide localized convective maxima. Pair spatial accumulation maps with hourly/daily hyetographs and peak-station annotations.
4. **Return periods and GEV/POT fits**: When plotting return-level curves, always include confidence intervals (bootstrap or delta method) and empirical plotting positions (e.g., Weibull $p_i = i/(N+1)$ or Gringorten) so extrapolation uncertainty is visible.
5. **Sample size transparency**: Extreme tail statistics (99th percentile, 50-year return level) have wide uncertainty on short records (<30 years). Never plot point estimates without uncertainty bounds.
