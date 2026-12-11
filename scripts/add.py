#!/usr/bin/env python3
"""Scaffold a new HydroPlot knowledge unit (catalog entry + recipe template)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _common import CATALOG_DIR, RECIPES_DIR, TAXONOMY_PATH, ensure_list, load_taxonomy

ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-[0-9]{3}$")


def _yaml_list(items: list[str], indent: int = 2) -> str:
    pad = " " * indent
    return "\n".join(f"{pad}- {item}" for item in items)


def scaffold_entry(
    *,
    entry_id: str,
    title: str,
    title_zh: str,
    types: list[str],
    purposes: list[str],
    domains: list[str],
    data_structure: list[str],
    layout: list[str],
    elements: list[str],
    capabilities: list[str],
    requirements: list[str],
    limitations: list[str],
    libraries: list[str],
    keywords: list[str],
    source_license: str = "MIT (HydroPlot original reference template)",
    create_recipe_stub: bool = True,
    catalog_dir: Path = CATALOG_DIR,
    recipes_dir: Path = RECIPES_DIR,
    taxonomy_path: Path = TAXONOMY_PATH,
) -> tuple[Path, Path | None]:
    if not ID_PATTERN.match(entry_id):
        raise ValueError(
            f"Invalid ID '{entry_id}': expected lowercase kebab-case ending with -NNN (e.g. hydrograph-001)"
        )

    taxonomy = load_taxonomy(taxonomy_path)
    checks = {
        "types": types,
        "purposes": purposes,
        "domains": domains,
        "data_structure": data_structure,
        "layout": layout,
        "elements": elements,
        "capabilities": capabilities,
        "requirements": requirements,
        "limitations": limitations,
        "libraries": libraries,
    }
    for field, values in checks.items():
        allowed = set(ensure_list(taxonomy.get(field)))
        for val in values:
            if val not in allowed:
                raise ValueError(
                    f"Unknown term '{val}' for '{field}'. Add it to references/taxonomy.yaml first."
                )

    catalog_path = catalog_dir / f"{entry_id}.md"
    if catalog_path.exists():
        raise FileExistsError(f"Catalog entry already exists: {catalog_path}")

    recipe_rel = f"recipes/{entry_id}/plot.py" if create_recipe_stub else ""

    catalog_content = f"""---
id: {entry_id}
title: {title}
title_zh: {title_zh}

types:
{_yaml_list(types)}

purposes:
{_yaml_list(purposes)}

domains:
{_yaml_list(domains)}

data_structure:
{_yaml_list(data_structure)}

layout:
{_yaml_list(layout)}

elements:
{_yaml_list(elements)}

capabilities:
{_yaml_list(capabilities)}

requirements:
{_yaml_list(requirements)}

limitations:
{_yaml_list(limitations)}

libraries:
{_yaml_list(libraries)}

keywords:
{_yaml_list(keywords)}

source:
  title: ""
  authors: ""
  journal: ""
  year: ""
  doi: ""
  url: ""
  figure_number: ""
  license: "{source_license}"
  implementation_origin: "project-authored-template"

image: ""
recipe: "{recipe_rel}"

recipe_status: pending
---

## 1. Scientific Problem Addressed
<!-- Describe the core hydrology/meteorology/geoscience research question. -->

## 2. Why This Visual Encoding
<!-- Explain why this chart form fits the data structure and scientific goal. -->

## 3. Data-to-Visual Mapping
<!-- Document exact variable-to-channel mappings (x, y, color, size, panels). -->

## 4. Layout, Typography, Color & Hierarchy
<!-- Note inferred visual parameters vs. project-authored defaults. -->

## 5. Key Algorithms & Implementation Notes
<!-- Document exact metric definitions, KDE/binning/projection rules. -->

## 6. Reusable Domain Experience
<!-- Capture non-obvious scientific plotting practices worth reusing. -->

## 7. Failure Modes & Unsuitable Scenarios
<!-- Explicitly list when NOT to use this template and common mistakes. -->

