# Retrieval Ablation Benchmark Results

Executed deterministically via `python evals/runners/run_retrieval_eval.py` against the local catalog.

## Held-Out Test Split (`test_queries.json`, K=3)

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.667 | 0.485 | 0.849 | 0.753 | 0.900 | 0.030 | 1.000 |
| `bm25` | 0.651 | 0.591 | 0.849 | 0.739 | 0.864 | 0.030 | 1.000 |
| `bm25_struct` | 0.803 | 0.545 | 0.955 | 0.872 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 0.849 | 0.576 | 0.894 | 0.877 | 0.909 | 0.030 | 1.000 |
| `capability_aware` | 0.833 | 0.576 | 0.955 | 0.907 | 1.000 | 0.000 | 1.000 |

## Dev Split (`dev_queries.json`, K=3)

| Mode | Recall@3 | Precision@3 | MRR@3 | nDCG@3 | Top-1 Cap Cov | Incompat Rate | Empty Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| `keyword` | 0.900 | 0.633 | 1.000 | 0.915 | 1.000 | 0.067 | 1.000 |
| `bm25` | 0.900 | 0.767 | 1.000 | 0.915 | 1.000 | 0.000 | 1.000 |
| `bm25_struct` | 1.000 | 0.567 | 1.000 | 0.977 | 1.000 | 0.000 | 1.000 |
| `bm25_struct_syn` | 1.000 | 0.533 | 1.000 | 0.977 | 0.900 | 0.000 | 1.000 |
| `capability_aware` | 1.000 | 0.567 | 1.000 | 0.993 | 0.900 | 0.000 | 1.000 |
