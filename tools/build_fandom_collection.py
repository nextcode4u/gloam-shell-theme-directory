#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build complete fandom packs from retained artwork; no image service needed."""
import argparse
import hashlib
import json
import shutil
import wave
from pathlib import Path

import numpy as np
from build_collection import load_tool
from build_lore_collection import configuration, icon_crop_boxes
from fandom_assets import (
    ROOT,
    SPECS,
    ambient,
    component,
    control,
    material,
    reading_surface,
)
from fandom_splashes import build as build_splash
from PIL import Image, ImageOps
from pop_culture_assets import COMPONENTS
from theme_icons import CELLS, native_icon
from theme_typography import prepare_fonts


def verify_art(theme):
    manifest = json.loads(
        (ROOT / "config/fandom-art.json").read_text(encoding="utf-8")
    )["sources"]
    spec = SPECS[theme]
    paths = [
        f"source/art/fandom/{theme}-{suffix}.png" for suffix in ("panorama", "icons")
    ]
    paths.extend(spec.get("art_sources", []))
    paths.extend(spec.get("icon_overrides", {}).values())
    if spec.get("borrowed_art"):
        paths.append(spec["borrowed_art"]["license_file"])
    for name in paths:
        if (
            name not in manifest
            or hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            != manifest[name]["sha256"]
        ):
            raise ValueError("Unreviewed source artwork: " + name)


def cues(theme, folder):
    """Original short UI effects; each material gets a different timbre/cadence."""
    index = list(SPECS).index(theme)
    rng = np.random.default_rng(700 + index)
    for name, duration, base in [
        ("cursor", 0.045, 300),
        ("confirm", 0.16, 490),
        ("back", 0.085, 230),
    ]:
        rate = 16000
        t = np.arange(round(duration * rate)) / rate
        pitch = base * (0.85 + index * 0.035)
        bend = 1 + (-0.35 if name == "back" else 0.14) * t / duration
        phase = 2 * np.pi * pitch * t * bend
        envelope = np.sin(np.pi * t / duration) ** 2 * np.exp(-t * (20 + index % 4 * 5))
        # No repeating background synth loop: this is a brief UI click/chime.
        if SPECS[theme]["style"] in ("camera", "military", "block"):
            signal = 0.42 * rng.normal(size=len(t)) + 0.45 * np.sin(phase)
        else:
            signal = 0.55 * np.sin(phase) + 0.25 * np.sin(
                phase * (1.5 + index % 3 * 0.5)
            )
        pcm = np.asarray(np.clip(signal * envelope * 4900, -16000, 16000), dtype="<i2")
        with wave.open(str(folder / (name + ".wav")), "wb") as stream:
            stream.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            stream.writeframes(pcm.tobytes())


def documentation(theme, folder, font_notes):
    spec = SPECS[theme]
    borrowed = spec.get("borrowed_art")
    extra = ""
    if borrowed:
        extra = (
            f"\n{borrowed['artist']}’s **{borrowed['title']}**: {borrowed['source']}\n"
            f"License: {borrowed['license']} ({borrowed['license_url']}).\n"
            f"Adaptation: {borrowed['adaptation']}\n"
            "This artwork and its adaptations retain that license, overriding the general CC0 statement. "
            "See ART-LICENSE.txt. No endorsement is implied.\n"
        )
    (folder / "README.md").write_text(
        f"""# {spec['name']}

Unofficial {spec['inspiration']} fan theme. {spec['description']}

![Gloam renderer preview](preview.png)

[Home](home-preview.png) · [Settings](settings-preview.png) · [Credits](CREDITS.md)

Use **Gloam 1.3.0 or later**. Install with SD Setup → Themes, or copy this folder
into `/_nds/dsi-frontend/themes/{theme}/`. Open START → Appearance → Theme;
X previews and A applies. Choose Startup splash → Theme for the custom intro.

Includes separate screen artwork, category/file icons, component skins, two font
faces, recorded background music, UI sounds, a small ambient accent and a custom
**{spec['splash']}** intro. Any button skips the intro; Reduced motion shows its
still frame. Native title banners and individual cover art retain priority.

Checked with Gloam’s host renderer across every browser view/icon size, Home,
Games, Apps, Media, System, preview/apply/cancel and settings bounds. This is not
a physical DSi LCD or performance certification.
""",
        encoding="utf-8",
        newline="\n",
    )
    art_note = spec.get(
        "art_note",
        "The separate screen illustrations and icon atlas are agent-assisted generated raster fan artwork, visually reviewed and prepared for the DSi.",
    )
    (folder / "CREDITS.md").write_text(
        f"""# {spec['name']} — credits

Unofficial {spec['inspiration']} fan interpretation by nextcode4u / Gloam project
(agent-assisted). No affiliation or endorsement is implied.

## Artwork

{art_note} Retained masters and SHA-256 pins are in `source/art/fandom/` and
`config/fandom-art.json`. No extracted game assets, television frames or franchise
audio recordings are included. Characters, designs and marks retain their
owners’ rights. CC0-1.0 covers only project-held rights in the new illustration,
controls and UI cues, not underlying franchise rights:
https://creativecommons.org/publicdomain/zero/1.0/
{extra}
## Fonts

{chr(10).join(font_notes)}

`fonts/LICENSE.txt` contains the full notices. Source revisions and hashes are
recorded in `config/theme-fonts.json`.

## Music and sound

MUSIC.md and MUSIC-LICENSE.txt credit the independent recording and its license.
Original synthesized UI cues are separate from background music. The custom
splash has no audio and is generated offline from the retained artwork.

Configuration and build tools: GPL-3.0-or-later. See the repository LICENSE.
""",
        encoding="utf-8",
        newline="\n",
    )


