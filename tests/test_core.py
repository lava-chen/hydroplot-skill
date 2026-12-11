"""Core regression tests for HydroPlot Skill (runs on Python stdlib unittest or pytest)."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from _common import _fallback_yaml_load, load_taxonomy, parse_frontmatter_markdown
from add import scaffold_entry
from build_index import render_index
from check_figure import check_figure
from search import search_catalog
from validate import validate_repository


class TestHydroPlotCore(unittest.TestCase):
    def test_repository_validation_passes(self) -> None:
        report = validate_repository()
        self.assertTrue(report["valid"], f"Validation errors: {report['errors']}")
        self.assertGreaterEqual(report["catalog_count"], 12)
        self.assertEqual(report["error_count"], 0)

    def test_index_is_up_to_date(self) -> None:
        index_path = REPO_ROOT / "references" / "INDEX.md"
        self.assertTrue(index_path.exists())
        self.assertEqual(index_path.read_text(encoding="utf-8"), render_index())

    def test_skill_frontmatter_spec_compliance(self) -> None:
        meta, body = parse_frontmatter_markdown(REPO_ROOT / "SKILL.md")
        name = str(meta.get("name", ""))
        desc = str(meta.get("description", ""))
        self.assertTrue(1 <= len(name) <= 64)
        self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertTrue(20 <= len(desc) <= 1024)
        self.assertIn("scripts/search.py", body)
        self.assertIn("scripts/check_figure.py", body)

    def test_stdlib_yaml_fallback_parses_taxonomy(self) -> None:
        raw = (REPO_ROOT / "references" / "taxonomy.yaml").read_text(encoding="utf-8")
        parsed = _fallback_yaml_load(raw)
        official = load_taxonomy()
        self.assertEqual(set(parsed.keys()), set(official.keys()))
        self.assertEqual(parsed["types"], official["types"])

        skill_raw = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        skill_parsed = _fallback_yaml_load(skill_raw)
        self.assertEqual(skill_parsed["name"], "hydroplot-skill")
        self.assertGreater(len(str(skill_parsed["description"])), 50)

    def test_search_fts5_and_python_fallback_consistency(self) -> None:
        r_fts = search_catalog(
            query="台风极端降水 散点验证",
            purposes=["model-evaluation"],
            data_structures=["paired-observations"],
            top_k=3,
            use_fts5=True,
        )
        r_py = search_catalog(
            query="台风极端降水 散点验证",
            purposes=["model-evaluation"],
            data_structures=["paired-observations"],
            top_k=3,
            use_fts5=False,
        )
        self.assertEqual(r_fts["results"][0]["id"], "extreme-scatter-001")
        self.assertEqual(r_py["results"][0]["id"], "extreme-scatter-001")
        self.assertEqual(r_py["engine"], "python-bm25")
        self.assertGreater(r_fts["results"][0]["journal_weight"], 0.85)

    def test_journal_authority_weight_loaded_and_bounded(self) -> None:
        res = search_catalog(
            query="precipitation accuracy comparison",
            purposes=["product-comparison"],
            top_k=10,
        )
        by_id = {r["id"]: r for r in res["results"]}
        # Published ESSD journal (0.92) should carry higher authority weight than ESSD Preprint (0.72)
        if "error-boxplot-002" in by_id and "metric-bar-matrix-001" in by_id:
            self.assertGreater(
                by_id["error-boxplot-002"]["journal_weight"],
                by_id["metric-bar-matrix-001"]["journal_weight"],
            )

    def test_search_bilingual_synonym_expansion(self) -> None:
        res_zh = search_catalog(query="泰勒图", top_k=3)
        res_en = search_catalog(query="taylor diagram", top_k=3)
        self.assertEqual(res_zh["results"][0]["id"], "taylor-diagram-001")
        self.assertEqual(res_en["results"][0]["id"], "taylor-diagram-001")

    def test_search_incompatibility_detection_and_strict_filtering(self) -> None:
        soft = search_catalog(
            query="typhoon hourly scatter precipitation",
            data_structures=["unpaired"],
            strict=False,
            top_k=5,
        )
        sc_items = [r for r in soft["results"] if r["id"] == "extreme-scatter-001"]
        self.assertTrue(sc_items)
        self.assertTrue(sc_items[0]["incompatibilities"])

        strict = search_catalog(
            query="typhoon hourly scatter precipitation",
            data_structures=["unpaired"],
            strict=True,
            top_k=5,
        )
        self.assertNotIn("extreme-scatter-001", [r["id"] for r in strict["results"]])

    def test_search_abstains_on_unrelated_query(self) -> None:
        res = search_catalog(query="molecular docking protein folding 3D ribbon diagram", top_k=5)
        self.assertEqual(res["total_returned"], 0)

    def test_add_scaffold_in_temp_dir(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="hydroplot_test_"))
        try:
            cat_dir = tmp / "catalog"
            rec_dir = tmp / "recipes"
            cat_path, recipe_path = scaffold_entry(
                entry_id="hydrograph-001",
                title="Flood hydrograph separation",
                title_zh="洪水过程线基流分割图",
                types=["hydrograph"],
                purposes=["temporal-dynamics"],
                domains=["hydrology"],
                data_structure=["time-series-1d"],
                layout=["single-panel"],
                elements=["panel-labels"],
                capabilities=["time-series-alignment"],
                requirements=["datetime-index"],
                limitations=["unsuitable-for-high-missing-rate-without-gap-handling"],
                libraries=["matplotlib", "numpy"],
                keywords=["洪水过程线", "hydrograph"],
                catalog_dir=cat_dir,
                recipes_dir=rec_dir,
            )
            self.assertTrue(cat_path.exists())
            self.assertIsNotNone(recipe_path)
            self.assertTrue((recipe_path / "plot.py").exists())
            with self.assertRaises(FileExistsError):
                scaffold_entry(
                    entry_id="hydrograph-001",
                    title="Dup",
                    title_zh="重复",
                    types=["hydrograph"],
                    purposes=["temporal-dynamics"],
                    domains=["hydrology"],
                    data_structure=["time-series-1d"],
                    layout=["single-panel"],
                    elements=["panel-labels"],
                    capabilities=["time-series-alignment"],
                    requirements=["datetime-index"],
                    limitations=["unsuitable-for-high-missing-rate-without-gap-handling"],
                    libraries=["matplotlib", "numpy"],
                    keywords=["dup"],
                    catalog_dir=cat_dir,
                    recipes_dir=rec_dir,
                )
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_check_figure_on_verified_preview_and_missing_file(self) -> None:
        preview = REPO_ROOT / "references" / "recipes" / "extreme-scatter-001" / "preview.png"
        rep = check_figure(preview)
        self.assertTrue(rep["automated_pass"])
        self.assertGreaterEqual(rep["metrics"]["dpi"], 200.0)
        self.assertTrue(rep["required_visual_and_scientific_checks"])

        missing = check_figure(REPO_ROOT / "nonexistent_figure.png")
        self.assertFalse(missing["automated_pass"])


if __name__ == "__main__":
    unittest.main()
