"""Scientific invariant tests for HydroPlot plotting recipes.

Skipped gracefully if optional plotting dependencies (matplotlib/numpy) are absent.
"""

from __future__ import annotations

import importlib.util
import math
import unittest
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    HAS_PLOTTING = True
except ImportError:
    HAS_PLOTTING = False

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_recipe(recipe_id: str):
    path = REPO_ROOT / "references" / "recipes" / recipe_id / "plot.py"
    spec = importlib.util.spec_from_file_location(recipe_id.replace("-", "_"), path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@unittest.skipUnless(HAS_PLOTTING, "Optional plotting dependencies (matplotlib, numpy) not installed")
class TestRecipeScientificInvariants(unittest.TestCase):
    def test_taylor_law_of_cosines_and_negative_corr_semicircle(self) -> None:
        mod = _load_recipe("taylor-diagram-001")
        rng = np.random.default_rng(1)
        ref = rng.normal(10.0, 3.0, 200)
        pos_mod = ref * 0.9 + rng.normal(0.5, 1.0, 200)
        neg_mod = -0.6 * ref + rng.normal(20.0, 2.0, 200)

        s = mod.compute_taylor_stats(ref, pos_mod, normalize=False)
        law_rhs = math.sqrt(
            max(0.0, s["std_ref"] ** 2 + s["std_mod"] ** 2 - 2 * s["std_ref"] * s["std_mod"] * s["corr"])
        )
        self.assertAlmostEqual(s["crmsd"], law_rhs, places=10)

        fig, ax, stats = mod.plot_taylor_diagram(ref, {"Pos": pos_mod, "Neg": neg_mod}, normalize=True)
        self.assertEqual(ax.get_thetamax(), 180)
        self.assertLess(stats["Neg"]["corr"], 0.0)
        plt.close(fig)

    def test_extreme_scatter_pairwise_nan_and_perfect_metrics(self) -> None:
        mod = _load_recipe("extreme-scatter-001")
        obs = np.array([1.0, 2.0, 3.0, 4.0, np.nan, 5.0])
        pred = np.array([1.0, 2.0, 3.0, 4.0, 99.0, 5.0])
        m = mod.compute_storm_scatter_metrics(obs, pred)
        self.assertEqual(m["n"], 5.0)
        self.assertAlmostEqual(m["cc"], 1.0, places=10)
        self.assertAlmostEqual(m["rmse"], 0.0, places=10)
        self.assertAlmostEqual(m["bias_pct"], 0.0, places=10)

    def test_zero_precipitation_dry_fraction_accounting(self) -> None:
        mod = _load_recipe("precip-cdf-quantile-001")
        obs = np.concatenate([np.zeros(60), np.linspace(0.5, 50.0, 40)])
        prod = np.concatenate([np.zeros(40), np.linspace(0.2, 40.0, 60)])
        fig, _, m = mod.plot_precip_cdf_quantile(obs, {"Prod": prod}, wet_threshold=0.1)
        self.assertAlmostEqual(m["Observed"]["dry_fraction"], 0.60, places=6)
        self.assertAlmostEqual(m["Prod"]["dry_fraction"], 0.40, places=6)
        plt.close(fig)


if __name__ == "__main__":
    unittest.main()
