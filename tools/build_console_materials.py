#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build console and sculpted-material themes from reviewed retained masters."""

import argparse
import configparser
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from build_collection import load_tool
from build_theme_splashes import build_theme
from console_material_assets import (
    ROOT,
    SPECS,
    COMPONENTS,
    palette,
    skin,
    control,
    material,
    reading_surface,
    ambient,
    cues,
)
from prepare_theme_music import verify as verify_music
from theme_icons import CELLS, native_icon
from console_folder_icons import PACKS, build_folders
from theme_typography import prepare_fonts

ART = ROOT / "source/art/console-materials"


def font_profiles():
    path = ROOT / "config/theme-fonts.json"
    manifest = json.loads(path.read_text())
    for theme, s in SPECS.items():
        roles = {}
        for role in ("body", "heading"):
            candidates = [
                (source_role, settings)
                for source_theme, pair in manifest["themes"].items()
                if source_theme not in SPECS
                for source_role, settings in pair.items()
                if settings["family"] == s[role]
            ]
            matching = [
                settings for source_role, settings in candidates if source_role == role
            ]
            if matching:
                # Reuse a face's checked envelope, including Latin-1 accents.
                original = dict(max(matching, key=lambda item: item["size"]))
            else:
                original = dict(candidates[0][1])
                original.update(
                    size=10 if role == "body" else 13,
                    baseline=10 if role == "body" else 14,
                    height=12 if role == "body" else 16,
                    edge_shift=2,
                )
            roles[role] = original
        manifest["themes"][theme] = roles
    path.write_text(json.dumps(manifest, indent=2) + "\n")


def verify_art(theme):
    records = json.loads((ROOT / "config/console-material-art.json").read_text())[
        "sources"
    ]
    for suffix in ("panorama", "icons"):
        relative = f"source/art/console-materials/{theme}-{suffix}.png"
        if (
            relative not in records
            or hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
            != records[relative]["sha256"]
        ):
            raise ValueError("Missing or changed reviewed artwork: " + relative)


def artwork(theme, folder):
    with Image.open(ART / f"{theme}-panorama.png") as image:
        half = image.height // 2
        for screen, y in [("top", 0), ("bottom", half)]:
            ImageOps.fit(
                image.crop((0, y, image.width, y + half)).convert("RGB"),
                (256, 192),
                method=Image.Resampling.LANCZOS,
            ).save(folder / "backgrounds" / f"{screen}.png", optimize=True)
    with Image.open(ART / f"{theme}-icons.png") as image:
        image = image.convert("RGBA")
        if image.getchannel("A").getextrema()[0] != 0:
            raise ValueError("Icon atlas must retain transparent space: " + theme)
        for name, index in CELLS.items():
            x, y = index % 4, index // 4
            icon = native_icon(
                image.crop(
                    (
                        round(x * image.width / 4),
                        round(y * image.height / 4),
                        round((x + 1) * image.width / 4),
                        round((y + 1) * image.height / 4),
                    )
                )
            )
            if name == "missing":
                d = ImageDraw.Draw(icon)
                d.ellipse((22, 22, 31, 31), fill="#ad344c", outline="#fff6dd")
                d.line((25, 25, 28, 28), fill="#fff6dd")
                d.line((28, 25, 25, 28), fill="#fff6dd")
            icon.save(folder / "icons" / f"{name}.png", optimize=True)


def configuration(theme):
    s = SPECS[theme]
    c = palette(theme)
    p = configparser.ConfigParser(interpolation=None)
    p["theme"] = {"version": "2", "name": s["name"], "header": s["header"]}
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
        "content_opacity": "100",
        "top_content_opacity": "100",
        "bottom_content_opacity": "100",
        "tab_style": s["tabs"],
        "tab_highlight": "skin",
        "tab_visible": "5" if s["tabs"] == "icons" else "3",
        "tab_gap": "4",
        "view": s["view"],
        "icon_size": s["size"],
        "row_padding": "3" if s["view"] == "classic" else "2",
        "large_grid_columns": "3",
        "tabs_position": "bottom",
    }
    if s["layout"] in ("scene", "poster"):
        del p["layout"]["tabs_position"]
    if s["layout"] == "scene":
        p["layout"].update(
            scene_cover_x="16",
            scene_cover_y="39",
            scene_cover_width="56",
            scene_cover_height="72",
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
        "ambient_ticks": (
            "16"
            if theme in ("homebrew-water", "deep-sea-observatory", "midnight-wave")
            else "12"
        ),
        "focus": "off",
    }
    p["assets"] = {"prepared": "assets.gfx"}
    return p


