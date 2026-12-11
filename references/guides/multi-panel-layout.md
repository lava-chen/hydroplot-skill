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
