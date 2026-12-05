# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline material, control and sound authoring for console/material packs.

Only prepared images, a bounded 16px accent and short PCM cues reach the DSi.
Full-screen shade fields avoid repeating a tiny texture behind every control.
"""

import json
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SPECS = json.loads((ROOT / "config/console-material-themes.json").read_text())["themes"]
KEYS = "background surface line text muted accent ink".split()
COMPONENTS = (
    "header footer panel row-selected tab-selected card card-selected row icon-frame artwork-frame "
    "battery-empty battery-low battery-half battery-high battery-full battery-charging battery-unknown "
    "wireless-idle update-available check-off check-on toggle-off toggle-on "
    "arrow-left arrow-right arrow-up arrow-down scroll-track scroll-thumb busy"
).split()


def rgb(color):
    return np.array(ImageColor.getrgb(color), dtype=float)


def rgba(color, alpha=255):
    return (*ImageColor.getrgb(color), alpha)


def palette(theme):
    return dict(zip(KEYS, SPECS[theme]["colors"]))


def coverage(image):
    image.putalpha(image.getchannel("A").point(lambda a: round(a / 85) * 85))
    return image


def shape(draw, style, bounds, fill, outline=None, width=1):
    x, y, r, b = bounds
    if style == "hardware":
        draw.rounded_rectangle(bounds, 3, fill=fill, outline=outline, width=width)
    elif style == "cube":
        points = [
            (x + 4, y),
            (r - 3, y),
            (r, y + 3),
            (r, b - 4),
            (r - 4, b),
            (x + 3, b),
            (x, b - 3),
            (x, y + 4),
        ]
        draw.polygon(points, fill=fill)
        if outline:
            draw.line(points + [points[0]], fill=outline, width=width)
    elif style == "glass":
        points = [
            (x + 4, y),
            (r - 4, y),
            (r, y + 4),
            (r, b - 4),
            (r - 4, b),
            (x + 4, b),
            (x, b - 4),
            (x, y + 4),
        ]
        draw.polygon(points, fill=fill)
        if outline:
            draw.line(points + [points[0]], fill=outline, width=width)
    else:
        radius = {
            "channels": 7,
            "orbital": 4,
            "water": 8,
            "spiral": 5,
            "wave": 3,
            "bubble": 11,
            "observatory": 6,
        }[style]
        draw.rounded_rectangle(bounds, radius, fill=fill, outline=outline, width=width)


def skin(theme, name):
    s = SPECS[theme]
    c = palette(theme)
    style = s["material"]
    a, b = s["secondary"]
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    if name == "icon-frame":
        return image
    selected = name in ("row-selected", "tab-selected", "card-selected")
    card = name in ("card", "card-selected", "artwork-frame")
    base = c["accent"] if selected else c["surface"]
    alpha = 170 if name in ("row", "card", "artwork-frame") else 255
    mask = Image.new("L", (32, 32))
    md = ImageDraw.Draw(mask)
    shape(md, style, (0, 0, 31, 31), 255)
    y, x = np.mgrid[:32, :32]
    shade = np.zeros((32, 32), dtype=float)
    # The center remains quiet: border highlights carry the material identity.
    if style == "hardware":
        shade = 8 * np.exp(-(((y - 3) / 2) ** 2)) - 5 * np.exp(-(((y - 29) / 2) ** 2))
    elif style == "channels":
        shade = 5 * np.cos(y / 12) + 3 * np.exp(-(((y - 5) / 4) ** 2))
    elif style == "orbital":
        shade = 6 * np.sin(y / 18) + 4 * np.exp(-(((y - 2) / 3) ** 2))
    elif style == "water":
        shade = 11 * np.exp(-(((y - 5) / 5) ** 2)) - 7 * y / 31
    elif style == "spiral":
        shade = 5 * np.cos(y / 10)
    elif style == "cube":
        shade = 5 * (1 - x / 31) - 6 * y / 31
    elif style == "wave":
        shade = 7 * np.exp(-(((y - 4) / 4) ** 2)) - 4 * y / 31
    elif style == "bubble":
        shade = 12 * np.exp(-(((y - 5) / 5) ** 2)) - 5 * y / 31
    elif style == "observatory":
        shade = 5 * np.cos(x / 17) + 4 * np.exp(-(((y - 3) / 3) ** 2))
    elif style == "glass":
        shade = 7 * np.sin((x + y) / 18)
    pixels = np.empty((32, 32, 4), dtype=np.uint8)
    pixels[:, :, :3] = np.clip(rgb(base)[None, None, :] + shade[:, :, None], 0, 255)
    pixels[:, :, 3] = np.where(np.array(mask) > 0, alpha, 0)
    image = Image.fromarray(pixels)
    d = ImageDraw.Draw(image)
    edge = c["line"]
    light = (
        "#fff9ed" if style in ("bubble", "spiral", "orbital", "channels") else "#abc4d3"
    )
    shape(
        d,
        style,
        (0, 0, 31, 31),
        None,
        rgba(edge),
        2 if style in ("glass", "observatory") else 1,
    )
    if style == "hardware":
        d.arc((2, 2, 29, 29), 185, 265, fill=rgba(light, 170), width=2)
        d.rectangle((23, 1, 29, 3), fill=rgba(a))
        d.rectangle((3, 28, 10, 30), fill=rgba(b))
    elif style == "channels":
        d.arc((2, 2, 16, 15), 185, 270, fill=rgba("#ffffff"), width=2)
        d.arc((17, 17, 29, 29), 0, 85, fill=rgba(a, 170), width=2)
    elif style == "orbital":
        d.line((6, 2, 25, 2), fill=rgba(light))
        d.line((6, 29, 25, 29), fill=rgba(a))
        if selected:
            d.ellipse((1, 1, 5, 5), fill=rgba(b))
    elif style == "water":
        d.arc((2, 2, 21, 15), 190, 265, fill=rgba("#ffffff", 170), width=2)
        d.arc((20, 23, 29, 30), 0, 70, fill=rgba(a), width=2)
    elif style == "spiral":
        d.line((6, 2, 25, 2), fill=rgba("#ffffff"))
        d.arc((21, 21, 29, 29), -30, 220, fill=rgba(b), width=2)
        if card:
            d.arc((2, 2, 15, 15), 185, 270, fill=rgba(a), width=2)
    elif style == "cube":
        d.line([(1, 5), (5, 1), (26, 1)], fill=rgba(light, 170), width=2)
        d.line([(30, 5), (30, 26), (26, 30)], fill=rgba(a), width=2)
        if selected:
            d.rectangle((2, 26, 5, 29), fill=rgba(b))
    elif style == "wave":
        d.line((3, 2, 27, 2), fill=rgba(light, 170))
        d.arc((7, 23, 37, 32), 180, 270, fill=rgba(a), width=2)
    elif style == "bubble":
        d.arc((3, 2, 26, 15), 185, 260, fill=rgba("#ffffff"), width=2)
        d.arc((5, 21, 28, 29), 5, 80, fill=rgba(b), width=2)
        d.ellipse((4, 5, 6, 7), fill=rgba("#ffffff"))
    elif style == "observatory":
        for x, y in [(4, 4), (27, 4), (4, 27), (27, 27)]:
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=rgba(b if selected else a))
        d.line((9, 2, 22, 2), fill=rgba("#d1d7c6", 170))
    elif style == "glass":
        for points, color in [
            ([(1, 5), (5, 1), (10, 1)], a),
            ([(21, 1), (26, 1), (30, 5)], b),
            ([(1, 26), (5, 30), (11, 30)], b),
            ([(22, 30), (26, 30), (30, 26)], a),
        ]:
            d.line(points, fill=rgba(color), width=2)
    return coverage(image)


def control(theme, name):
    c = palette(theme)
    s = SPECS[theme]
    a, b = s["secondary"]
    style = s["material"]
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    ink = rgba(c["text"])
    accent = rgba(c["accent"])
    edge = rgba(c["line"])
    rounded = style not in ("hardware", "cube", "glass")
    if name.startswith("battery-"):
        d.rounded_rectangle(
            (3, 9, 27, 23),
            3 if rounded else 1,
            fill=rgba(c["surface"]),
            outline=ink,
            width=2,
        )
        d.rectangle((28, 13, 30, 19), fill=ink)
        level = {
            "empty": 0,
            "low": 1,
            "half": 2,
            "high": 3,
            "full": 4,
            "charging": 4,
            "unknown": 0,
        }[name[8:]]
        if level:
            d.rectangle((6, 12, 6 + 4 * level, 20), fill=rgba(b if level == 1 else a))
        if name.endswith("charging"):
            d.line([(18, 9), (12, 17), (19, 17), (14, 25)], fill=ink, width=2)
        if name.endswith("unknown"):
            d.text((11, 9), "?", fill=ink)
    elif name == "wireless-idle":
        for r in (7, 12):
            d.arc((16 - r, 23 - r, 16 + r, 23 + r), 215, 325, fill=ink, width=2)
        d.ellipse((14, 23, 18, 27), fill=rgba(a))
    elif name == "update-available":
        d.ellipse((4, 3, 28, 29), fill=accent, outline=edge, width=2)
        d.line([(16, 7), (16, 22), (10, 16)], fill=rgba(c["ink"]), width=2)
        d.line((16, 22, 22, 16), fill=rgba(c["ink"]), width=2)
    elif name.startswith("check-"):
        d.rounded_rectangle(
            (5, 5, 27, 27),
            4 if rounded else 1,
            fill=rgba(c["surface"]),
            outline=ink,
            width=2,
        )
        if name == "check-on":
            d.line([(9, 16), (14, 21), (24, 10)], fill=accent, width=3)
    elif name.startswith("toggle-"):
        on = name == "toggle-on"
        d.rounded_rectangle(
            (2, 8, 30, 24), 8, fill=accent if on else rgba(c["muted"]), outline=edge
        )
        x = 22 if on else 10
        d.ellipse(
            (x - 6, 10, x + 6, 22),
            fill=rgba(c["ink"] if on else c["surface"]),
            outline=edge,
        )
    elif name.startswith("arrow-"):
        pts = {
            "left": [(21, 7), (11, 16), (21, 25)],
            "right": [(11, 7), (21, 16), (11, 25)],
            "up": [(7, 21), (16, 11), (25, 21)],
            "down": [(7, 11), (16, 21), (25, 11)],
        }[name[6:]]
        d.line(pts, fill=ink, width=3)
    elif name == "scroll-track":
        d.rounded_rectangle(
            (12, 0, 19, 31), 3, fill=rgba(c["surface"], 170), outline=edge
        )
    elif name == "scroll-thumb":
        d.rounded_rectangle(
            (9, 1, 22, 30), 5 if rounded else 2, fill=accent, outline=edge
        )
        for y in (12, 16, 20):
            d.line((12, y, 19, y), fill=rgba(c["ink"]))
    elif name == "busy":
        for i in range(8):
            t = i * math.tau / 8
            x = 16 + 10 * math.cos(t)
            y = 16 + 10 * math.sin(t)
            d.ellipse(
                (x - 2, y - 2, x + 2, y + 2),
                fill=rgba(a if i % 2 else b, 85 if i < 3 else 170 if i < 5 else 255),
            )
    return coverage(image)


def material(theme, focused=False):
    style = SPECS[theme]["material"]
    y, x = np.mgrid[:192, :256]
    # Prepared broad fields: no per-frame effects and no repeating texture tile.
    v = np.full((192, 256), 128.0)
    if style == "hardware":
        v += 3 * np.cos(x / 79) + 2 * np.sin(y / 43)
    elif style == "channels":
        v += 7 * np.exp(-(((y - 24) / 50) ** 2)) - 3 * y / 192
    elif style == "orbital":
        v += 6 * np.sin((x + 2 * y) / 140)
    elif style == "water":
        v += 5 * np.sin(x / 81 + y / 64) + 3 * np.cos(x / 38 - y / 77)
    elif style == "spiral":
        v += 5 * np.cos((x - y) / 160)
    elif style == "cube":
        v += np.where(x > y, 4, -3) + 3 * np.cos(y / 100)
    elif style == "wave":
        v += 6 * np.exp(-(((y - 90 - 20 * np.sin(x / 81)) / 27) ** 2))
    elif style == "bubble":
        v += 9 * np.exp(-((x - 72) ** 2 + (y - 24) ** 2) / 10000)
    elif style == "observatory":
        v += 4 * np.sin(x / 110) + 5 * np.exp(-(((y - 16) / 45) ** 2))
    elif style == "glass":
        v += 4 * np.sin((x + y) / 62) + 3 * np.cos((x - y) / 83)
    if focused:
        v += 3
    a = np.clip(v, 0, 255).astype("uint8")
    return Image.fromarray(np.stack([a, a, a], axis=2))


def reading_surface(theme, screen):
    s = SPECS[theme]
    c = palette(theme)
    y, x = np.mgrid[:192, :256]
    base = rgb(c["background"])
    pixels = np.zeros((192, 256, 4), dtype=np.uint8)
    pixels[:, :, :3] = base
    if screen == "bottom":
        alpha = np.where((y < 43) | (y >= 177), 210, 45)
    elif s["layout"] == "scene":
        alpha = np.where((y < 24) | (y >= 118), 205, 0)
    else:
        alpha = np.where((y < 24) | (y >= 151), 205, 125)
    if theme == "saturn-orbit" and screen == "top":
        # Panorama's name/dock stay on a pale surface; the orbital view stays vivid.
        alpha = np.where(y < 24, 225, np.where(y >= 115, 210, 0))
    if theme == "saturn-orbit" and screen == "bottom":
        # The Shelf caption and count are outside the card skins. Taper the
        # reading surface inward so the disc art stays visible between them.
        caption = np.clip((y - 141) * 19, 0, 158)
        count = np.clip((57 - y) * 14, 0, 132)
        alpha = np.maximum(alpha, np.maximum(caption, count))
    if theme == "stained-glass" and screen == "top":
        # Index letters and group hints are outside the themed row skins.
        # Fade the backing into the artwork before the numbered side rail.
        horizontal = np.minimum(
            np.clip((x - 3) * 24, 0, 221), np.clip((178 - x) * 24, 0, 221)
        )
        vertical = np.minimum(
            np.clip((y - 22) * 30, 0, 221), np.clip((177 - y) * 30, 0, 221)
        )
        alpha = np.maximum(alpha, np.minimum(horizontal, vertical))
    pixels[:, :, 3] = alpha
    return Image.fromarray(pixels)


def ambient(theme, frame):
    style = SPECS[theme]["material"]
    c = palette(theme)
    a, b = SPECS[theme]["secondary"]
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    phase = frame * math.tau / 8
    if style == "hardware":
        d.ellipse((4, 4, 28, 28), outline=rgba(c["line"]), width=3)
        d.arc(
            (5, 5, 27, 27), frame * 45, frame * 45 + 65, fill=rgba(c["accent"]), width=3
        )
    elif style == "channels":
        for i, (x, y) in enumerate([(5, 5), (18, 5), (5, 18), (18, 18)]):
            d.rounded_rectangle(
                (x, y, x + 9, y + 9),
                3,
                fill=rgba(a if i == frame % 4 else "#dce5ea"),
                outline=rgba(c["text"]),
            )
    elif style in ("water", "bubble"):
        for i in range(3):
            x = 7 + i * 9
            y = (27 - frame * 3 + i * 7) % 25 + 3
            r = 3 + (i % 2)
            d.ellipse(
                (x - r, y - r, x + r, y + r),
                outline=rgba(a if i % 2 else c["text"]),
                width=2,
            )
    elif style == "orbital":
        d.ellipse((8, 8, 24, 24), fill=rgba(a))
        d.arc((2, 11, 30, 22), 0, 350, fill=rgba(b), width=2)
        x = 16 + int(13 * math.cos(phase))
        y = 16 + int(5 * math.sin(phase))
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rgba(c["text"]))
    elif style == "spiral":
        points = []
        for i in range(75):
            t = i * math.tau / 35
            r = 1 + i / 7
            points.append(
                (16 + r * math.cos(t + phase / 8), 16 + r * math.sin(t + phase / 8))
            )
        d.line(points, fill=rgba(b), width=3)
    elif style == "cube":
        shift = int(2 * math.sin(phase))
        d.polygon(
            [(16, 3 + shift), (28, 10 + shift), (16, 18 + shift), (4, 10 + shift)],
            fill=rgba(a),
        )
        d.polygon(
            [(4, 10 + shift), (16, 18 + shift), (16, 30), (4, 23)],
            fill=rgba(c["accent"]),
        )
        d.polygon(
            [(16, 18 + shift), (28, 10 + shift), (28, 23), (16, 30)], fill=rgba(b)
        )
    elif style == "wave":
        d.line(
            [(x, 16 + int(4 * math.sin(x / 7 + phase))) for x in range(2, 30)],
            fill=rgba(c["text"]),
            width=3,
        )
        d.line(
            [(x, 20 + int(3 * math.sin(x / 9 + phase))) for x in range(2, 30)],
            fill=rgba(a),
            width=2,
        )
    elif style == "observatory":
        d.arc((4, 4, 28, 28), 170, 370, fill=rgba(a), width=2)
        for x in range(9, 25, 7):
            points = [(x, 15), (x + int(2 * math.sin(phase)), 23), (x, 28)]
            d.line(points, fill=rgba(b), width=2)
    else:
        points = [(16, 3), (27, 10), (27, 23), (16, 29), (5, 23), (5, 10)]
        d.polygon(points, fill=rgba(a))
        d.line(points + [points[0]], fill=rgba(c["line"]), width=2)
        d.line([(16, 3), (16, 29)], fill=rgba(b), width=2)
        if frame % 4 < 2:
            d.line((10, 9, 20, 19), fill=rgba("#fff8e2"), width=2)
    return im


def cues(theme, folder):
    rate = 16000
    # Short, quiet UI feedback only; background music is separately licensed.
    voices = {
        "hardware": (220, 1.5),
        "channels": (720, 2),
        "orbital": (440, 1.25),
        "water": (540, 1.5),
        "spiral": (600, 2),
        "cube": (330, 1.5),
        "wave": (480, 2),
        "bubble": (780, 1.25),
        "observatory": (360, 1.5),
        "glass": (880, 1.5),
    }
    base, harmonic = voices[SPECS[theme]["material"]]
    for name, duration, ratio in [
        ("cursor", 0.045, 1),
        ("confirm", 0.11, 1.5),
        ("back", 0.075, 0.75),
    ]:
        t = np.arange(int(rate * duration)) / rate
        envelope = (1 - np.exp(-t * 550)) * np.exp(-t / (duration / 3))
        signal = np.sin(math.tau * base * ratio * t) + 0.22 * np.sin(
            math.tau * base * ratio * harmonic * t
        )
        if name == "confirm":
            signal += 0.16 * np.sin(math.tau * base * ratio * 2 * t)
        pcm = np.clip(signal * envelope * 0.12, -1, 1)
        raw = (pcm * 32767).astype("<i2").tobytes()
        with wave.open(str(folder / f"{name}.wav"), "wb") as f:
            f.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            f.writeframes(raw)
