#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Find transparent gaps in a generated atlas and record sixteen source crops.

This only measures the retained PNG. It never paints, erases or redraws artwork.
Review the native icons after applying crops; generated spacing is approximate.
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def gaps(mask, axis):
    length = mask.shape[axis]
    occupancy = mask.sum(axis=1 - axis)
    # Favor a narrow transparent corridor rather than one lucky empty scanline.
    smoothed = np.convolve(occupancy, np.ones(5) / 5, mode="same")
    cuts = [0]
    for division in range(1, 4):
        target = division * length / 4
        radius = length / 4 * 0.22
        candidates = np.arange(
            max(cuts[-1] + 1, int(target - radius)),
            min(length - 1, int(target + radius)) + 1,
        )
        scores = smoothed[candidates] + np.abs(candidates - target) * 0.01
        cuts.append(int(candidates[int(np.argmin(scores))]))
    return cuts + [length]


def boxes(image):
    alpha = np.asarray(image.convert("RGBA"))[:, :, 3] >= 160
    rows = gaps(alpha, 0)
    result = []
    for y0, y1 in zip(rows, rows[1:]):
        columns = gaps(alpha[y0:y1], 1)
        result.extend([x0, y0, x1, y1] for x0, x1 in zip(columns, columns[1:]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--theme", action="append", help="Theme ID; defaults to generated-raster packs"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Save reviewed candidates to config/lore-themes.json",
    )
    args = parser.parse_args()
    path = ROOT / "config/lore-themes.json"
    data = json.loads(path.read_text())
    for theme, spec in data["themes"].items():
        if args.theme and theme not in args.theme:
            continue
        if spec.get("artwork") not in ("generated-raster", "mixed-raster"):
            continue
        with Image.open(ROOT / f"source/art/lore/{theme}-icons.png") as image:
            crops = boxes(image)
        print(theme + ": " + json.dumps(crops), flush=True)
        if args.apply:
            spec["icon_boxes"] = crops
    if args.apply:
        text = json.dumps(data, ensure_ascii=False, indent=2)
        # One rectangle per line keeps the source-coordinate table reviewable.
        text = re.sub(
            r"\[\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\]", r"[\1, \2, \3, \4]", text
        )
        path.write_text(text + "\n")


if __name__ == "__main__":
    main()
