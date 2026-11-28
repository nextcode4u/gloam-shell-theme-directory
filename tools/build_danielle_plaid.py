#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Author Danielle Plaid; private music is imported only into a separate output."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import wave
from array import array

from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ID = "danielle-plaid"
COLORS = dict(
    cream="#fff8ee",
    peach="#e8c7b4",
    pink="#ecb5ca",
    rose="#8c4f65",
    stone="#b1a6a0",
    charcoal="#3b3436",
    muted="#67595b",
    white="#fffdf8",
)


def converter(name):
    path = ROOT / "tools/theme_native" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def color(name, alpha=255):
    return (*ImageColor.getrgb(COLORS.get(name, name)), alpha)


class Canvas:
    """Draw in native coordinates with a four-times working canvas."""

    def __init__(self, size=32):
        self.image = Image.new("RGBA", (size * 4, size * 4))
        self.draw = ImageDraw.Draw(self.image)

    def box(self, xy, fill, edge=None, radius=0, width=1):
        box = tuple(round(v * 4) for v in xy)
        self.draw.rounded_rectangle(
            box, radius=radius * 4, fill=fill, outline=edge, width=width * 4
        )

    def line(self, points, fill, width=1):
        self.draw.line(
            [(round(x * 4), round(y * 4)) for x, y in points],
            fill=fill,
            width=width * 4,
            joint="curve",
        )

    def ellipse(self, xy, fill, edge=None, width=1):
        self.draw.ellipse(
            tuple(round(v * 4) for v in xy), fill=fill, outline=edge, width=width * 4
        )

    def polygon(self, points, fill):
        self.draw.polygon([(round(x * 4), round(y * 4)) for x, y in points], fill=fill)

    def png(self):
        return self.image.resize(
            (self.image.width // 4, self.image.height // 4), Image.Resampling.LANCZOS
        )


def plaid(offset=0):
    """Large checked bands, not a repeating micro-texture behind the text."""
    image = Image.new("RGBA", (256, 192), color("cream"))
    bands = (
        (13, 39, "peach", 130),
        (62, 27, "stone", 150),
        (88, 8, "charcoal", 185),
        (3, 4, "pink", 230),
    )
    for start, width, shade, alpha in bands:
        layer = Image.new("RGBA", image.size)
        draw = ImageDraw.Draw(layer)
        for position in range(-240, 540, 120):
            draw.rectangle(
                (position + start, 0, position + start + width - 1, 191),
                fill=color(shade, alpha),
            )
            y = position + start - offset
            draw.rectangle((0, y, 255, y + width - 1), fill=color(shade, alpha))
        image = Image.alpha_composite(image, layer)
    return image.convert("RGB")


def icon(kind):
    c = Canvas()
    ink, cream, pink, peach, rose = [
        COLORS[n] for n in ("charcoal", "cream", "pink", "peach", "rose")
    ]
    if kind in ("folder", "tab-files", "tab-folder"):
        c.box((3, 8, 15, 15), peach, ink, 2)
        c.box((2, 12, 30, 28), cream, ink, 3)
        c.box((3, 13, 29, 18), pink, radius=2)
        c.line([(7, 21), (25, 21)], peach, 2)
        c.box((17, 19, 25, 24), cream, rose, 1)
        c.line([(5, 26), (25, 26)], peach)
    elif kind in ("game", "tab-games", "system", "tab-system"):
        c.box((4, 3, 28, 15), cream, ink, 3)
        c.box((8, 6, 24, 12), peach, ink, 1)
        c.box((2, 16, 30, 29), pink, ink, 3)
        c.box((11, 19, 22, 26), cream, rose, 1)
        c.line([(6, 20), (6, 25)], ink)
        c.line([(4, 23), (8, 23)], ink)
        c.ellipse((25, 20, 27, 22), ink)
        c.ellipse((25, 25, 27, 27), ink)
    elif kind in ("application", "tab-apps"):
        c.box((3, 3, 29, 29), cream, ink, 5)
        for x, y, fill in (
            (7, 7, pink),
            (18, 7, peach),
            (7, 18, COLORS["stone"]),
            (18, 18, rose),
        ):
            c.box((x, y, x + 7, y + 7), fill, radius=2)
    elif kind in ("audio", "sound", "tab-media"):
        c.draw.arc((5 * 4, 4 * 4, 27 * 4, 27 * 4), 180, 360, fill=ink, width=3 * 4)
        c.box((3, 15, 9, 28), peach, ink, 2)
        c.box((23, 15, 29, 28), pink, ink, 2)
        c.line([(17, 13), (17, 23)], rose, 2)
        c.ellipse((11, 21, 18, 26), rose)
        c.line([(17, 13), (22, 15)], rose, 2)
    elif kind == "book":
        c.box((3, 4, 28, 29), peach, ink, 2)
        c.box((7, 4, 28, 26), cream, ink, 2)
        c.line([(10, 5), (10, 25)], rose)
        c.box((18, 3, 23, 14), pink, radius=1)
        c.line([(13, 18), (24, 18)], COLORS["stone"])
        c.line([(13, 22), (22, 22)], COLORS["stone"])
    elif kind in ("file", "text", "missing", "shortcut"):
        c.polygon([(6, 2), (21, 2), (28, 9), (28, 29), (6, 29)], ink)
        c.polygon([(8, 4), (20, 4), (26, 10), (26, 27), (8, 27)], cream)
        c.polygon([(20, 4), (20, 10), (26, 10)], pink)
        for y, end in ((14, 22), (18, 22), (22, 19)):
            c.line([(11, y), (end, y)], COLORS["muted"])
        if kind == "missing":
            c.ellipse((19, 18, 31, 31), rose, cream)
            c.line([(25, 21), (25, 26)], cream, 2)
            c.ellipse((24, 28, 26, 30), cream)
        if kind == "shortcut":
            c.polygon(
                [(15, 27), (15, 21), (23, 21), (23, 17), (31, 24), (23, 31), (23, 27)],
                rose,
            )
    elif kind in ("video", "download-play"):
        c.box((2, 5, 30, 27), ink, radius=3)
        c.box((7, 8, 25, 24), cream, radius=1)
        if kind == "video":
            c.polygon([(13, 12), (13, 21), (21, 16)], rose)
        for y in (9, 15, 21):
            c.box((3, y, 5, y + 2), peach)
            c.box((27, y, 29, y + 2), pink)
        if kind == "download-play":
            c.line([(16, 4), (16, 16)], rose, 3)
            c.polygon([(10, 12), (22, 12), (16, 19)], rose)
    elif kind == "image":
        c.box((3, 3, 29, 29), cream, ink, 2)
        c.box((6, 6, 26, 24), pink)
        c.ellipse((19, 8, 24, 13), cream)
        c.polygon([(6, 23), (13, 13), (19, 22), (23, 17), (26, 24)], rose)
    elif kind == "save":
        c.box((4, 3, 28, 29), ink, radius=2)
        c.box((8, 3, 24, 14), pink)
        c.box((10, 18, 24, 28), cream, radius=1)
        c.line([(13, 22), (21, 22)], peach, 2)
        c.box((18, 5, 22, 11), cream)
    elif kind == "archive":
        c.box((3, 8, 29, 28), peach, ink, 2)
        c.box((2, 5, 30, 11), cream, ink, 2)
        c.box((13, 6, 19, 27), pink)
        for y in range(8, 26, 4):
            c.line([(15, y), (18, y)], ink)
    elif kind in ("config", "settings"):
        teeth = []
        for i in range(64):
            radius = 14 if i % 8 in (1, 2, 3, 4) else 11
            angle = 2 * math.pi * i / 64
            teeth.append((16 + math.cos(angle) * radius, 16 + math.sin(angle) * radius))
        c.polygon(teeth, ink)
        c.ellipse((7, 7, 25, 25), peach)
        c.ellipse((10, 10, 22, 22), cream, rose, 2)
    elif kind == "camera":
        c.box((10, 5, 21, 11), peach, ink, 2)
        c.box((2, 10, 30, 28), ink, radius=3)
        c.box((4, 12, 28, 17), pink, radius=1)
        c.ellipse((9, 11, 25, 27), cream, rose, 2)
        c.ellipse((13, 15, 21, 23), ink)
        c.box((5, 8, 10, 11), rose, radius=1)
    elif kind == "pictochat":
        c.box((9, 4, 30, 21), peach, ink, 4)
        c.polygon([(22, 19), (28, 19), (28, 26)], ink)
        c.box((2, 11, 24, 27), cream, ink, 4)
        c.polygon([(5, 24), (12, 25), (5, 31)], ink)
        for x in (7, 13, 19):
            c.ellipse((x, 18, x + 2, 20), rose)
    elif kind in ("system-menu", "tab-home"):
        c.polygon([(2, 15), (16, 3), (30, 15)], ink)
        c.box((6, 14, 26, 29), cream, ink, 1)
        c.box((13, 19, 20, 29), pink, rose, 1)
        c.box((8, 17, 11, 21), peach)
    elif kind == "slot1":
        c.box((7, 3, 25, 30), ink, radius=2)
        c.box((9, 7, 23, 19), pink, cream, 1)
        c.box((11, 9, 21, 16), cream)
        for x in (11, 15, 19, 23):
            c.line([(x, 24), (x, 29)], peach, 2)
    else:
        raise ValueError("Missing authored icon: " + kind)
    return c.png()


def component(name):
    c = Canvas()
    ink, cream, rose, pink, stone = [
        COLORS[n] for n in ("charcoal", "cream", "rose", "pink", "stone")
    ]
    if name in (
        "header",
        "footer",
        "panel",
        "row",
        "row-selected",
        "tab-selected",
        "card",
        "card-selected",
        "icon-frame",
        "artwork-frame",
    ):
        selected = name in ("row-selected", "tab-selected", "card-selected")
        fill = (
            color("rose")
            if selected
            else (
                color("charcoal")
                if name == "footer"
                else color("cream", 170 if name in ("row", "card") else 255)
            )
        )
        if name in ("icon-frame", "artwork-frame"):
            fill = color("cream", 0)
        c.box((1, 2, 31, 31), color("charcoal", 85), radius=4)
        c.box((0, 0, 30, 29), fill, color("rose" if selected else "stone"), 4)
        highlight = cream if selected else pink if name == "footer" else COLORS["white"]
        c.line([(6, 2), (25, 2)], highlight)
        # Offset sewn corners replace the stock narrow selection rail.
        for x, y, sign in ((3, 4, 1), (27, 25, -1)):
            c.line(
                [(x, y + 3 * sign), (x, y), (x + 4 * sign, y)],
                cream if selected else color("rose", 170),
            )
        if name == "header":
            c.line([(6, 27), (24, 27)], pink)
    elif name.startswith("battery-"):
        c.box((2, 9, 27, 24), cream, ink, 2)
        c.box((28, 14, 30, 19), ink, radius=1)
        level = {
            "empty": 0,
            "low": 1,
            "half": 2,
            "high": 3,
            "full": 4,
            "charging": 3,
            "unknown": 0,
        }[name[8:]]
        for i in range(level):
            c.box((5 + i * 5, 12, 8 + i * 5, 21), rose)
        if name.endswith("charging"):
            c.polygon([(18, 6), (12, 17), (17, 17), (13, 28), (24, 13), (19, 13)], ink)
        if name.endswith("unknown"):
            c.line([(12, 13), (17, 13), (17, 17), (14, 18)], rose, 2)
            c.ellipse((13, 21, 15, 23), rose)
    elif name == "wireless-idle":
        for box in ((2, 5, 30, 33), (7, 11, 25, 31), (12, 17, 20, 27)):
            c.draw.arc(tuple(v * 4 for v in box), 215, 325, fill=ink, width=2 * 4)
        c.ellipse((14, 26, 18, 30), rose)
    elif name == "update-available":
        c.ellipse((2, 2, 30, 30), rose, cream, 2)
        c.line([(16, 24), (16, 9)], cream, 3)
        c.line([(10, 15), (16, 9), (22, 15)], cream, 3)
    elif name.startswith("check-"):
        c.box((4, 4, 28, 28), rose if name.endswith("on") else cream, ink, 5, 2)
        if name.endswith("on"):
            c.line([(9, 16), (14, 22), (24, 11)], cream, 3)
    elif name.startswith("toggle-"):
        on = name.endswith("on")
        c.box((1, 8, 31, 25), rose if on else stone, ink, 8)
        c.ellipse((16 if on else 3, 10, 29 if on else 16, 23), cream, ink)
    elif name.startswith("arrow-"):
        c.line([(11, 5), (23, 16), (11, 27)], cream, 6)
        c.line([(11, 5), (23, 16), (11, 27)], ink, 4)
        image = c.png()
        image.putalpha(image.getchannel("A").point(lambda a: round(a / 85) * 85))
        return image.rotate({"right": 0, "up": 90, "left": 180, "down": 270}[name[6:]])
    elif name.startswith("scroll-"):
        c.box(
            (6, 0, 26, 31),
            rose if name.endswith("thumb") else color("cream", 170),
            ink,
            6,
        )
        if name.endswith("thumb"):
            c.line([(11, 5), (21, 5)], pink, 2)
    elif name == "busy":
        c.line([(7, 4), (25, 4), (10, 27), (25, 27), (7, 4)], ink, 2)
        c.polygon([(11, 8), (22, 8), (16, 15)], pink)
        c.polygon([(16, 20), (22, 26), (10, 26)], rose)
    else:
        raise ValueError("Missing component: " + name)
    image = c.png()
    image.putalpha(image.getchannel("A").point(lambda a: round(a / 85) * 85))
    return image


def surfaces(folder):
    for bottom, name in ((False, "top"), (True, "bottom")):
        plaid(204 if bottom else 0).save(
            folder / "backgrounds" / (name + ".png"), optimize=True
        )
        surface = Image.new("RGBA", (256, 192))
        d = ImageDraw.Draw(surface)
        box = (6, 30, 249, 166) if bottom else (7, 27, 248, 173)
        d.rounded_rectangle(
            box, radius=7, fill=color("cream", 170), outline=color("white", 170)
        )
        surface.save(
            folder / "backgrounds" / ("material-" + name + ".png"), optimize=True
        )
    for focused, name in ((False, "material"), (True, "focus-material")):
        image = plaid(35 if focused else 0).convert("L")
        field = Image.new("P", image.size)
        field.putpalette([c for i in range(256) for c in (min(i, 15) * 17,) * 3])
        # Low-amplitude, continuous fields; all fine seams stay in the slice edges.
        field.putdata(
            [
                max(0, min(15, round((132 + (v - 190) * 0.05) / 17)))
                for v in image.tobytes()
            ]
        )
        field.save(folder / "components" / (name + ".png"), optimize=True)


def cues(folder):
    rate = 16000
    for name, frequency, duration in (
        ("cursor", 940, 0.035),
        ("confirm", 1220, 0.09),
        ("back", 610, 0.07),
    ):
        samples = array("h")
        for i in range(round(rate * duration)):
            t = i / rate
            envelope = (
                min(1, t / 0.003) * math.exp(-t * 55) * min(1, (duration - t) / 0.008)
            )
            tone = math.sin(2 * math.pi * frequency * t) + 0.18 * math.sin(
                2 * math.pi * frequency * 2 * t
            )
            samples.append(round(4200 * envelope * tone))
        with wave.open(str(folder / "sounds" / (name + ".wav")), "wb") as output:
            output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            output.writeframes(samples.tobytes())


def fonts(folder, download=False):
    packer = converter("pack_theme_font")
    from theme_font_sources import verified_source

    lock = json.loads((ROOT / "config/theme-fonts.json").read_text())["faces"][
        "atkinsonhyperlegible"
    ]
    body = verified_source(
        "atkinsonhyperlegible", "font", lock["font"], download=download
    )
    license_file = verified_source(
        "atkinsonhyperlegible", "license", lock["license"], download=download
    )
    for path, kind in ((body, "font"), (license_file, "license")):
        if hashlib.sha256(path.read_bytes()).hexdigest() != lock[kind]["sha256"]:
            raise ValueError("Body font differs from the pinned source")
    heading = ROOT / "source/fonts/danielle-plaid/Chewy-Regular.ttf"
    if (
        hashlib.sha256(heading.read_bytes()).hexdigest()
        != "7cf75ea288f82fd20badea8ab4da7a656a96a7277c170811e813b3d3d6294147"
    ):
        raise ValueError("Chewy source differs from the reviewed font")
    (folder / "fonts/ui.dsfont").write_bytes(
        packer.pack_font(body, 12, 10, True, proportional=True, height=12, edge_shift=2)
    )
    (folder / "fonts/heading.dsfont").write_bytes(
        packer.pack_font(
            heading, 14, 12, True, proportional=True, height=16, edge_shift=2
        )
    )
    shutil.copy2(license_file, folder / "fonts/OFL-Atkinson.txt")
    shutil.copy2(
        heading.with_name("LICENSE-Chewy.txt"), folder / "fonts/LICENSE-Chewy.txt"
    )
    return body, heading


def intro(folder, heading):
    import pack_splash

    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        for screen, offset in (("top", 0), ("bottom", 204)):
            image = plaid(offset)
            d = ImageDraw.Draw(image)
            d.rounded_rectangle(
                (26, 61, 230, 129),
                radius=9,
                fill=COLORS["cream"],
                outline=COLORS["stone"],
                width=2,
            )
            title = "Danielle Plaid" if screen == "top" else "Gloam Shell NDX"
            font = ImageFont.truetype(str(heading), 26 if screen == "top" else 23)
            d.text((128, 96), title, font=font, anchor="mm", fill=COLORS["charcoal"])
            image.save(temp / (screen + ".png"))
        data = pack_splash.build(
            top=temp / "top.png",
            bottom=temp / "bottom.png",
            duration=1.0,
            poster=0.9,
            effect="fade",
            transition=0.35,
            background=COLORS["cream"],
            compress=True,
        )
        (folder / "splash.gsp").write_bytes(data)


def build(download=False):
    folder = ROOT / "themes" / ID
    for name in ("backgrounds", "components", "icons", "fonts", "sounds", "motion"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    packer = converter("pack_theme_assets")
    surfaces(folder)
    for name in packer.ICONS:
        icon(name).save(folder / "icons" / (name + ".png"), optimize=True)
    for name in packer.COMPONENTS:
        component(name).save(folder / "components" / (name + ".png"), optimize=True)
    body, heading = fonts(folder, download)
    cues(folder)
    frames = []
    for frame in range(8):
        c = Canvas()
        x = 5 + frame * 3
        c.line([(4, 23), (28, 23)], COLORS["stone"], 2)
        c.line([(x, 23), (x + 2, 17), (x + 5, 23)], COLORS["rose"], 2)
        frames.append(packer.sprite(c.png()))
    (folder / "motion/ambient.gtm").write_bytes(
        b"GLMFX001" + bytes([8, 32, 32, 0, 0, 0, 0, 0]) + b"".join(frames)
    )
    config = """[theme]
version=2
name=Danielle Plaid
header=Gloam Shell NDX

[colors]
background=#fff8ee
surface=#fff8ee
line=#b1a6a0
text=#3b3436
muted=#67595b
accent=#8c4f65
ink=#fff8ee
selection_text=#fff8ee
tab_text=#fff8ee
header_text=#3b3436
header_link_text=#8c4f65
footer_text=#fff8ee

[fonts]
ui=fonts/ui.dsfont
heading=fonts/heading.dsfont

[layout]
top_layout=gallery
tabs_position=bottom
tab_style=labels
tab_highlight=skin
tab_visible=3
tab_gap=4
chrome=full
content_opacity=100
top_content_opacity=100
bottom_content_opacity=100
view=extended
icon_size=medium
row_padding=3
large_grid_columns=3

[backgrounds]
top=backgrounds/top.png
bottom=backgrounds/bottom.png
top_surface=backgrounds/material-top.png
bottom_surface=backgrounds/material-bottom.png
strength=100

[icons]
directory=icons

[components]
directory=components
border=6
alpha=coverage
controls=on
fill=stretch
material=components/material.png
focus_material=components/focus-material.png

[audio]
cursor=sounds/cursor.wav
confirm=sounds/confirm.wav
back=sounds/back.wav

[motion]
ambient=motion/ambient.gtm
ambient_ticks=18
focus=off

[assets]
prepared=assets.gfx
"""
    (folder / "theme.ini").write_text(config)
    intro(folder, heading)
    (folder / "assets.gfx").write_bytes(packer.pack(folder))
    print(
        "Built full Danielle Plaid artwork, controls, fonts, cues, motion, splash and prepared assets."
    )


def personal_copy(source, output):
    source = source.resolve()
    output = output.resolve()
    if output == ROOT / "themes" / ID or output.is_relative_to(ROOT / "themes"):
        raise ValueError("Private music must stay outside public theme folders.")
    if not (
        source.is_file() and source.suffix.lower() in (".wav", ".mp3", ".ogg", ".flac")
    ):
        raise ValueError("Select a locally supplied music file.")
    # Validate conversion before replacing an existing personal theme or recording.
    with tempfile.TemporaryDirectory(prefix="gloam-personal-music-") as temporary:
        converted = Path(temporary) / "loop.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(source),
                "-ac",
                "1",
                "-ar",
                "9600",
                "-c:a",
                "pcm_s16le",
                "-map_metadata",
                "-1",
                "-fflags",
                "+bitexact",
                str(converted),
            ],
            check=True,
        )
        with wave.open(str(converted), "rb") as audio:
            if audio.getnframes() * 2 > 1024 * 1024:
                raise ValueError(
                    "The full track exceeds Gloam's music cap; choose a shorter loop."
                )
        shutil.copytree(ROOT / "themes" / ID, output, dirs_exist_ok=True)
        shutil.copy2(converted, output / "sounds/loop.wav")
    p = output / "theme.ini"
    p.write_text(p.read_text().replace("[audio]\n", "[audio]\nmusic=sounds/loop.wav\n"))
    (output / "MUSIC.md").write_text(
        "Personal music supplied by the SD owner. Not part of the public theme pack.\nThe entire source loop was resampled to mono PCM16 at 9600 Hz, without trimming or gain changes.\n"
    )
    print("Prepared private version with the complete supplied music loop:", output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download-fonts", action="store_true")
    parser.add_argument("--personal-music", type=Path)
    parser.add_argument("--personal-output", type=Path)
    args = parser.parse_args()
    if bool(args.personal_music) != bool(args.personal_output):
        parser.error("Both personal options are required together")
    build(args.download_fonts)
    if args.personal_music:
        personal_copy(args.personal_music, args.personal_output)


if __name__ == "__main__":
    main()