def documentation(theme, folder, font_notes):
    s = SPECS[theme]
    interpretation = (
        f"Unofficial interpretation of {s['inspiration']}; no affiliation or endorsement is implied."
        if s["fan_theme"]
        else "An original illustrated material study."
    )
    folder_note = (
        "Folder artwork is included for GB, GBC, GBA, Nintendo DS, DSiWare, NES, SNES, Genesis, Game Gear, Master System, Neo Geo and Homebrew. Gloam builds with folder icon support load it automatically. Older builds use the regular folder icon.\n\n"
        if theme in PACKS
        else ""
    )
    folder_credit = (
        "The 32-pixel console folder sprites are original artwork generated by `tools/console_folder_icons.py` and share the artwork terms below.\n\n"
        if theme in PACKS
        else ""
    )
    (folder / "README.md").write_text(
        f"""# {s['name']}

{s['description']}

![Two-screen renderer preview](preview.png)

[Home](home-preview.png) · [Settings](settings-preview.png)

## Install

Use **Gloam 1.3.0 or later**. Copy the complete folder to
`/_nds/dsi-frontend/themes/{theme}/`, then choose it under
**START → Appearance → Theme**. **X** previews; **A** applies.

Defaults: {s['layout'].title()} top screen, {s['view'].title()} browser,
{s['size']} icons and {s['tabs']} tabs. Includes separate screen artwork, a full
icon/control set, paired fonts, licensed music, UI sounds and a short splash.
{folder_note}Title banners and associated application icons retain priority.

Choose **Startup splash → Theme** for the intro. Any button skips it;
Reduced motion holds a still and disables the small header accent.
Personal view, accent and wallpaper overrides can alter the supplied design.

{interpretation}
See [credits](CREDITS.md) and [music attribution](MUSIC.md).
Previews use Gloam's renderer; check readability on a DSi LCD.
"""
    )
    reference = f"\nReference: {s['reference']}\n" if s.get("reference") else ""
    (folder / "CREDITS.md").write_text(
        f"""# {s['name']} — credits

Theme by nextcode4u / Gloam project (agent-assisted).
{interpretation}
{reference}
## Artwork and controls

{folder_credit}The wallpaper and icon illustrations were made for this pack. Retained masters
live under `source/art/console-materials/`; hashes are recorded in
`config/console-material-art.json`. No official screenshots, extracted icons,
wallpapers, system sounds or console startup recordings are included.

Project-held rights in the new illustrations, material fields and short UI cues
use CC0-1.0: https://creativecommons.org/publicdomain/zero/1.0/
This covers only project-held rights. Referenced names, hardware designs and
other underlying rights remain with their respective owners.

`tools/console_material_assets.py` authors the controls and bounded header accent.
`tools/build_console_materials.py` prepares fixed-size runtime images and fonts;
there are no live background shaders, videos or theme scripts.
Tools and configuration use GPL-3.0-or-later; see the repository LICENSE.

## Fonts

{chr(10).join(font_notes)}

Full notices are in `fonts/LICENSE.txt`; source pins are in
`config/theme-fonts.json`. Fonts retain their SIL OFL 1.1 terms.

## Music and splash

Music is a separate Kevin MacLeod recording under CC-BY-4.0, not a console's
soundtrack. Track credit, source and adaptation notes are in MUSIC.md;
MUSIC-LICENSE.txt contains the full license.

The short splash uses the pack's artwork and pinned typography. It has no
additional audio and supports skipping and Reduced motion.
"""
    )


def build(theme, gloam, download=False):
    verify_art(theme)
    folder = ROOT / "themes" / theme
    for part in ("backgrounds", "icons", "components", "fonts", "sounds", "motion"):
        (folder / part).mkdir(parents=True, exist_ok=True)
    music = json.loads((ROOT / "config/theme-music.json").read_text())["themes"][theme]
    verify_music(folder / "sounds/loop.wav", music)
    artwork(theme, folder)
    build_folders(theme, folder)
    for name in COMPONENTS:
        image = skin(theme, name) if name in COMPONENTS[:10] else control(theme, name)
        image.save(folder / "components" / f"{name}.png", optimize=True)
    for screen in ("top", "bottom"):
        reading_surface(theme, screen).save(
            folder / "backgrounds" / f"material-{screen}.png", optimize=True
        )
    for focused, name in [(False, "material"), (True, "focus-material")]:
        material(theme, focused).save(
            folder / "components" / f"{name}.png", optimize=True
        )
    with (folder / "theme.ini").open("w") as f:
        configuration(theme).write(f, space_around_delimiters=False)
    packer = load_tool(gloam / "tools/pack_theme_font.py", "console_font_packer")
    notes = prepare_fonts(
        theme, folder, packer, {}, Path("/usr/share/fonts/truetype/dejavu"), download
    )
    packer = load_tool(gloam / "tools/pack_theme_assets.py", "console_sprite_packer")
    frames = [packer.sprite(ambient(theme, i)) for i in range(8)]
    (folder / "motion/ambient.gtm").write_bytes(
        b"GLMFX001" + bytes([8, 32, 32, 0, 0, 0, 0, 0]) + b"".join(frames)
    )
    cues(theme, folder / "sounds")
    graphics = packer.pack(folder)
    if len(graphics) > 256 * 1024:
        raise ValueError("Prepared graphics exceed collection budget: " + theme)
    (folder / "assets.gfx").write_bytes(graphics)
    (folder / "splash.gsp").write_bytes(
        build_theme(
            ROOT,
            folder,
            font_dir=Path("/usr/share/fonts/truetype/dejavu"),
            download=download,
        )
    )
    documentation(theme, folder, notes)
    print(theme, "prepared", len(graphics), "graphics bytes", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gloam", type=Path, required=True)
    p.add_argument("--theme", choices=tuple(SPECS), action="append")
    p.add_argument("--download-fonts", action="store_true")
    args = p.parse_args()
    font_profiles()
    for theme in args.theme or SPECS:
        build(theme, args.gloam.resolve(), args.download_fonts)


if __name__ == "__main__":
    main()
