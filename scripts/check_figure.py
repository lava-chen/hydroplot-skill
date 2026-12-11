#!/usr/bin/env python3
"""Automated technical figure verification for HydroPlot Skill (L4).

Explicitly separates:
1. `automated_checks`: Deterministic file/format/resolution/pixel heuristics.
2. `required_visual_and_scientific_checks`: Checks that MUST be performed by
   the agent/human inspecting the rendered image and underlying data.

Passing automated checks NEVER implies scientific correctness.
Zero mandatory third-party dependencies: reads PNG headers via stdlib and
enables richer pixel heuristics when Pillow + NumPy are available.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image  # type: ignore
except ImportError:
    Image = None

try:
    import numpy as np  # type: ignore
except ImportError:
    np = None

SUPPORTED_RASTER = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}
SUPPORTED_VECTOR = {".pdf", ".svg", ".eps"}


def _parse_png_metadata_stdlib(path: Path) -> tuple[int | None, int | None, float | None]:
    """Read width, height, and DPI from PNG IHDR & pHYs chunks using stdlib only."""
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None, None, None
    width, height = struct.unpack(">II", data[16:24])
    dpi: float | None = None
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        chunk_type = data[pos + 4 : pos + 8]
        chunk_data = data[pos + 8 : pos + 8 + length]
        if chunk_type == b"pHYs" and len(chunk_data) == 9:
            ppux, ppuy, unit = struct.unpack(">IIB", chunk_data)
            if unit == 1 and ppux > 0:  # meters
                dpi = round(ppux * 0.0254, 1)
        if chunk_type == b"IEND":
            break
        pos += 12 + length
    return width, height, dpi


def check_figure(
    image_path: Path,
    *,
    min_dpi: float = 200.0,
    min_width_px: int = 600,
    min_height_px: int = 400,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    warnings: list[str] = []
    errors: list[str] = []
    metrics: dict[str, Any] = {}

    if not image_path.exists():
        return {
            "path": str(image_path),
            "automated_pass": False,
            "errors": [f"File does not exist: {image_path}"],
            "warnings": [],
            "metrics": {},
            "automated_checks": [],
            "required_visual_and_scientific_checks": [],
        }

    size_bytes = image_path.stat().st_size
    ext = image_path.suffix.lower()
    metrics["file_size_bytes"] = size_bytes
    metrics["format"] = ext.lstrip(".")

    if size_bytes == 0:
        errors.append("Output file is empty (0 bytes).")
    elif size_bytes < 1024:
        warnings.append(f"Output file is unusually small ({size_bytes} bytes).")
    checks.append({"name": "non_empty_file", "passed": size_bytes > 0})

    if ext not in SUPPORTED_RASTER and ext not in SUPPORTED_VECTOR:
        errors.append(f"Unsupported figure extension '{ext}'.")
    checks.append(
        {"name": "supported_format", "passed": ext in (SUPPORTED_RASTER | SUPPORTED_VECTOR)}
    )

    if ext in SUPPORTED_RASTER and size_bytes > 0:
        width: int | None = None
        height: int | None = None
        dpi: float | None = None

        if Image is not None:
            try:
                with Image.open(image_path) as img:
                    width, height = img.size
                    dpi_info = img.info.get("dpi")
                    if isinstance(dpi_info, tuple) and len(dpi_info) >= 1:
                        dpi = round(float(dpi_info[0]), 1)
                    metrics["mode"] = img.mode

                    if np is not None:
                        rgb = img.convert("RGB")
                        arr = np.asarray(rgb, dtype=np.float32)
                        std_val = float(arr.std())
                        metrics["pixel_std"] = round(std_val, 2)
                        is_non_blank = std_val > 2.0
                        checks.append({"name": "non_blank_canvas", "passed": is_non_blank})
                        if not is_non_blank:
                            errors.append(
                                f"Image appears blank or single-color (pixel std={std_val:.2f})."
                            )

                        # Edge clipping heuristic: inspect 1px outer border vs median background
                        bg = np.median(arr[:5, :5, :], axis=(0, 1))
                        top_diff = float(np.mean(np.abs(arr[0, :, :] - bg) > 25.0))
                        bot_diff = float(np.mean(np.abs(arr[-1, :, :] - bg) > 25.0))
                        left_diff = float(np.mean(np.abs(arr[:, 0, :] - bg) > 25.0))
                        right_diff = float(np.mean(np.abs(arr[:, -1, :] - bg) > 25.0))
                        max_edge_ink = max(top_diff, bot_diff, left_diff, right_diff)
                        metrics["max_border_ink_fraction"] = round(max_edge_ink, 4)
                        if max_edge_ink > 0.05:
                            warnings.append(
                                f"Possible edge clipping detected (border ink fraction={max_edge_ink:.2%}). "
                                "Check pad_inches and bbox_inches='tight'."
                            )
            except Exception as exc:
                errors.append(f"Failed to decode raster image: {exc}")
        elif ext == ".png":
            width, height, dpi = _parse_png_metadata_stdlib(image_path)

        if width is not None and height is not None:
            metrics["width_px"] = width
            metrics["height_px"] = height
            metrics["aspect_ratio"] = round(width / max(1, height), 3)
            dim_ok = width >= min_width_px and height >= min_height_px
            checks.append({"name": "minimum_dimensions", "passed": dim_ok})
            if not dim_ok:
                warnings.append(
                    f"Image dimensions ({width}x{height}px) below recommended minimum "
                    f"({min_width_px}x{min_height_px}px) for publication figures."
                )
            if metrics["aspect_ratio"] > 4.5 or metrics["aspect_ratio"] < 0.22:
                warnings.append(
                    f"Extreme aspect ratio ({metrics['aspect_ratio']}); verify multi-panel proportions."
                )

        if dpi is not None:
            metrics["dpi"] = dpi
            dpi_ok = dpi >= min_dpi
            checks.append({"name": "minimum_dpi", "passed": dpi_ok})
            if not dpi_ok:
                warnings.append(f"DPI ({dpi}) below recommended threshold ({min_dpi}).")

    required_manual_checks = [
        "SCIENTIFIC: Verify input pairing, units, NaN handling, and exact metric definitions (e.g., KGE'09 vs KGE'12, centered RMSD in Taylor diagram).",
        "SCIENTIFIC: Verify spatial CRS/aspect ratio, symmetric zero-centered diverging colorbars for bias/error, and explicit zero-precipitation handling.",
        "VISUAL: Inspect the rendered image directly for overlapping text, clipped labels, legend legibility, consistent shared axes/colorbars, and clear scientific hierarchy.",
    ]

    return {
        "path": str(image_path),
        "automated_pass": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
        "automated_checks": checks,
        "required_visual_and_scientific_checks": required_manual_checks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Automated technical check for rendered scientific figures.")
    parser.add_argument("figure", type=Path, help="Path to rendered figure (PNG/PDF/SVG/etc.)")
    parser.add_argument("--min-dpi", type=float, default=200.0)
    parser.add_argument("--min-width", type=int, default=600)
    parser.add_argument("--min-height", type=int, default=400)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    report = check_figure(
        args.figure,
        min_dpi=args.min_dpi,
        min_width_px=args.min_width,
        min_height_px=args.min_height,
    )
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["automated_pass"] else "FAIL"
        print(f"Figure Automated Check: {status} | {report['path']}")
        print(f"Metrics: {json.dumps(report['metrics'])}")
        for err in report["errors"]:
            print(f"  [ERROR] {err}")
        for warn in report["warnings"]:
            print(f"  [WARN]  {warn}")
        print("\nMandatory Visual & Scientific Checks (NOT automated):")
        for item in report["required_visual_and_scientific_checks"]:
            print(f"  - {item}")
    return 0 if report["automated_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
