# Multi-Panel Figure Layout Guidelines

## Layout Discipline
1. **Use `constrained_layout=True` or explicit `GridSpec`**: Avoid ad-hoc `plt.tight_layout()` when figures include shared colorbars, polar subplots, or nested gridspecs.
2. **Consistent panel labels**: Label every subplot cleanly as `(a)`, `(b)`, `(c)`, ... in bold at top-left (either inside with subtle white bbox or outside-left aligned across rows/columns).
3. **Share axes where comparable**:
   - Multi-product scatter plots or time series MUST share identical `xlim`/`ylim` (or explicitly justify different scales).
   - Suppress redundant inner tick labels (`sharex=True`, `sharey=True`) to increase data-ink ratio.
4. **Single shared legend & colorbar**: When all panels share the same series or color scale, place one unified legend (top-center or bottom-center) and one shared colorbar instead of repeating them in every subplot.
5. **Respect journal column widths**:
   - Single-column figure: `~3.5 in` (89 mm).
   - 1.5-column figure: `~5.5 in` (140 mm).
   - Double-column figure: `~7.0–7.5 in` (180–190 mm).
   - Avoid shrinking a 14-inch figure down to 7 inches in a paper, which makes 8 pt fonts unreadable (effectively 4 pt).
## Authoritative References & Verified Examples
- **Rougier, N. P., Droettboom, M., & Bourne, P. E. (2014)**. Ten Simple Rules for Better Figures. *PLOS Computational Biology*, 10(9), e1003833. `https://doi.org/10.1371/journal.pcbi.1003833`
- **AGU & EGU Manuscript Preparation Guidelines**: Single-column width ~83–89 mm (~3.5 in), double-column width ~170–190 mm (~7.0–7.5 in), minimum final print text size 7–8 pt.
- **Verified Catalog Examples**: `error-boxplot-002` (Hu et al., 2025, *ESSD*, Fig. 6), `spatial-metric-matrix-001` (Zhang et al., 2026, *ESSD Preprint*, Fig. 5).