## 8. Alternatives & Trade-offs
<!-- Compare with adjacent chart types for the same scientific question. -->
"""
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.write_text(catalog_content, encoding="utf-8")

    recipe_dir: Path | None = None
    if create_recipe_stub:
        recipe_dir = recipes_dir / entry_id
        recipe_dir.mkdir(parents=True, exist_ok=True)
        fn_name = "plot_" + entry_id.rsplit("-", 1)[0].replace("-", "_")

        (recipe_dir / "README.md").write_text(
            f"# {entry_id}: {title}\n\n"
            f"- **Status**: `pending` (implement `plot.py`, run `example.py`, verify `preview.png` before promoting to `verified`)\n"
            f"- **Catalog**: `references/catalog/{entry_id}.md`\n\n"
            "## Input Data Contract\n"
            "- Document array shapes, units, NaN handling, and required dependencies.\n",
            encoding="utf-8",
        )
        (recipe_dir / "plot.py").write_text(
            f'"""Parameterized plotting recipe for {entry_id}: {title}."""\n\n'
            "from __future__ import annotations\n\n"
            f"def {fn_name}(data, *, ax=None, **kwargs):\n"
            '    """Implement reusable scientific plotting function.\n\n'
            "    Returns (fig, ax, metrics_dict).\n"
            '    """\n'
            '    raise NotImplementedError("Recipe not yet implemented.")\n',
            encoding="utf-8",
        )
        (recipe_dir / "example.py").write_text(
            f'"""Minimal runnable example generating preview.png for {entry_id}."""\n\n'
            "from __future__ import annotations\n\n"
            "from pathlib import Path\n\n"
            'OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"\n\n'
            "def main() -> None:\n"
            '    raise NotImplementedError("Add synthetic benchmark data and save preview.png.")\n\n'
            'if __name__ == "__main__":\n'
            "    main()\n",
            encoding="utf-8",
        )

    return catalog_path, recipe_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Add a new HydroPlot knowledge unit.")
    parser.add_argument("--id", dest="entry_id", required=True, help="Unique ID, e.g. hydrograph-001")
    parser.add_argument("--title", required=True, help="English title")
    parser.add_argument("--title-zh", required=True, help="Chinese title")
    parser.add_argument("--types", nargs="+", required=True)
    parser.add_argument("--purposes", nargs="+", required=True)
    parser.add_argument("--domains", nargs="+", required=True)
    parser.add_argument("--data", dest="data_structure", nargs="+", required=True)
    parser.add_argument("--layout", nargs="+", default=["single-panel"])
    parser.add_argument("--elements", nargs="+", default=["panel-labels"])
    parser.add_argument("--capabilities", nargs="+", required=True)
    parser.add_argument("--requirements", nargs="+", default=["consistent-units"])
    parser.add_argument("--limitations", nargs="+", default=["unsuitable-for-unpaired-data"])
    parser.add_argument("--libraries", nargs="+", default=["matplotlib", "numpy"])
    parser.add_argument("--keywords", nargs="+", required=True)
    parser.add_argument("--license", dest="source_license", default="MIT (HydroPlot original reference template)")
    parser.add_argument("--no-recipe", action="store_true", help="Create catalog entry only (pending recipe)")
    args = parser.parse_args(argv)

    cat_path, rec_dir = scaffold_entry(
        entry_id=args.entry_id,
        title=args.title,
        title_zh=args.title_zh,
        types=args.types,
        purposes=args.purposes,
        domains=args.domains,
        data_structure=args.data_structure,
        layout=args.layout,
        elements=args.elements,
        capabilities=args.capabilities,
        requirements=args.requirements,
        limitations=args.limitations,
        libraries=args.libraries,
        keywords=args.keywords,
        source_license=args.source_license,
        create_recipe_stub=not args.no_recipe,
    )
    print(f"Created catalog: {cat_path}")
    if rec_dir:
        print(f"Created recipe scaffold: {rec_dir}")
    print("Next steps: fill in catalog analysis, implement recipe, run validate.py and build_index.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
