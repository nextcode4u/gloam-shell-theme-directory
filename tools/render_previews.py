#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate packs with an existing Gloam host build and capture real UI previews."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import os
from PIL import Image, ImageDraw, ImageFont
from build_collection import ROOT, SPECS, PROFILES
from inspired_assets import SPECS as INSPIRED_SPECS
from pop_culture_assets import SPECS as POP_SPECS
from console_material_assets import SPECS as CONSOLE_SPECS
from lore_assets import SPECS as LORE_SPECS
from fandom_assets import SPECS as FANDOM_SPECS

EXTRA_SPECS = INSPIRED_SPECS | POP_SPECS | CONSOLE_SPECS | LORE_SPECS | FANDOM_SPECS
# Contributed catalog entries do not need a hard-coded generator profile.
for item in json.loads((ROOT / "catalog.json").read_text())["themes"]:
    if item["id"] not in PROFILES:
        EXTRA_SPECS.setdefault(item["id"], {"name": item["name"]})


def collection_gallery(items, columns=4):
    columns = min(columns, len(items))
    image = Image.new(
        "RGB", (256 * columns, 428 * ((len(items) + columns - 1) // columns)), "#12171d"
    )
    draw = ImageDraw.Draw(image)
    for index, (theme, preview) in enumerate(items):
        x, y = index % columns * 256, index // columns * 428
        draw.text(
            (x + 10, y + 8),
            EXTRA_SPECS.get(theme, {}).get("name", theme.title()),
            fill="white",
        )
        image.paste(preview, (x, y + 28))
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gloam", type=Path, required=True)
    parser.add_argument(
        "--only", nargs="+", choices=tuple(PROFILES) + tuple(EXTRA_SPECS)
    )
    parser.add_argument(
        "--gallery", type=Path, help="Optional combined preview destination"
    )
    parser.add_argument("--columns", type=int, choices=range(1, 7), default=4)
    args = parser.parse_args()
    build = ROOT / "build"
    sd = build / "preview-sd"
    renders = build / "renders"
    renders.mkdir(parents=True, exist_ok=True)
    objects = list((args.gloam / "build/host/check-objects").glob("*.o"))
    if not objects:
        raise SystemExit("Run tools/host-check.sh in Gloam first.")
    subprocess.run(
        [
            "cc",
            "-std=c11",
            "-D_DEFAULT_SOURCE",
            "-DHOST_PREVIEW",
            "-DFRONTEND_DECODE_PROGRESS",
            "-g",
            "-fsanitize=address,undefined",
            "-I" + str(args.gloam / "arm9/include"),
            str(ROOT / "tools/check_gloam.c"),
            *map(str, objects),
            "-o",
            str(build / "check-gloam"),
        ],
        check=True,
    )
    chosen = args.only or (tuple(PROFILES) + tuple(EXTRA_SPECS))
    for theme in chosen:
        shutil.copytree(
            ROOT / "themes" / theme,
            sd / "_nds/dsi-frontend/themes" / theme,
            dirs_exist_ok=True,
        )
    roms = sd / "roms"
    roms.mkdir(exist_ok=True)
    media = sd / "media"
    media.mkdir(exist_ok=True)
    # A valid picker fixture exercises selection skins and image previews.
    shutil.copyfile(ROOT / "themes/morrow/backgrounds/top.png", media / "Morning.png")
    for name in ["Adventure", "Homebrew", "Nintendo DS", "Puzzle"]:
        (roms / name).mkdir(exist_ok=True)
    for name in [
        "A book for a quiet afternoon.epub",
        "Coastal photographs.png",
        "Evening playlist.mp3",
        "Field notes.txt",
        "The longest title in this sample collection.nds",
    ]:
        (roms / name).touch()
    gallery = Image.new("RGB", (256 * 5, 428), "#12171d")
    draw = ImageDraw.Draw(gallery)
    starters = Image.new("RGB", (256 * 3, 428), "#12171d")
    starter_draw = ImageDraw.Draw(starters)
    inspired = []
    captured = []
    selected_gallery = Image.new(
        "RGB", (256 * min(4, len(chosen)), 428 * ((len(chosen) + 3) // 4)), "#12171d"
    )
    selected_draw = ImageDraw.Draw(selected_gallery)
    for i, id in enumerate(chosen):
        # Each process starts clean: no preference state leaks between themes.
        for state in (sd / "_nds/dsi-frontend").glob("state.*"):
            state.unlink()
        env = dict(os.environ, ASAN_OPTIONS="detect_leaks=0")
        subprocess.run(
            [str(build / "check-gloam"), str(sd), id, str(renders)], env=env, check=True
        )
        combined = Image.new("RGB", (256, 396), "#12171d")
        for screen, y in [("top", 0), ("bottom", 204)]:
            combined.paste(Image.open(renders / f"{id}-{screen}.ppm"), (0, y))
        combined.save(ROOT / "themes" / id / "preview.png", optimize=True)
        captured.append((id, combined))
        Image.open(renders / f"{id}-settings.ppm").save(
            ROOT / "themes" / id / "settings-preview.png", optimize=True
        )
        x, y = i % 4 * 256, i // 4 * 428
        selected_draw.text(
            (x + 10, y + 8),
            EXTRA_SPECS.get(id, {}).get("name", id.title()),
            fill="white",
        )
        selected_gallery.paste(combined, (x, y + 28))
        if id in EXTRA_SPECS:
            if id in INSPIRED_SPECS:
                inspired.append((id, combined))
            home = Image.new("RGB", (256, 396), "#12171d")
            home.paste(Image.open(renders / f"{id}-home-top.ppm"), (0, 0))
            home.paste(Image.open(renders / f"{id}-home-bottom.ppm"), (0, 204))
            home.save(ROOT / "themes" / id / "home-preview.png", optimize=True)
        if id in SPECS:
            draw.text((i * 256 + 10, 8), SPECS[id]["name"], fill="white")
            gallery.paste(combined, (i * 256, 32))
        elif id in ("slate", "folio", "phosphor"):
            column = ("slate", "folio", "phosphor").index(id)
            starter_draw.text((column * 256 + 10, 8), id.title(), fill="white")
            starters.paste(combined, (column * 256, 32))
    if args.gallery:
        target = ROOT / args.gallery
        target.parent.mkdir(parents=True, exist_ok=True)
        collection_gallery(captured, args.columns).save(target, optimize=True)
    elif args.only:
        selected_gallery.save(build / "selected-theme-preview.png", optimize=True)
    if not args.only:
        gallery.save(ROOT / "docs/collection-preview.png", optimize=True)
        starters.save(ROOT / "docs/starter-preview.png", optimize=True)
        collection_gallery(inspired).save(
            ROOT / "docs/inspired-preview.png", optimize=True
        )


if __name__ == "__main__":
    main()
