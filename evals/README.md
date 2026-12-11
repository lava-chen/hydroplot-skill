# HydroPlot Skill Evaluation Framework

This directory implements an independent, reproducible evaluation suite covering three layers:

1. **Activation Evaluation (`activation/`)**: Tests whether an agent activates `hydroplot-skill` on relevant hydrology/meteorology/geoscience plotting tasks and abstains on unrelated tasks.
2. **Retrieval Evaluation (`retrieval/`)**: Evaluates `scripts/search.py` on separated **dev** and **held-out test** query sets across 5 ablation modes:
   - `keyword` (lexical overlap baseline)
   - `bm25` (SQLite FTS5 / BM25)
   - `bm25_struct` (BM25 + structured metadata matching)
   - `bm25_struct_syn` (+ bilingual EN/ZH synonym expansion)
   - `capability_aware` (+ capability coverage, data compatibility & incompatibility penalty)
3. **End-to-End Scientific Plotting Evaluation (`plotting/`, `rubrics/`)**: Defines paired ablation groups (`S00`–`S05`) plus a retrieval-mode control (`plain BM25` vs `capability-aware`) with **scientific correctness as a hard pass/fail gate** (following SkillsBench paired evaluation and MatPlotAgent/ChartMimic verification principles).

## Ablation Matrix (`S00`–`S05`)

| Group | Capabilities Provided |
|---|---|
| `S00` | No Skill (base model + standard Python environment) |
| `S01` | Core `SKILL.md` only |
| `S02` | `S01` + reference image retrieval |
| `S03` | `S02` + catalog visual breakdown & domain guides (`references/guides/`) |
| `S04` | `S03` + executable parameterized recipes (`references/recipes/`) |
| `S05` | `S04` + full two-stage verification (`scripts/check_figure.py` + visual inspection) |

## Running Evaluations

```bash
# 1. Deterministic retrieval ablation benchmark (zero external API required)
python scripts/validate.py
python evals/runners/run_retrieval_eval.py

# 2. Activation benchmark (deterministic frontmatter baseline; plug in LLM runner for live tests)
python evals/runners/run_activation_eval.py

# 3. End-to-end plotting evaluation harness (requires configured LLM harness/API for S00-S05 runs)
python evals/runners/run_plotting_eval.py --dry-run
```

## Methodological Rigor
- Retrieval ranking weights are tuned only on `retrieval/dev_queries.json`; final numbers are reported on `retrieval/test_queries.json`.
- End-to-end plotting tasks are held out from catalog examples and include multi-recipe composition tasks.
- We do **not** assume Skill variants outperform `S00` on every task; paired differences, sample size, and failure cases must be reported transparently.
- Live LLM results are never fabricated. Where model credentials are unavailable, only deterministic offline benchmarks are executed and reported in `results/`.
