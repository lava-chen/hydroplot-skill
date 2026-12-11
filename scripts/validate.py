#!/usr/bin/env python3
"""Validate HydroPlot Skill catalog entries, taxonomy alignment, paths, and status."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _common import (
    CATALOG_DIR,
    REFERENCES_DIR,
    REPO_ROOT,
    TAXONOMY_PATH,
    ensure_list,
    load_all_catalog_entries,
    load_taxonomy,
)

ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-[0-9]{3}$")

REQUIRED_FIELDS = [
    "id",
    "title",
    "title_zh",
    "types",
    "purposes",
    "domains",
    "data_structure",
    "layout",
    "elements",
    "capabilities",
    "requirements",
    "limitations",
    "libraries",
    "keywords",
    "source",
    "recipe_status",
]

TAXONOMY_FIELD_MAP = {
    "types": "types",
    "purposes": "purposes",
    "domains": "domains",
    "data_structure": "data_structure",
    "layout": "layout",
    "elements": "elements",
    "capabilities": "capabilities",
    "requirements": "requirements",
    "limitations": "limitations",
    "libraries": "libraries",
}

REQUIRED_BODY_HEADINGS = [
    "## 1.",
    "## 2.",
    "## 3.",
]


def validate_repository(
    catalog_dir: Path = CATALOG_DIR,
    taxonomy_path: Path = TAXONOMY_PATH,
    references_dir: Path = REFERENCES_DIR,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    taxonomy = load_taxonomy(taxonomy_path)
    valid_statuses = set(ensure_list(taxonomy.get("recipe_statuses"))) or {
        "pending",
        "implemented",
        "verified",
    }

    entries = load_all_catalog_entries(catalog_dir)
    seen_ids: set[str] = set()
    seen_titles: set[str] = set()
    seen_dois: set[str] = set()

    for entry in entries:
        cat_path = Path(entry["_abs_path"])
        rel = entry["_catalog_path"]
        eid = str(entry.get("id") or "")

        # 1. Required fields
        for field in REQUIRED_FIELDS:
            if field not in entry or entry[field] is None:
                errors.append(f"[{rel}] Missing required field: '{field}'")

        # 2. ID format and filename consistency
        if eid:
            if not ID_PATTERN.match(eid):
                errors.append(
                    f"[{rel}] Invalid ID '{eid}' (expected lowercase kebab-case ending in -NNN)"
                )
            if cat_path.stem != eid:
                errors.append(
                    f"[{rel}] Filename stem '{cat_path.stem}' does not match id '{eid}'"
                )
            if eid in seen_ids:
                errors.append(f"[{rel}] Duplicate ID detected: '{eid}'")
            seen_ids.add(eid)

        # 3. Duplicate title / DOI check
        title_norm = str(entry.get("title") or "").strip().lower()
        if title_norm:
            if title_norm in seen_titles:
                warnings.append(f"[{rel}] Duplicate English title: '{entry.get('title')}'")
            seen_titles.add(title_norm)

        source = entry.get("source")
        if isinstance(source, dict):
            doi = str(source.get("doi") or "").strip().lower()
            fig_num = str(source.get("figure_number") or "").strip().lower()
            if doi:
                doi_fig_key = f"{doi}#{fig_num}" if fig_num else doi
                if doi_fig_key in seen_dois:
                    warnings.append(
                        f"[{rel}] Duplicate (DOI, figure_number) '{doi_fig_key}' across catalog entries"
                    )
                seen_dois.add(doi_fig_key)
            lic = str(source.get("license") or "").strip()
            if not lic:
                errors.append(
                    f"[{rel}] Missing 'source.license' (explicit license or origin statement required)"
                )
        else:
            errors.append(f"[{rel}] 'source' must be a YAML mapping")

        # 4. Controlled vocabulary alignment
        for field, tax_key in TAXONOMY_FIELD_MAP.items():
            allowed = set(ensure_list(taxonomy.get(tax_key)))
            vals = ensure_list(entry.get(field))
            if not vals:
                errors.append(f"[{rel}] Field '{field}' must contain at least one value")
            for val in vals:
                if val not in allowed:
                    errors.append(
                        f"[{rel}] Unknown term '{val}' in '{field}' (not in taxonomy.yaml:{tax_key})"
                    )

        # 5. Recipe status & file path integrity
        status = str(entry.get("recipe_status") or "").lower()
        if status not in valid_statuses:
            errors.append(f"[{rel}] Invalid recipe_status '{status}'")

        image_rel = entry.get("image")
        if image_rel:
            img_path = references_dir / str(image_rel)
            if not img_path.exists():
                errors.append(f"[{rel}] Referenced image does not exist: {image_rel}")

        recipe_rel = entry.get("recipe")
        if recipe_rel:
            recipe_path = references_dir / str(recipe_rel)
            if not recipe_path.exists():
                errors.append(f"[{rel}] Referenced recipe does not exist: {recipe_rel}")
            else:
                recipe_dir = recipe_path.parent
                if status in ("implemented", "verified"):
                    if not (recipe_dir / "example.py").exists():
                        errors.append(
                            f"[{rel}] Status '{status}' requires {recipe_dir.name}/example.py"
                        )
                    if not (recipe_dir / "README.md").exists():
                        warnings.append(
                            f"[{rel}] Missing {recipe_dir.name}/README.md"
                        )
                if status == "verified":
                    if not (recipe_dir / "preview.png").exists():
                        errors.append(
                            f"[{rel}] Status 'verified' requires rendered preview.png in {recipe_dir.name}/"
                        )
        elif status in ("implemented", "verified"):
            errors.append(f"[{rel}] Status '{status}' requires a 'recipe' path")

        # 6. Markdown body sanity check
        body = str(entry.get("_body") or "")
        for heading in REQUIRED_BODY_HEADINGS:
            if heading not in body:
                warnings.append(f"[{rel}] Body missing expected section prefix '{heading}'")

    # 7. Check SKILL.md frontmatter compliance
    skill_md = REPO_ROOT / "SKILL.md"
    if not skill_md.exists():
        errors.append("[SKILL.md] Missing root SKILL.md")
    else:
        text = skill_md.read_text(encoding="utf-8")
        if not text.startswith("---"):
            errors.append("[SKILL.md] Missing YAML frontmatter")
        else:
            parts = text.split("---", 2)
            if len(parts) < 3:
                errors.append("[SKILL.md] Unclosed YAML frontmatter")

    return {
        "valid": len(errors) == 0,
        "catalog_count": len(entries),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate HydroPlot Skill knowledge base.")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    report = validate_repository()
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status_str = "PASS" if report["valid"] else "FAIL"
        print(
            f"HydroPlot Validation: {status_str} | "
            f"entries={report['catalog_count']} | "
            f"errors={report['error_count']} | "
            f"warnings={report['warning_count']}"
        )
        for err in report["errors"]:
            print(f"  [ERROR] {err}")
        for warn in report["warnings"]:
            print(f"  [WARN]  {warn}")
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
