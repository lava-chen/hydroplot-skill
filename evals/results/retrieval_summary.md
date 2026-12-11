# Retrieval Ablation Benchmark Results

Executed deterministically via `python evals/runners/run_retrieval_eval.py` against the local catalog.

## Held-Out Test Split (`test_queries.json`, K=3)

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.621 | 0.424 | 0.818 | 0.731 | 0.900 | 0.030 | 1.000 |
| `bm25` | 0.697 | 0.530 | 0.849 | 0.768 | 0.909 | 0.000 | 1.000 |
| `bm25_struct` | 0.773 | 0.455 | 0.909 | 0.848 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.727 | 0.455 | 0.909 | 0.819 | 1.000 | 0.091 | 1.000 |
| `capability_aware` | 0.803 | 0.485 | 0.955 | 0.886 | 1.000 | 0.030 | 1.000 |

## Dev Split (`dev_queries.json`, K=3)

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.900 | 0.600 | 1.000 | 0.951 | 1.000 | 0.067 | 1.000 |
| `bm25` | 0.900 | 0.733 | 0.900 | 0.890 | 0.900 | 0.000 | 1.000 |
| `bm25_struct` | 1.000 | 0.567 | 1.000 | 0.986 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.900 | 0.467 | 1.000 | 0.958 | 1.000 | 0.067 | 1.000 |
| `capability_aware` | 1.000 | 0.567 | 1.000 | 0.986 | 1.000 | 0.000 | 1.000 |
