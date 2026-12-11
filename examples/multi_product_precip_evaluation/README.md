# Example: Multi-Product Precipitation Evaluation

This example demonstrates a complete closed-loop HydroPlot workflow:
1. Run capability-aware retrieval (`scripts/search.py`).
2. Compose two verified recipes (`density-scatter-001` and `taylor-diagram-001`) on paired gauge/satellite data with missing values (`NaN`) and zero-rain days.
3. Export 300 DPI publication-grade figures (`output/fig1_density_scatter.png`, `output/fig2_taylor_diagram.png`).
4. Run `scripts/check_figure.py` and save provenance + metrics to `output/verification_report.json`.

```bash
python examples/multi_product_precip_evaluation/run_example.py
```
