#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the nine lore packs from retained, hash-verified production artwork."""
import argparse
import configparser
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image, ImageOps
from build_collection import load_tool
from build_theme_splashes import build_theme, PROFILES
from lore_assets import (
    ROOT,
    SPECS,
    COMPONENTS,
    palette,
    component,
    control,
    material,
    reading_surface,
    ambient,
    cues,
)
from theme_icons import CELLS, native_icon
from theme_typography import prepare_fonts


def configuration(theme, spec=None):
    s = spec if spec is not None else SPECS[theme]
    c = dict(zip("background surface line text muted accent ink".split(), s["colors"]))
    p = configparser.ConfigParser(interpolation=None)
    p["theme"] = {
        "version": "2",
        "name": s["name"],
        "header": s.get("header", s["name"]),
        "min_frontend": "v1.3.0",
    }
    p["colors"] = c | {
        "selection_text": c["ink"],
        "tab_text": c["ink"],
        "header_text": c["text"],
        "footer_text": c["text"],
        "header_link_text": c["text"],
    }
    p["fonts"] = {"ui": "fonts/ui.dsfont", "heading": "fonts/heading.dsfont"}
    p["layout"] = {
        "top_layout": s["layout"],
        "chrome": "full",
        "top_content_opacity": "100",
        "bottom_content_opacity": "100",
        "content_opacity": "100",
        "tabs_position": "bottom",
        "tab_style": s["tabs"],
        "tab_highlight": "skin",
        "tab_visible": "5" if s["tabs"] == "icons" else "3",
        "tab_gap": "4",
        "view": s["view"],
        "icon_size": s["size"],
        "row_padding": "2",
        "large_grid_columns": "3",
    }
    if s["layout"] == "poster":
        p["layout"].pop("tabs_position")
    if s["layout"] == "scene":
        p["layout"].pop("tabs_position")
        p["layout"].update(
            scene_cover_x="184" if theme == "death-city" else "16",
            scene_cover_y="40",
            scene_cover_width="52",
            scene_cover_height="68",
        )
    p["backgrounds"] = {
        "top": "backgrounds/top.png",
        "bottom": "backgrounds/bottom.png",
        "strength": "100",
        "top_surface": "backgrounds/material-top.png",
        "bottom_surface": "backgrounds/material-bottom.png",
    }
    p["icons"] = {"directory": "icons"}
    p["components"] = {
        "directory": "components",
        "border": "6",
        "alpha": "coverage",
        "controls": "on",
        "fill": "stretch",
        "material": "components/material.png",
        "focus_material": "components/focus-material.png",
    }
    p["audio"] = {
        "music": "sounds/loop.wav",
        "cursor": "sounds/cursor.wav",
        "confirm": "sounds/confirm.wav",
        "back": "sounds/back.wav",
    }
    p["motion"] = {
        "ambient": "motion/ambient.gtm",
        "ambient_ticks": "18",
        "focus": "off",
    }
    p["assets"] = {"prepared": "assets.gfx"}
    return p


def verify_art(theme):
    sources = json.loads((ROOT / "config/lore-art.json").read_text())["sources"]
    suffixes = (
        ("panorama", "icons", "moon")
        if theme == "death-city"
        else ("panorama", "icons")
    )
    names = [f"source/art/lore/{theme}-{suffix}.png" for suffix in suffixes]
    names.extend(SPECS[theme].get("icon_overrides", {}).values())
    names.extend(SPECS[theme].get("art_sources", []))
    for name in names:
        if (
            hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            != sources[name]["sha256"]
        ):
            raise ValueError("Unreviewed artwork: " + name)


