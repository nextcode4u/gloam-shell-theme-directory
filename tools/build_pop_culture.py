#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build ten illustrated fan themes with existing, bounded Gloam capabilities.

Production masters and reviewed hashes are retained; normal builds are offline.
Fonts and recorded music have independent source manifests and full notices.
"""

import argparse
import configparser
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageOps

from build_collection import load_tool
from build_theme_splashes import build_theme
from pop_culture_assets import (
    ROOT,
    SPECS,
    KEYS,
    COMPONENTS,
    palette,
    skin,
    control,
    reading_surface,
    material,
    ambient,
    cues,
)
from theme_icons import CELLS, native_icon
from theme_typography import prepare_fonts


def font_profiles():
    path = ROOT / "config/theme-fonts.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    for theme, spec in SPECS.items():
        roles = {}
        for role in ("body", "heading"):
            family = spec[role]
            original = next(
                dict(settings)
                for pair in manifest["themes"].values()
                for settings in pair.values()
                if settings["family"] == family
            )
            original.update(
                size=11 if role == "body" else spec.get("heading_size", 14),
                baseline=10 if role == "body" else spec.get("heading_baseline", 14),
                height=12 if role == "body" else 16,
                edge_shift=2,
            )
            if role + "_weight" in spec:
                original["weight"] = spec[role + "_weight"]
            roles[role] = original
        manifest["themes"][theme] = roles
    path.write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def verify_art(theme):
    manifest = json.loads(
        (ROOT / "config/pop-culture-art.json").read_text(encoding="utf-8")
    )["sources"]
    names = [f"{theme}-panorama.png", f"{theme}-icons.png"]
    if SPECS[theme].get("vector_icons"):
        names.append(f"{theme}-icons.svg")
    if SPECS[theme].get("lore_icons"):
        names.extend((f"{theme}-lore.svg", f"{theme}-lore.png"))
    for name in names:
        path = f"source/art/pop-culture/{name}"
        if (
            path not in manifest
            or hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            != manifest[path]["sha256"]
        ):
            raise ValueError("Missing or changed reviewed artwork: " + path)


def artwork(theme, folder):
    with Image.open(
        ROOT / "source/art/pop-culture" / f"{theme}-panorama.png"
    ) as source:
        source = source.convert("RGB")
        half = source.height // 2
        for screen, bounds in [
            ("top", (0, 0, source.width, half)),
            ("bottom", (0, half, source.width, source.height)),
        ]:
            ImageOps.fit(
                source.crop(bounds), (256, 192), method=Image.Resampling.LANCZOS
            ).save(folder / "backgrounds" / f"{screen}.png", optimize=True)
    with Image.open(ROOT / "source/art/pop-culture" / f"{theme}-icons.png") as source:
        source = source.convert("RGBA")
        overlay = None
        if SPECS[theme].get("lore_icons"):
            with Image.open(
                ROOT / "source/art/pop-culture" / f"{theme}-lore.png"
            ) as image:
                overlay = image.convert("RGBA")
        for name, index in CELLS.items():
            x, y = index % 4, index // 4
            tile = source.crop(
                (
                    round(x * source.width / 4),
                    round(y * source.height / 4),
                    round((x + 1) * source.width / 4),
                    round((y + 1) * source.height / 4),
                )
            )
            if overlay is not None:
                replacement = overlay.crop(
                    (
                        round(x * overlay.width / 4),
                        round(y * overlay.height / 4),
                        round((x + 1) * overlay.width / 4),
                        round((y + 1) * overlay.height / 4),
                    )
                )
                if replacement.getchannel("A").getbbox():
                    tile = replacement
            icon = native_icon(tile)
            if name == "missing":
                from PIL import ImageDraw

                d = ImageDraw.Draw(icon)
                d.ellipse((22, 22, 31, 31), fill="#b83e46", outline="#fff5de")
                d.line((25, 25, 28, 28), fill="#fff5de")
                d.line((28, 25, 25, 28), fill="#fff5de")
            icon.save(folder / "icons" / f"{name}.png", optimize=True)


def configuration(theme):
    s = SPECS[theme]
    c = palette(theme)
    result = configparser.ConfigParser(interpolation=None)
    result["theme"] = {"version": "2", "name": s["name"], "header": s["header"]}
    result["colors"] = c | {
        "selection_text": c["ink"],
        "tab_text": c["ink"],
        "header_text": c["text"],
        "footer_text": c["text"],
        "header_link_text": c["text"],
    }
    result["fonts"] = {"ui": "fonts/ui.dsfont", "heading": "fonts/heading.dsfont"}
    result["layout"] = {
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
    if s["layout"] == "scene":
        result["layout"].pop("tabs_position", None)
        result["layout"].update(
            scene_cover_x="16",
            scene_cover_y="40",
            scene_cover_width="52",
            scene_cover_height="68",
        )
    result["backgrounds"] = {
        "top": "backgrounds/top.png",
        "bottom": "backgrounds/bottom.png",
        "strength": "100",
        "top_surface": "backgrounds/material-top.png",
        "bottom_surface": "backgrounds/material-bottom.png",
    }
    result["icons"] = {"directory": "icons"}
    result["components"] = {
        "directory": "components",
        "border": "6",
        "alpha": "coverage",
        "controls": "on",
        "fill": "stretch",
        "material": "components/material.png",
        "focus_material": "components/focus-material.png",
    }
    result["audio"] = {
        "music": "sounds/loop.wav",
        "cursor": "sounds/cursor.wav",
        "confirm": "sounds/confirm.wav",
        "back": "sounds/back.wav",
    }
    result["motion"] = {
        "ambient": "motion/ambient.gtm",
        "ambient_ticks": (
            "18" if s["material"] in ("rain", "celestial", "forest") else "12"
        ),
        "focus": "off",
    }
    result["assets"] = {"prepared": "assets.gfx"}
    return result


def documentation(theme, folder, font_notes):
    s = SPECS[theme]
    icon_key = ""
    if s.get("icon_guide"):
        icon_key = "## Icon key\n\n"
        if s.get("icon_preview"):
            icon_key += f"![Object icons](../../{s['icon_preview']})\n\n"
        icon_key += (
            "\n".join(
                f"- **{role}:** {subject}." for role, subject in s["icon_guide"].items()
            )
            + "\n\n"
        )
    art_reference = ""
    if s.get("vector_icons"):
        art_reference += (
            f"The icons are code-authored flat vector drawings in "
            f"`source/art/pop-culture/{theme}-icons.svg`. The adjacent PNG atlas "
            "is its raster export. Normal builds use the retained PNG; editable "
            "geometry stays in the source tree.\n\n"
        )
    if s.get("art_reference"):
        art_reference += (
            "Architecture and linework were checked against a "
            f"[show reference]({s['art_reference']}). The reference image is not "
            "included in the pack.\n\n"
        )
    if s.get("lore_scope"):
        art_reference += "## Reference scope\n\n" + s["lore_scope"] + "\n\n"
        art_reference += (
            "Named props and characters are identified in the icon key. Other "
            "pictograms are original interface symbols, not claims about "
            "equipment or menus within the story.\n\n"
        )
    if s.get("lore_icons"):
        art_reference += (
            f"Named-object drawings are editable in `source/art/pop-culture/{theme}-lore.svg`. "
            "Its retained PNG overlays individual atlas cells during preparation. "
            "No SVG renderer is used on the console.\n\n"
        )
    if s.get("lore_references"):
        art_reference += (
            "References checked:\n\n"
            + "\n".join(f"- {url}" for url in s["lore_references"])
            + "\n\n"
        )
    (folder / "README.md").write_text(
        f"""# {s['name']}

