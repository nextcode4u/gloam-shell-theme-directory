#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare Relay Bay's original art, instruments, type and two-screen intro."""

import argparse
import configparser
import io
import random
import shutil
import struct
import tempfile
import wave
from math import exp, sin, tau
from pathlib import Path

from build_collection import load_tool
from lore_assets import control
from pack_splash import build as pack_splash
from PIL import Image, ImageDraw, ImageFont, ImageOps
from theme_icons import native_icon
from theme_schema import COMPONENTS

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "source/art/relay-bay"
PACK = ROOT / "themes/relay-bay"
SIZE = (256, 192)
COLORS = {
    "background": "#10191e",
    "surface": "#1e292e",
    "line": "#586b71",
    "text": "#edf7e9",
    "muted": "#b8cbd0",
    "accent": "#8be6dc",
    "ink": "#102322",
    "selection_text": "#fff2d7",
    "tab_text": "#fff2d7",
    "header_text": "#d9ffef",
    "footer_text": "#e1ecef",
    "header_link_text": "#ffcf92",
}
ICONS = (
    "folder tab-files tab-folder",
    "game tab-games",
    "application tab-apps",
    "file text",
    "audio sound tab-media",
    "video download-play",
    "camera",
    "book",
    "save archive",
    "settings config",
    "slot1",
    "shortcut",
    "system-menu tab-home",
    "system tab-system",
    "missing pictochat",
    "image",
)


def write_ini():
    ini = configparser.ConfigParser(interpolation=None)
    ini["theme"] = {
        "version": "2",
        "name": "Relay Bay",
        "header": "RELAY BAY",
        "min_frontend": "v1.4.0",
    }
    ini["colors"] = COLORS
    ini["fonts"] = {"ui": "fonts/ui.dsfont", "heading": "fonts/heading.dsfont"}
    ini["layout"] = {
        "top_layout": "dossier",
        "chrome": "full",
        "top_content_opacity": "38",
        "bottom_content_opacity": "34",
        "tabs_position": "bottom",
        "tab_style": "icons",
        "tab_highlight": "skin",
        "tab_visible": "5",
        "tab_gap": "5",
        "view": "extended",
        "icon_size": "medium",
        "row_padding": "1",
        "large_grid_columns": "3",
    }
    ini["backgrounds"] = {
        "top": "backgrounds/top.png",
        "bottom": "backgrounds/bottom.png",
        "strength": "100",
    }
    ini["icons"] = {"directory": "icons"}
    ini["components"] = {
        "directory": "components",
        "border": "7",
        "alpha": "coverage",
        "controls": "on",
        "fill": "stretch",
    }
    ini["audio"] = {
        "music": "sounds/loop.wav",
        "cursor": "sounds/cursor.wav",
        "confirm": "sounds/confirm.wav",
        "back": "sounds/back.wav",
    }
    ini["motion"] = {
        "ambient": "motion/ambient.gtm",
        "ambient_ticks": "10",
        "focus": "off",
    }
    ini["assets"] = {"prepared": "assets.gfx"}
    stream = io.StringIO()
    ini.write(stream, space_around_delimiters=False)
    (PACK / "theme.ini").write_text(stream.getvalue().rstrip() + "\n", encoding="utf-8")


def wallpaper(screen):
    with Image.open(ART / f"{screen}.png") as master:
        return ImageOps.fit(
            master.convert("RGB"), SIZE, method=Image.Resampling.LANCZOS
        )