def documentation(theme, folder, notes):
    s = SPECS[theme]
    (folder / "README.md").write_text(
        f"""# {s['name']}

An unofficial {s['inspiration']} fan theme. {s['description']}

![Gloam renderer preview](preview.png)

[Home](home-preview.png) · [Settings](settings-preview.png)

## Install

Use Gloam **1.3.0 or later**. Install through SD Setup → Themes, or copy this
folder to `/_nds/dsi-frontend/themes/{theme}/`. In Gloam, open
START → Appearance → Theme; X previews and A applies.
Choose Startup splash → Theme for the short intro. Any button skips it.

Includes separate screen illustrations, 29 fallback/category icons, 30 controls,
body and heading fonts, licensed background music, three UI cues, an ambient
accent and a prepared startup splash. Native title/app icons retain priority.
Reduced motion holds still frames. Personal appearance overrides remain available.

Tested with Gloam's host renderer, including every browser view/icon size,
long names, settings, preview/apply/cancel and Reduced motion. These previews
are not physical DSi LCD measurements. See [credits](CREDITS.md) and [music](MUSIC.md).
""",
        encoding="utf-8",
    )
    art_note = (
        "The background and icon masters were generated with the built-in image tool, "
        "visually reviewed, and prepared as raster assets for the DSi."
        if s.get("artwork") == "generated-raster"
        else "The background and icon masters are original editable vector illustrations, "
        "prepared as raster assets for the DSi."
    )
    if s.get("artwork") == "mixed-raster":
        art_note = (
            "Background illustration: **MadFanatic**, Luigi's Mansion (2025). "
            "[Artist post](https://madfanatic.tumblr.com/post/798956439345446912) · "
            "[License declaration](https://www.newgrounds.com/art/view/madfanatic/luigi-s-mansion). "
            "The artist publishes the work under **CC BY-NC-SA 3.0**. "
            "Our two background panels are cropped and resized adaptations under that same license; "
            "this also covers their appearance in previews and the splash. See ART-LICENSE.txt. "
            "Noncommercial use only. No endorsement is implied. "
            "The icon atlas was generated with the built-in image tool and prepared for the DSi. "
            "The CC0 statement below applies to project-held icon, control and UI-cue rights, "
            "and expressly excludes MadFanatic's illustration and its adaptations."
        )
    (folder / "CREDITS.md").write_text(
        f"""# {s['name']} — credits

Unofficial {s['inspiration']} fan interpretation by nextcode4u / Gloam project
(agent-assisted). No affiliation or endorsement is implied.

## Artwork

{art_note} Retained masters and SHA-256 hashes are under
`source/art/lore/` and `config/lore-art.json`.
No game rips, television frames or franchise audio are included. Franchise names,
characters and underlying rights remain with their owners. CC0-1.0 applies only
to project-held rights in the new artwork and UI cues, not franchise rights:
https://creativecommons.org/publicdomain/zero/1.0/

Reference scope: {s['scope']}

Visual references: {s['reference_url']}
Reference images are not included in this pack.

`tools/lore_assets.py` authors the {s['style']} controls and bounded animation.
`tools/build_lore_collection.py` prepares the pack. Code/configuration are
GPL-3.0-or-later; see the repository LICENSE. Normal rebuilds need no image service.

## Fonts

{chr(10).join(notes)}

Full OFL notices are in fonts/LICENSE.txt. Immutable source revisions and hashes
are recorded in config/theme-fonts.json in the source repository.

## Music

An independent licensed recording, not the franchise soundtrack. MUSIC.md and
MUSIC-LICENSE.txt retain the artist, source and adaptation notice. UI cues are
original synthesized effects. The splash uses retained artwork and has no audio.
""",
        encoding="utf-8",
    )


def icon_crop_boxes(spec, size):
    """Validate source-space crops before Pillow can silently pad outside art."""
    width, height = size
    boxes = spec.get("icon_boxes")
    if boxes is None:
        return [
            (
                x * width // 4,
                y * height // 4,
                (x + 1) * width // 4,
                (y + 1) * height // 4,
            )
            for y in range(4)
            for x in range(4)
        ]
    if not isinstance(boxes, list) or len(boxes) != 16:
        raise ValueError("Icon atlas needs exactly sixteen crop rectangles")
    for box in boxes:
        if (
            not isinstance(box, list)
            or len(box) != 4
            or any(type(value) is not int for value in box)
        ):
            raise ValueError("Icon crops need four integer coordinates")
        x0, y0, x1, y1 = box
        if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
            raise ValueError("Icon crop falls outside its retained atlas")
    return boxes