{s['description']}

![Two-screen renderer preview](preview.png)

[Home](home-preview.png) · [Settings](settings-preview.png)

{icon_key}## Install

Use **Gloam 1.3.0 or later**. Copy this complete folder to
`/_nds/dsi-frontend/themes/{theme}/`, then open **START → Appearance → Theme**.
Up/Down selects, X previews and A applies. Personal accent, view and wallpaper
overrides can change the supplied design.

Defaults: {s['layout'].title()} top screen, {s['view'].title()} browser,
{s['size']} icons and {s['tabs']} tabs. Includes separate screen artwork,
29 fallback/category icons, 30 component/control skins, two fonts, three UI sounds,
licensed recorded music, a small ambient accent and a short startup splash.
Native title banners and associated application icons retain priority.

Choose **Startup splash → Theme** for the intro. Any button skips; Reduced motion
holds a still frame and disables ambient movement. All materials are prepared
assets; no live blur or full-screen background animation is used.

Unofficial fan interpretation of {s['inspiration']}. See [credits](CREDITS.md)
and [music attribution](MUSIC.md). Previews use Gloam's renderer, not a DSi LCD.
""",
        encoding="utf-8",
        newline="\n",
    )
    (folder / "CREDITS.md").write_text(
        f"""# {s['name']} — credits

