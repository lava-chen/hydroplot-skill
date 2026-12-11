#!/usr/bin/env python3
"""Run deterministic retrieval ablation benchmark across 5 search modes.

Evaluates on separated dev and held-out test query sets:
- Recall@K
- Precision@K
- MRR@K
- nDCG@K
- Required Capability Coverage
- Incompatible Candidate Rate
- Empty-Query Abstention Accuracy
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from search import search_catalog

MODES = ["keyword", "bm25", "bm25_struct", "bm25_struct_syn", "capability_aware"]


def _dcg(rels: list[int]) -> float:
    return sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(rels))


def evaluate_split(queries_path: Path, *, top_k: int = 3) -> dict[str, Any]:
    data = json.loads(queries_path.read_text(encoding="utf-8"))
    queries = data["queries"]
    mode_reports: dict[str, Any] = {}

    for mode in MODES:
        recalls: list[float] = []
        precisions: list[float] = []
        mrrs: list[float] = []
        ndcgs: list[float] = []
        cap_coverages: list[float] = []
        incompat_rates: list[float] = []
        empty_abstentions: list[float] = []

        for q in queries:
            resp = search_catalog(
                query=q.get("query", ""),
                purposes=q.get("purposes") or [],
                data_structures=q.get("data_structures") or [],
                capabilities=q.get("capabilities") or [],
                top_k=top_k,
                mode=mode,
            )
            results = resp["results"]
            returned_ids = [r["id"] for r in results]
            relevant_map: dict[str, int] = q.get("relevant") or {}

            if not relevant_map:
                # Out-of-scope query: ideal behavior is returning 0 candidates
                empty_abstentions.append(1.0 if len(returned_ids) == 0 else 0.0)
                continue

            hits = [rid for rid in returned_ids if rid in relevant_map]
            recalls.append(len(hits) / len(relevant_map))
            precisions.append(len(hits) / max(1, len(returned_ids)))

            rr = 0.0
            for idx, rid in enumerate(returned_ids, start=1):
                if rid in relevant_map:
                    rr = 1.0 / idx
                    break
            mrrs.append(rr)

            rels = [relevant_map.get(rid, 0) for rid in returned_ids]
            ideal_rels = sorted(relevant_map.values(), reverse=True)[:top_k]
            idcg = _dcg(ideal_rels)
            ndcgs.append(_dcg(rels) / idcg if idcg > 0 else 0.0)

            req_caps = q.get("capabilities") or []
            if req_caps and results:
                top1_ratio = results[0]["capability_coverage"]["ratio"]
                cap_coverages.append(float(top1_ratio or 0.0))

            if results:
                incompat_cnt = sum(1 for r in results if r["incompatibilities"])
                incompat_rates.append(incompat_cnt / len(results))
            else:
                incompat_rates.append(0.0)

        def _avg(xs: list[float]) -> float:
            return round(sum(xs) / len(xs), 4) if xs else 0.0

        mode_reports[mode] = {
            "n_non_empty_queries": len(recalls),
            "n_empty_queries": len(empty_abstentions),
            f"recall@{top_k}": _avg(recalls),
            f"precision@{top_k}": _avg(precisions),
            f"mrr@{top_k}": _avg(mrrs),
            f"ndcg@{top_k}": _avg(ndcgs),
            "top1_capability_coverage": _avg(cap_coverages),
            "incompatible_candidate_rate": _avg(incompat_rates),
            "empty_abstention_acc": _avg(empty_abstentions),
        }

    return {
        "split": data.get("split", queries_path.stem),
        "top_k": top_k,
        "modes": mode_reports,
    }


def _render_markdown(dev_rep: dict[str, Any], test_rep: dict[str, Any]) -> str:
    k = test_rep["top_k"]
    lines = [
        "# Retrieval Ablation Benchmark Results",
        "",
        "Executed deterministically via `python evals/runners/run_retrieval_eval.py` against the local catalog.",
        "",
        f"## Held-Out Test Split (`test_queries.json`, K={k})",
        "",
        f"| Mode | Recall@{k} | Precision@{k} | MRR@{k} | nDCG@{k} | Top-1 Cap Cov | Incompat Rate | Empty Abstain |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode in MODES:
        m = test_rep["modes"][mode]
        lines.append(
            f"| `{mode}` | {m[f'recall@{k}']:.3f} | {m[f'precision@{k}']:.3f} | "
            f"{m[f'mrr@{k}']:.3f} | {m[f'ndcg@{k}']:.3f} | "
            f"{m['top1_capability_coverage']:.3f} | {m['incompatible_candidate_rate']:.3f} | "
            f"{m['empty_abstention_acc']:.3f} |"
        )

    lines.extend(
        [
            "",
            f"## Dev Split (`dev_queries.json`, K={k})",
            "",
            f"| Mode | Recall@{k} | Precision@{k} | MRR@{k} | nDCG@{k} | Top-1 Cap Cov | Incompat Rate | Empty Abstain |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for mode in MODES:
        m = dev_rep["modes"][mode]
        lines.append(
            f"| `{mode}` | {m[f'recall@{k}']:.3f} | {m[f'precision@{k}']:.3f} | "
            f"{m[f'mrr@{k}']:.3f} | {m[f'ndcg@{k}']:.3f} | "
            f"{m['top1_capability_coverage']:.3f} | {m['incompatible_candidate_rate']:.3f} | "
            f"{m['empty_abstention_acc']:.3f} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run HydroPlot retrieval ablation benchmark.")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "evals" / "results")
    args = parser.parse_args(argv)

    dev_rep = evaluate_split(REPO_ROOT / "evals" / "retrieval" / "dev_queries.json", top_k=args.top_k)
    test_rep = evaluate_split(REPO_ROOT / "evals" / "retrieval" / "test_queries.json", top_k=args.top_k)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    payload = {"dev": dev_rep, "test": test_rep}
    json_path = args.out_dir / "retrieval_benchmark.json"
    md_path = args.out_dir / "retrieval_summary.md"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(_render_markdown(dev_rep, test_rep), encoding="utf-8")
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print("\n" + md_path.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