def align_top(image):
    """Seat the painted cases around Dossier's native boxes, not under them."""
    # Source cuts bracket the glass and its central steel divider. The
    # destination leaves clearance around the (154, 51)-(242, 138) preview.
    source_x, dest_x = (0, 128, 161, 256), (0, 133, 148, 256)
    source_y, dest_y = (0, 42, 49, 144, 157, 192), (0, 42, 46, 139, 144, 192)
    mesh = []
    for x in range(len(source_x) - 1):
        for y in range(len(source_y) - 1):
            left, right = source_x[x : x + 2]
            top, bottom = source_y[y : y + 2]
            mesh.append(
                (
                    (dest_x[x], dest_y[y], dest_x[x + 1], dest_y[y + 1]),
                    (left, top, left, bottom, right, bottom, right, top),
                )
            )
    panel = image.transform(SIZE, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    trim = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(trim)
    # The heading wraps/marquees across the full width. Leave the surrounding
    # copper loom exposed, but replace the bright lamps behind the glyphs.
    draw.polygon(
        [
            (8, 26),
            (246, 26),
            (250, 30),
            (250, 40),
            (246, 44),
            (8, 44),
            (5, 41),
            (5, 29),
        ],
        fill=(15, 28, 33, 246),
        outline=(84, 137, 145, 255),
    )
    # The icon strip and active-tab caption are one 32px bezel. It does not
    # bake in icon locations, so the dock remains usable while tabs scroll.
    draw.polygon(
        [
            (9, 142),
            (247, 142),
            (251, 146),
            (251, 171),
            (247, 175),
            (9, 175),
            (5, 171),
            (5, 146),
        ],
        fill=(13, 25, 31, 238),
        outline=(87, 127, 138, 255),
    )
    draw.line((10, 162, 246, 162), fill=(60, 91, 103, 255))
    for x in (9, 246):
        draw.point((x, 173), fill=(213, 155, 94, 255))
    return Image.alpha_composite(panel.convert("RGBA"), trim).convert("RGB")


def prepare_art():
    align_top(wallpaper("top")).save(PACK / "backgrounds/top.png", optimize=True)
    wallpaper("bottom").save(PACK / "backgrounds/bottom.png", optimize=True)
    with Image.open(ART / "icons.png") as atlas:
        for i, roles in enumerate(ICONS):
            x, y = i % 4, i // 4
            box = (
                x * atlas.width // 4,
                y * atlas.height // 4,
                (x + 1) * atlas.width // 4,
                (y + 1) * atlas.height // 4,
            )
            icon = native_icon(atlas.crop(box))
            for role in roles.split():
                icon.save(PACK / f"icons/{role}.png", optimize=True)


def steel_panel(name, texture):
    """Nine-slice silhouettes with real steel grain, bolted corners and signal rails."""
    selected = name in ("row-selected", "card-selected", "tab-selected")
    frame = name in ("artwork-frame", "icon-frame")
    key = (244, 167, 95) if selected else (82, 166, 173)
    rgb = (75, 44, 33) if selected else (20, 32, 38)
    if name == "panel":
        rgb = (15, 34, 29)
    image = Image.new("RGBA", (32, 32))
    draw = ImageDraw.Draw(image)
    edge = [(4, 0), (27, 0), (31, 4), (31, 27), (27, 31), (4, 31), (0, 27), (0, 4)]
    draw.polygon(edge, fill="#0b1014", outline="#35454d")
    inner = [(5, 2), (26, 2), (29, 5), (29, 26), (26, 29), (5, 29), (2, 26), (2, 5)]
    draw.polygon(inner, fill=(*rgb, 0 if frame else 255), outline=(*key, 255))
    if not frame:
        for y in range(5, 27):
            for x in range(5, 27):
                shade = (texture.getpixel((x, y)) - 32) // 2
                value = tuple(
                    max(0, min(255, c + shade + (3 if y < 10 else 0))) for c in rgb
                )
                image.putpixel((x, y), (*value, 170 if name == "card" else 255))
    draw.line((8, 1, 23, 1), fill="#6b8189")
    draw.line((8, 30, 23, 30), fill="#0b181d")
    for x, y in ((4, 5), (27, 5), (4, 26), (27, 26)):
        draw.point((x, y), fill="#8797a1")
    if selected:
        for p in ((3, 8, 3, 23), (28, 8, 28, 23)):
            draw.line(p, fill="#ffc879")
    return image


def prepare_components(packer):
    with Image.open(ART / "bottom.png") as source:
        texture = ImageOps.fit(
            source.crop((380, 310, 1050, 760)).convert("L"), (32, 32)
        )
    for name in COMPONENTS:
        image = (
            steel_panel(name, texture)
            if name in COMPONENTS[:10]
            else control("relay-bay", name, COLORS | {"accent": "#aee686"})
        )
        image.save(PACK / f"components/{name}.png", optimize=True)
    frames = []
    for count in (1, 2, 3, 4, 4, 3, 2, 1):
        image = Image.new("RGBA", (32, 32))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((1, 7, 30, 24), 4, "#0b191a", outline="#5d777d", width=2)
        for i, color in enumerate(("#61d9e9", "#9de17a", "#9de17a", "#ffd17c")):
            draw.rectangle(
                (5 + 6 * i, 12, 8 + 6 * i, 19), fill=color if i < count else "#243939"
            )
        frames.append(packer.sprite(image))
    (PACK / "motion/ambient.gtm").write_bytes(
        b"GLMFX001" + bytes((8, 32, 32, 0, 0, 0, 0, 0)) + b"".join(frames)
    )


def write_sound(path, length, tones, seed):
    """Layer damped metal resonances with a filtered air/relay transient."""
    rate = 16000
    noise = random.Random(seed)
    smooth = 0
    pcm = bytearray()
    for frame in range(round(rate * length)):
        t = frame / rate
        smooth = 0.65 * smooth + 0.35 * noise.uniform(-1, 1)
        signal = 0.25 * smooth * exp(-t * 90)
        for onset, frequency, level, decay in tones:
            age = t - onset
            if age >= 0:
                signal += (
                    level
                    * sin(tau * frequency * age)
                    * (1 - exp(-age * 650))
                    * exp(-age * decay)
                )
        signal *= min(1, t * 2400, (length - t) * 120)
        pcm.extend(struct.pack("<h", round(signal * 5500)))
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        stream.writeframes(pcm)


def prepare_audio():
    sounds = PACK / "sounds"
    write_sound(
        sounds / "cursor.wav", 0.045, [(0, 370, 0.42, 130), (0, 1740, 0.2, 120)], 15
    )
    write_sound(
        sounds / "confirm.wav",
        0.16,
        [(0, 440, 0.46, 42), (0.045, 660, 0.53, 43), (0.045, 991, 0.18, 64)],
        27,
    )
    write_sound(
        sounds / "back.wav", 0.10, [(0, 320, 0.37, 42), (0.025, 206, 0.5, 67)], 39
    )


def prepare_splash(font_path):
    heading = ImageFont.truetype(str(font_path), 22)
    small = ImageFont.truetype(str(font_path), 10)
    with tempfile.TemporaryDirectory(prefix="gloam-relay-intro-") as temporary:
        tmp = Path(temporary)
        top = wallpaper("top")
        draw = ImageDraw.Draw(top)
        draw.text((15, 75), "RELAY", fill="#d2ffec", font=heading)
        draw.text((15, 99), "BAY", fill="#d2ffec", font=heading)
        draw.text((166, 84), "LINK", fill="#b6d8df", font=small)
        draw.text((166, 100), "ONLINE", fill="#aae879", font=small)
        top.save(tmp / "top.png")
        bottom = Image.open(PACK / "backgrounds/bottom.png").convert("RGB")
        bottom.save(tmp / "bottom.png")
        frames = []
        for tick in range(14):
            image = Image.new("RGBA", (192, 78))
            draw = ImageDraw.Draw(image)
            draw.rounded_rectangle(
                (3, 4, 188, 73), 7, "#132526", outline="#6f999a", width=2
            )
            draw.text((15, 14), "GLOAM SHELL NDX", font=small, fill="#e8ffef")
            draw.text(
                (15, 49),
                "RELAY BUS / " + ("READY" if tick >= 10 else "SYNC"),
                font=small,
                fill="#fbd091",
            )
            for i in range(12):
                x = 15 + i * 13
                lit = "#74d7e8" if i < 8 else "#a7e775" if i < 11 else "#ffbb70"
                draw.rectangle((x, 34, x + 9, 40), fill=lit if i <= tick else "#34464b")
            frames.append(image)
        frames[0].save(
            tmp / "bus.gif",
            save_all=True,
            append_images=frames[1:],
            duration=90,
            loop=0,
            disposal=2,
        )
        (PACK / "splash.gsp").write_bytes(
            pack_splash(
                top=tmp / "top.png",
                bottom=tmp / "bottom.png",
                bottom_logo=tmp / "bus.gif",
                fps=12,
                duration=1.3,
                poster=1.2,
                compress=True,
                layer_options={
                    "top": {
                        "preset": "reveal",
                        "transition": "0.35",
                        "easing": "smooth",
                    },
                    "bottom": {"preset": "none"},
                    "bottom_logo": {"preset": "none", "fit": "native", "width": "192"},
                },
            )
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gloam", type=Path, required=True)
    parser.add_argument(
        "--font-dir", type=Path, default=Path("/usr/share/fonts/truetype/dejavu")
    )
    args = parser.parse_args()
    for name in ("backgrounds", "icons", "components", "sounds", "fonts", "motion"):
        (PACK / name).mkdir(parents=True, exist_ok=True)
    packer = load_tool(args.gloam / "tools/pack_theme_assets.py", "relay_graphics")
    fonts = load_tool(args.gloam / "tools/pack_theme_font.py", "relay_fonts")
    write_ini()
    prepare_art()
    prepare_components(packer)
    heading = args.font_dir / "DejaVuSansMono-Bold.ttf"
    for name, file, size, baseline, height in (
        ("ui", args.font_dir / "DejaVuSansCondensed.ttf", 11, 10, 12),
        ("heading", heading, 13, 12, 15),
    ):
        (PACK / f"fonts/{name}.dsfont").write_bytes(
            fonts.pack_font(
                file,
                size,
                baseline,
                True,
                proportional=True,
                height=height,
                edge_shift=2,
            )
        )
    shutil.copyfile(
        ROOT / "source/fonts/DEJAVU-LICENSE.txt", PACK / "fonts/LICENSE.txt"
    )
    prepare_audio()
    prepare_splash(heading)
    (PACK / "assets.gfx").write_bytes(packer.pack(PACK))


if __name__ == "__main__":
    main()
