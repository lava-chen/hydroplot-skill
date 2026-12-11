# Taylor Diagram Construction Rules

## Mathematical Foundation (Taylor, 2001)
A Taylor diagram encodes three centered statistics on a single polar coordinate system via the Law of Cosines:

$$E'^2 = \sigma_f^2 + \sigma_r^2 - 2 \sigma_f \sigma_r R$$

- **Radius ($r$)**: Standard deviation of the test field $\sigma_f$ (or normalized $\hat{\sigma}_f = \sigma_f / \sigma_r$).
- **Azimuthal angle ($\theta$)**: $\theta = \arccos(R)$, where $R$ is the Pearson correlation coefficient between test field $f$ and reference $r$.
- **Distance from reference point $(\sigma_r, 0)$**: Centered Root-Mean-Square Difference ($E'$, CRMSD), **NOT** total RMSE.

## Critical Constraints
1. **Bias is invisible**: Taylor diagrams only show *centered* RMSD ($E'$). Overall mean bias ($\bar{f} - \bar{r}$) is completely hidden. Always report Bias / PBIAS separately (e.g., via marker size/color or companion table).
2. **Negative correlations**: If any model has $R < 0$, a first-quadrant ($0^\circ\text{--}90^\circ$) plot clips the point. You MUST extend to a semicircle ($0^\circ\text{--}180^\circ$).
3. **Normalized vs. unnormalized**: When comparing across basins or variables with different scales, normalize by $\sigma_r$ so the reference point lies at $(1.0, 0)$ and $\hat{\sigma}_f = \sigma_f / \sigma_r$.
4. **Identical sample mask**: Compute $\sigma_r$, $\sigma_f$, and $R$ over the exact same valid (non-NaN) paired indices.
5. **Degrees of freedom**: Use consistent `ddof` (`ddof=0` or `ddof=1`) across $\sigma_r$, $\sigma_f$, and $E'$ so the geometric Law of Cosines holds identically.

## Common Mistakes
- Plotting total RMSE contours centered at $(\sigma_r, 0)$ instead of centered RMSD ($E'$).
- Using `R^2` instead of `R` for $\arccos(\cdot)$, which destroys the geometric identity.
- Ignoring mean bias and declaring a biased model "accurate" because it lies near the reference point.
## Authoritative References & Verified Examples
- **Taylor, K. E. (2001)**. Summarizing multiple aspects of model performance in a single diagram. *Journal of Geophysical Research: Atmospheres*, 106(D7), 7183–7192. `https://doi.org/10.1029/2000JD900719`
- **Verified Catalog Example**: `taylor-diagram-001` (Lyu et al., 2026, *ESSD Preprint*, Fig. 8, seasonal 2×2 Taylor diagrams across MAM/JJA/SON/DJF).
