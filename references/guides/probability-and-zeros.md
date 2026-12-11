# Probability Distributions & Zero-Precipitation Handling

## The Zero-Inflation Problem
Daily and sub-daily precipitation is **mixed discrete-continuous**: a point mass at $P = 0$ (often 50%–85% of days) plus a right-skewed positive continuous distribution ($P > 0$).

## Required Practices
1. **Separate dry-day frequency from wet-day intensity**:
   - Explicitly state the wet-day threshold (e.g., $P \ge 0.1\text{ mm/day}$ or $P \ge 1.0\text{ mm/day}$).
   - Report dry-day fraction ($P < \tau$) alongside wet-day distribution plots.
2. **Never apply raw `log(P)` to zero-containing arrays**:
   - Dropping zeros silently biases quantiles; adding arbitrary constants (`log(P + 1e-6)`) creates artificial spikes at `-6`.
   - Instead, plot wet-day conditional ECDF/PDF on a log-intensity axis and annotate the dry-day fraction explicitly, or use exceedance probability $1 - F(x)$ on a log-y axis.
3. **Prefer ECDF / Exceedance / Q-Q over naive histograms**:
   - Histograms of heavy-tailed rainfall are sensitive to bin width.
   - ECDF and complementary CDF ($1 - F(x)$ on log scale) expose upper-tail underestimation (common in satellite and reanalysis products) without binning artifacts.
4. **Q-Q plot alignment**: Compute identical quantile grids (e.g., 1%–99.9% including 95th, 99th, 99.5th percentiles) and overlay the 1:1 identity line with identical axis limits.
## Authoritative References & Verified Examples
- **Wilks, D. S. (2019)**. *Statistical Methods in the Atmospheric Sciences* (4th ed.). Academic Press. (Mixed discrete–continuous precipitation distributions and empirical plotting positions.)
- **Verified Catalog Examples**: `precip-pdf-intensity-001` (Jiang et al., 2023, *ESSD*, Fig. 15: log-intensity `PDF_frequency` vs `PDF_volume`), `precip-cdf-quantile-001` (Lyu et al., 2026, *ESSD Preprint*, Fig. 6: PDF + frequency bias + ECDF).
