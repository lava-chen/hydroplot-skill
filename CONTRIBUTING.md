# Contributing to HydroPlot Skill

Thank you for helping grow **HydroPlot Skill**! Adding a new reference figure, recipe, or domain guide requires **zero changes** to `SKILL.md` or `scripts/search.py`.

## Knowledge Accumulation Workflow

```text
Identify high-value scientific figure (e.g., from your Zotero library / open-access papers)
  -> Verify source & redistribution license (CC-BY / MIT vs. link-only)
  -> Scaffold unit with scripts/add.py
  -> Document visual breakdown, axes, data mapping & pitfalls in catalog/<id>.md
  -> Implement parameterized reusable function in recipes/<id>/plot.py
  -> Add minimal synthetic benchmark in recipes/<id>/example.py & render preview.png
  -> Verify with scripts/check_figure.py + direct visual inspection
  -> Promote recipe_status to 'verified'
  -> Run scripts/build_index.py, scripts/validate.py, and tests
  -> Open Pull Request
```

## 1. Licensing & Attribution Rules (Strictly Enforced)

- **Openly licensed figures (e.g., CC BY 4.0 from HESS, ESSD, GMD, Nature Communications)**: You may save the original figure under `references/images/<id>.png` and record exact citation metadata (`title`, `authors`, `journal`, `year`, `doi`, `url`, `figure_number`, `license`).
- **Restricted/copyrighted figures**: Do **NOT** upload the original figure file. Set `image: ""` (or point to your own legally authored `recipes/<id>/preview.png`), record the paper's DOI/URL and license in `source`, and clearly distinguish:
  1. Paper-original implementation details (only verified facts, never fabricated),
  2. Visual parameters inferred from inspection (axes, ticks, layout, color scale),
  3. Project-authored reproduction code.

## 2. Scaffolding a New Unit

```bash
python3 scripts/add.py \
  --id hydrograph-001 \
  --title "Baseflow separation storm hydrograph" \
  --title-zh "暴雨洪水过程线与基流分割图" \
  --types hydrograph time-series \
  --purposes temporal-dynamics \
  --domains hydrology catchment-hydrology \
  --data time-series-1d \
  --capabilities time-series-alignment \
  --keywords "洪水过程线" "基流分割" "hydrograph"
```

If you need a new controlled vocabulary term, add it to `references/taxonomy.yaml` (and bilingual aliases to `references/synonyms.yaml`) in the same PR.

## 3. Recipe Status Definitions

- `pending`: Catalog metadata and visual breakdown exist, but `plot.py` is not yet implemented.
- `implemented`: `plot.py` and `example.py` are written, but `preview.png` has not been executed and verified.
- `verified`: `example.py` has been executed, `preview.png` passes `scripts/check_figure.py`, and a human/agent has visually confirmed legibility and scientific accuracy. **Never mark a unit `verified` solely because code was generated.**

## 4. Pre-PR Verification Commands

```bash
python3 scripts/build_index.py
python3 scripts/validate.py
python3 -m unittest discover -s tests -p "test_core.py" -v
python3 evals/runners/run_retrieval_eval.py
```
