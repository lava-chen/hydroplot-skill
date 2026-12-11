"""Minimal runnable example for taylor-diagram-001."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import plot_taylor_diagram

OUTPUT_PATH = Path(__file__).resolve().parent / "preview.png"


def main() -> None:
    rng = np.random.default_rng(19)
    n = 500
    ref = rng.gamma(shape=1.6, scale=5.0, size=n)
    models = {
        "IMERG-Final": np.clip(0.95 * ref + rng.normal(0.1, 2.2, n), 0, None),
        "ERA5-Land": np.clip(0.85 * ref + rng.normal(0.6, 3.0, n), 0, None),
        "CHIRPS": np.clip(0.90 * ref + rng.normal(-0.4, 3.5, n), 0, None),
        "CMORPH": np.clip(1.08 * ref + rng.normal(-0.3, 4.2, n), 0, None),
        "PERSIANN": np.clip(0.76 * ref + rng.normal(0.8, 4.6, n), 0, None),
    }
    fig, _, _ = plot_taylor_diagram(ref, models, normalize=True, title="Normalized Precipitation Skill (Taylor Diagram)")
    fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
