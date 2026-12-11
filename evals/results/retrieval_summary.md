# Retrieval Ablation Benchmark Results

Executed deterministically via `python evals/runners/run_retrieval_eval.py` against the local catalog.

## Held-Out Test Split (`test_queries.json`, K=3)

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.742 | 0.500 | 0.849 | 0.784 | 0.900 | 0.061 | 1.000 |
| `bm25` | 0.788 | 0.561 | 0.939 | 0.839 | 0.909 | 0.030 | 1.000 |
| `bm25_struct` | 0.833 | 0.545 | 1.000 | 0.921 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.879 | 0.561 | 0.955 | 0.916 | 0.909 | 0.091 | 1.000 |
| `capability_aware` | 0.909 | 0.591 | 1.000 | 0.962 | 1.000 | 0.061 | 1.000 |

## Dev Split (`dev_queries.json`, K=3)

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.900 | 0.667 | 1.000 | 0.958 | 1.000 | 0.000 | 1.000 |
| `bm25` | 0.900 | 0.667 | 1.000 | 0.965 | 1.000 | 0.000 | 1.000 |
| `bm25_struct` | 1.000 | 0.667 | 1.000 | 1.000 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 1.000 | 0.533 | 1.000 | 0.993 | 1.000 | 0.067 | 1.000 |
| `capability_aware` | 1.000 | 0.667 | 1.000 | 1.000 | 1.000 | 0.000 | 1.000 |
