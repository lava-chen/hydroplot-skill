#!/usr/bin/env python3
"""End-to-end scientific plotting evaluation harness (S00-S05 + Retrieval Control).

Supports:
- `--dry-run`: Validates task specifications, rubric structure, and generates a
  reproducible experiment manifest without invoking any paid LLM API.
- `--verify-submission <dir>`: Runs automated technical checks (`check_figure.py`)
  on submitted figures for a completed experimental run.

Live S00-S05 agent execution requires an external model/harness adapter and API
credentials; this script never fabricates model results.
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

from _common import load_yaml_file
from check_figure import check_figure


def build_experiment_manifest() -> dict[str, Any]:
    tasks_data = json.loads((REPO_ROOT / "evals" / "plotting" / "tasks.json").read_text(encoding="utf-8"))
    rubric = load_yaml_file(REPO_ROOT / "evals" / "rubrics" / "scientific_visual_rubric.yaml")

    return {
        "status": "ready_for_llm_execution",
        "executed_llm_runs": 0,
        "note": (
            "No external LLM API credentials configured in this environment. "
            "Manifest verified and ready for paired S00-S05 execution."
        ),
        "ablation_groups": tasks_data["ablation_groups"],
        "retrieval_control_groups": tasks_data["retrieval_control_groups"],
        "task_count": len(tasks_data["tasks"]),
        "tasks": [
            {
                "id": t["id"],
                "title": t["title"],
                "difficulty": t["difficulty"],
                "requires_composition": t["requires_composition"],
                "scientific_assertions_count": len(t["scientific_assertions"]),
            }
            for t in tasks_data["tasks"]
        ],
        "hard_scientific_gates": [g["id"] for g in rubric.get("hard_scientific_gates", [])],
        "visual_dimensions": [
            d["id"] for d in rubric.get("visual_quality_dimensions", {}).get("dimensions", [])
        ],
    }


def verify_submission_dir(sub_dir: Path) -> dict[str, Any]:
    figures = sorted(sub_dir.glob("*.png")) + sorted(sub_dir.glob("*.pdf"))
    reports = [check_figure(fig) for fig in figures]
    return {
        "submission_dir": str(sub_dir),
        "figures_checked": len(reports),
        "all_automated_pass": all(r["automated_pass"] for r in reports) if reports else False,
        "reports": reports,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HydroPlot end-to-end plotting eval harness.")
    parser.add_argument("--dry-run", action="store_true", help="Validate tasks & rubric and write manifest")
    parser.add_argument("--verify-submission", type=Path, help="Run automated technical checks on rendered outputs")
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "evals" / "results" / "plotting_eval_manifest.json",
    )
    args = parser.parse_args(argv)

    if args.verify_submission:
        rep = verify_submission_dir(args.verify_submission)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0 if rep["all_automated_pass"] else 1

    manifest = build_experiment_manifest()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