def build(theme, gloam, download=False):
    verify_art(theme)
    folder = ROOT / "themes" / theme
    for name in ("backgrounds", "components", "icons", "sounds", "fonts", "motion"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    spec = SPECS[theme]
    with Image.open(ROOT / f"source/art/fandom/{theme}-panorama.png") as source:
        half = source.height // 2
        for screen, y in [("top", 0), ("bottom", half)]:
            ImageOps.fit(
                source.crop((0, y, source.width, y + half)).convert("RGB"),
                (256, 192),
                Image.Resampling.LANCZOS,
            ).save(folder / "backgrounds" / f"{screen}.png", optimize=True)
            reading_surface(theme, screen).save(
                folder / "backgrounds" / f"material-{screen}.png", optimize=True
            )
    overrides = {}
    for role, path in spec.get("icon_overrides", {}).items():
        with Image.open(ROOT / path) as source:
            overrides[CELLS[role]] = native_icon(source)
    with Image.open(ROOT / f"source/art/fandom/{theme}-icons.png") as source:
        source = source.convert("RGBA")
        boxes = icon_crop_boxes(spec, source.size)
        for role, index in CELLS.items():
            image = (
                overrides[index].copy()
                if index in overrides
                else native_icon(source.crop(boxes[index]))
            )
            if role == "missing":
                from PIL import ImageDraw

                d = ImageDraw.Draw(image)
                d.ellipse((21, 21, 31, 31), fill="#a83445", outline="#fff6dc")
                d.line((24, 24, 28, 28), fill="white", width=2)
            image.save(folder / "icons" / f"{role}.png", optimize=True)
    for name in COMPONENTS:
        image = (
            component(theme, name) if name in COMPONENTS[:10] else control(theme, name)
        )
        image.save(folder / "components" / f"{name}.png", optimize=True)
    for selected, name in [(False, "material"), (True, "focus-material")]:
        material(theme, selected).save(
            folder / "components" / f"{name}.png", optimize=True
        )
    config = configuration(theme, spec)
    with (folder / "theme.ini").open("w", encoding="utf-8", newline="\n") as stream:
        config.write(stream, space_around_delimiters=False)
    font_tool = load_tool(gloam / "tools/pack_theme_font.py", "fandom_fonts")
    notes = prepare_fonts(
        theme, folder, font_tool, {}, Path("/usr/share/fonts/truetype/dejavu"), download
    )
    # The font packer adds sections; keep one final newline in the saved config.
    ini = folder / "theme.ini"
    ini.write_text(
        ini.read_text(encoding="utf-8").rstrip() + "\n", encoding="utf-8", newline="\n"
    )
    packer = load_tool(gloam / "tools/pack_theme_assets.py", "fandom_graphics")
    frames = [packer.sprite(ambient(theme, step)) for step in range(8)]
    (folder / "motion/ambient.gtm").write_bytes(
        b"GLMFX001" + bytes([8, 32, 32, 0, 0, 0, 0, 0]) + b"".join(frames)
    )
    cues(theme, folder / "sounds")
    music = ROOT / "themes" / spec["music_source"]
    for name in ("sounds/loop.wav", "MUSIC.md", "MUSIC-LICENSE.txt"):
        shutil.copyfile(music / name, folder / name)
    music_entry = json.loads(
        (ROOT / "config/theme-music.json").read_text(encoding="utf-8")
    )["themes"][theme]
    (folder / "MUSIC.md").write_text(
        f"""# Background music

**“{music_entry['title']}” — {music_entry['artist']}.**

Source: {music_entry['source_url']}
License: [{music_entry['license']}]({music_entry['license_url']}).

Prepared as a quiet mono PCM16 excerpt with a circular loop join, for this theme.
Full terms are included in MUSIC-LICENSE.txt. This is an independent recording,
not music from {spec['inspiration']}.
""",
        encoding="utf-8",
        newline="\n",
    )
    borrowed = spec.get("borrowed_art")
    if borrowed:
        shutil.copyfile(ROOT / borrowed["license_file"], folder / "ART-LICENSE.txt")
        if theme == "green-hill":
            (folder / "art").mkdir(exist_ok=True)
            shutil.copyfile(
                ROOT / spec["icon_overrides"]["game"], folder / "art/sonic.png"
            )
    (folder / "assets.gfx").write_bytes(packer.pack(folder))
    (folder / "splash.gsp").write_bytes(
        build_splash(
            theme, folder, preview=ROOT / "build/fandom-splashes" / f"{theme}.gif"
        )
    )
    documentation(theme, folder, notes)
    print(
        f"{theme}: {(folder/'assets.gfx').stat().st_size:,} graphics bytes; {(folder/'splash.gsp').stat().st_size:,} splash bytes",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gloam", type=Path, required=True)
    parser.add_argument("--theme", choices=tuple(SPECS), action="append")
    parser.add_argument("--download-fonts", action="store_true")
    args = parser.parse_args()
    for theme in args.theme or SPECS:
        build(theme, args.gloam.resolve(), args.download_fonts)


if __name__ == "__main__":
    main()