def build(theme, gloam, download=False):
    verify_art(theme)
    folder = ROOT / "themes" / theme
    for name in ("backgrounds", "icons", "components", "fonts", "sounds", "motion"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    with Image.open(ROOT / f"source/art/lore/{theme}-panorama.png") as master:
        half = master.height // 2
        for screen, bounds in [
            ("top", (0, 0, master.width, half)),
            ("bottom", (0, half, master.width, master.height)),
        ]:
            ImageOps.fit(
                master.crop(bounds).convert("RGB"),
                (256, 192),
                method=Image.Resampling.LANCZOS,
            ).save(folder / f"backgrounds/{screen}.png", optimize=True)
            reading_surface(theme, screen).save(
                folder / f"backgrounds/material-{screen}.png", optimize=True
            )
    overrides = {}
    for role, source in SPECS[theme].get("icon_overrides", {}).items():
        if role not in CELLS:
            raise ValueError("Unknown icon override role: " + role)
        with Image.open(ROOT / source) as artwork:
            overrides[CELLS[role]] = native_icon(artwork)
    with Image.open(ROOT / f"source/art/lore/{theme}-icons.png") as master:
        master = master.convert("RGBA")
        boxes = icon_crop_boxes(SPECS[theme], master.size)
        for name, index in CELLS.items():
            tile = master.crop(boxes[index])
            image = overrides[index].copy() if index in overrides else native_icon(tile)
            if name == "missing":
                from PIL import ImageDraw

                d = ImageDraw.Draw(image)
                d.ellipse((21, 21, 31, 31), fill="#a83445", outline="#fff6dc")
                d.line((24, 24, 28, 28), fill="white", width=2)
                d.line((28, 24, 24, 28), fill="white", width=2)
            image.save(folder / f"icons/{name}.png", optimize=True)
    for name in COMPONENTS:
        (
            component(theme, name) if name in COMPONENTS[:10] else control(theme, name)
        ).save(folder / f"components/{name}.png", optimize=True)
    for focused, name in [(False, "material"), (True, "focus-material")]:
        material(theme, focused).save(folder / f"components/{name}.png", optimize=True)
    with (folder / "theme.ini").open("w") as stream:
        configuration(theme).write(stream, space_around_delimiters=False)
    fonts = load_tool(gloam / "tools/pack_theme_font.py", "lore_fonts")
    notes = prepare_fonts(
        theme, folder, fonts, {}, Path("/usr/share/fonts/truetype/dejavu"), download
    )
    packer = load_tool(gloam / "tools/pack_theme_assets.py", "lore_graphics")
    frames = [packer.sprite(ambient(theme, frame)) for frame in range(8)]
    (folder / "motion/ambient.gtm").write_bytes(
        b"GLMFX001" + bytes([8, 32, 32, 0, 0, 0, 0, 0]) + b"".join(frames)
    )
    cues(theme, folder / "sounds")
    source = ROOT / "themes" / SPECS[theme]["music_source"]
    for name in ("sounds/loop.wav", "MUSIC.md", "MUSIC-LICENSE.txt"):
        shutil.copyfile(source / name, folder / name)
    music_note = folder / "MUSIC.md"
    old_name = json.loads((ROOT / "catalog.json").read_text())["themes"]
    old_name = next(
        item["name"] for item in old_name if item["id"] == SPECS[theme]["music_source"]
    )
    music_note.write_text(
        music_note.read_text().replace(old_name, SPECS[theme]["name"])
    )
    (folder / "assets.gfx").write_bytes(packer.pack(folder))
    s = SPECS[theme]
    PROFILES[theme] = (*s["splash"], s["colors"][0], s["colors"][3])
    (folder / "splash.gsp").write_bytes(
        build_theme(
            ROOT,
            folder,
            font_dir=Path("/usr/share/fonts/truetype/dejavu"),
            download=download,
        )
    )
    documentation(theme, folder, notes)
    print(
        theme,
        "built",
        (folder / "assets.gfx").stat().st_size,
        "graphics bytes",
        flush=True,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gloam", type=Path, required=True)
    p.add_argument("--theme", choices=tuple(SPECS), action="append")
    p.add_argument("--download-fonts", action="store_true")
    args = p.parse_args()
    for theme in args.theme or SPECS:
        build(theme, args.gloam.resolve(), args.download_fonts)


if __name__ == "__main__":
    main()