An unofficial {s['inspiration']}-inspired theme by nextcode4u / Gloam project
(agent-assisted). No affiliation or endorsement is implied.

## Artwork and controls

The wallpaper and icon masters were made specifically for this pack with agent
assistance, retained under `source/art/pop-culture/` in the theme repository.
Their hashes are recorded in `config/pop-culture-art.json`.
No screenshots, extracted game graphics, television frames or franchise audio
are included. Franchise characters, names and other underlying rights remain
with their respective owners. CC0-1.0 applies only to project-held rights in the
new artwork, authored materials and UI cues, not those underlying rights:
https://creativecommons.org/publicdomain/zero/1.0/

`tools/pop_culture_assets.py` authors the {s['material']} controls, complete
material fields and bounded accent. `tools/build_pop_culture.py` prepares
native-size screens and icons with Gloam's checked converters. Source code and
configuration use GPL-3.0-or-later; see the repository LICENSE.

{art_reference}## Fonts

{chr(10).join(font_notes)}

Full source notices are in `fonts/LICENSE.txt`; immutable source revisions and
hashes are in `config/theme-fonts.json`. Fonts retain their SIL OFL 1.1 terms.

## Audio and splash

Background music is an independent Kevin MacLeod recording, not the franchise
soundtrack. See MUSIC.md and MUSIC-LICENSE.txt for its CC-BY-4.0 attribution,
source and excerpt adaptations. Original short UI cues use CC0-1.0.

The splash uses the pack's own artwork and pinned fonts with bounded motion.
No extra sound plays during the splash. Reduced motion and skipping are supported.
""",
        encoding="utf-8",
        newline="\n",
    )


def build(theme, gloam, download=False):
    verify_art(theme)
    folder = ROOT / "themes" / theme
    for part in ("backgrounds", "icons", "components", "fonts", "sounds", "motion"):
        (folder / part).mkdir(parents=True, exist_ok=True)
    artwork(theme, folder)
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
    config = configuration(theme)
    with (folder / "theme.ini").open("w", encoding="utf-8", newline="\n") as stream:
        config.write(stream, space_around_delimiters=False)
    packer = load_tool(gloam / "tools/pack_theme_font.py", "fan_font_packer")
    notes = prepare_fonts(
        theme, folder, packer, {}, Path("/usr/share/fonts/truetype/dejavu"), download
    )
    packer = load_tool(gloam / "tools/pack_theme_assets.py", "fan_sprite_packer")
    frames = [packer.sprite(ambient(theme, i)) for i in range(8)]
    (folder / "motion/ambient.gtm").write_bytes(
        b"GLMFX001" + bytes([8, 32, 32, 0, 0, 0, 0, 0]) + b"".join(frames)
    )
    cues(theme, folder / "sounds")
    if not (folder / "sounds/loop.wav").is_file():
        raise ValueError("Prepare licensed music before building " + theme)
    (folder / "assets.gfx").write_bytes(packer.pack(folder))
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
        "prepared",
        len((folder / "assets.gfx").read_bytes()),
        "graphics bytes",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gloam", type=Path, required=True)
    parser.add_argument("--theme", choices=tuple(SPECS), action="append")
    parser.add_argument("--download-fonts", action="store_true")
    args = parser.parse_args()
    font_profiles()
    for theme in args.theme or SPECS:
        build(theme, args.gloam.resolve(), args.download_fonts)


if __name__ == "__main__":
    main()
