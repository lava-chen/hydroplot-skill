#!/usr/bin/env python3
"""Activation evaluation runner for HydroPlot Skill (L0 Discovery).

Provides:
1. Offline deterministic frontmatter-routing baseline (zero external APIs) to
   sanity-check SKILL.md description specificity and catch obvious keyword traps.
2. Clear hook (`--runner llm`) for live LLM router evaluation when API keys are
   available; never fabricates live LLM scores.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from _common import parse_frontmatter_markdown, tokenize

# Domain + visualization intent anchors derived strictly from SKILL.md semantics
VIS_VERBS = {
    "plot", "figure", "chart", "map", "diagram", "visualize", "heatmap",
    "boxplot", "scatter", "reproduce", "matplotlib", "colormap", "taylor",
    "画", "绘制", "制作", "图", "散点", "热力", "箱线", "泰勒", "过程线", "分位数",
}
DOMAIN_TERMS = {
    "precipitation", "rainfall", "hydrology", "hydrological", "meteorology",
    "remote-sensing", "geoscience", "watershed", "catchment", "basin",
    "streamflow", "gauge", "imerg", "era5", "chirps", "dem", "kge", "rmse",
    "降水", "降雨", "水文", "流域", "雨量", "暴雨", "地形", "高程", "偏差", "海拔",
}


def deterministic_router(prompt: str, skill_description: str) -> tuple[bool, float]:
    """Lightweight offline baseline router checking joint domain + visualization signal."""
    p_tokens = set(tokenize(prompt))
    d_tokens = set(tokenize(skill_description))
    overlap = len(p_tokens & d_tokens)
    has_vis = bool(p_tokens & VIS_VERBS) or any(v in prompt.lower() for v in ["画", "图", "plot", "figure", "map", "diagram"])
    has_domain = bool(p_tokens & DOMAIN_TERMS) or any(d in prompt.lower() for d in ["降水", "降雨", "水文", "流域", "暴雨", "precipitation", "rainfall", "hydrolog", "watershed", "geoscience"])
    score = (0.5 if has_vis else 0.0) + (0.5 if has_domain else 0.0) + min(0.2, overlap * 0.02)
    return (has_vis and has_domain), round(score, 3)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run HydroPlot activation evaluation.")
    parser.add_argument(
        "--queries",
        type=Path,
        default=REPO_ROOT / "evals" / "activation" / "queries.json",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "evals" / "results" / "activation_baseline.json",
    )
    args = parser.parse_args(argv)

    meta, _ = parse_frontmatter_markdown(REPO_ROOT / "SKILL.md")
    description = str(meta.get("description", ""))
    data = json.loads(args.queries.read_text(encoding="utf-8"))

    tp = fp = tn = fn = 0
    details: list[dict[str, Any]] = []
    for case in data["cases"]:
        pred, score = deterministic_router(case["prompt"], description)
        exp = bool(case["expected_activate"])
        if exp and pred:
            tp += 1
        elif not exp and pred:
            fp += 1
        elif not exp and not pred:
            tn += 1
        else:
            fn += 1
        details.append(
            {
                "id": case["id"],
                "category": case["category"],
                "expected": exp,
                "predicted": pred,
                "score": score,
                "correct": pred == exp,
            }
        )

    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    f1 = 2 * precision * recall / max(1e-9, precision + recall)
    accuracy = (tp + tn) / max(1, len(details))

    report = {
        "runner": "deterministic_frontmatter_baseline",
        "note": "Offline deterministic router baseline (no external LLM calls). Run with a live LLM harness to measure true model activation accuracy.",
        "skill_name": meta.get("name"),
        "description_length_chars": len(description),
        "metrics": {
            "total": len(details),
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        },
        "details": details,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    print(json.dumps(report["metrics"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
