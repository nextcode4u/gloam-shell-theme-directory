# SPDX-License-Identifier: GPL-3.0-or-later
"""Original controls and full-image material fields for the fan-theme collection.

All shading is prepared offline. Runtime files retain Gloam's existing bounded
sprites, four-level component coverage and a single small ambient accent.
"""

import json
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SPECS = json.loads(
    (ROOT / "config/pop-culture-themes.json").read_text(encoding="utf-8")
)["themes"]
KEYS = "background surface line text muted accent ink".split()
COMPONENTS = "header footer panel row-selected tab-selected card card-selected row icon-frame artwork-frame battery-empty battery-low battery-half battery-high battery-full battery-charging battery-unknown wireless-idle update-available check-off check-on toggle-off toggle-on arrow-left arrow-right arrow-up arrow-down scroll-track scroll-thumb busy".split()
SECONDARY = {
    "print": ("#50bdcb", "#e6bc65"),
    "instrument": ("#dd7639", "#8dbf63"),
    "post": ("#b85b50", "#91a97c"),
    "celestial": ("#d6b569", "#8bb7c5"),
    "forest": ("#b84841", "#a99551"),
    "jazz": ("#ce6d48", "#5eaaa3"),
    "rain": ("#b8544e", "#86aaa2"),
    "ink": ("#fc8a7d", "#67d5d4"),
    "nautical": ("#b94c41", "#bc984d"),
    "cartoon": ("#f6c34f", "#64beb3"),
}


def rgba(color, alpha=255):
    return (*ImageColor.getrgb(color), alpha)


def palette(theme):
    return dict(zip(KEYS, SPECS[theme]["colors"]))


def coverage(image):
    """Quantize exactly once to the component renderer's four alpha levels."""
    image.putalpha(image.getchannel("A").point(lambda a: round(a / 85) * 85))
    return image


def outline(draw, style, fill, edge, *, inset=0, width=1):
    a, b = inset, 31 - inset
    if style == "print":
        draw.polygon(
            [
                (a + 3, a),
                (b - 2, a + 1),
                (b, a + 4),
                (b - 1, b - 2),
                (b - 4, b),
                (a, b - 1),
            ],
            fill=fill,
        )
        draw.line(
            [
                (a + 3, a),
                (b - 2, a + 1),
                (b, a + 4),
                (b - 1, b - 2),
                (b - 4, b),
                (a, b - 1),
                (a + 3, a),
            ],
            fill=edge,
            width=width,
        )
    elif style == "instrument":
        draw.polygon(
            [(a + 3, a), (b, a), (b, b - 3), (b - 3, b), (a, b), (a, a + 3)], fill=fill
        )
        draw.line(
            [
                (a + 3, a),
                (b, a),
                (b, b - 3),
                (b - 3, b),
                (a, b),
                (a, a + 3),
                (a + 3, a),
            ],
            fill=edge,
            width=width,
        )
    elif style == "jazz":
        draw.rectangle((a, a, b, b), fill=fill, outline=edge, width=width)
    elif style == "forest":
        draw.rounded_rectangle(
            (a, a, b, b), radius=3, fill=fill, outline=edge, width=width
        )
    elif style == "nautical":
        draw.polygon(
            [
                (a + 2, a),
                (a + 9, a + 1),
                (b - 8, a),
                (b, a + 2),
                (b - 1, b - 8),
                (b, b - 2),
                (b - 9, b),
                (a + 2, b - 1),
                (a, b - 10),
                (a + 1, a + 8),
            ],
            fill=fill,
        )
        draw.line(
            [(a + 2, a), (a + 9, a + 1), (b - 8, a), (b, a + 2)], fill=edge, width=width
        )
        draw.line([(a + 2, b - 1), (b - 9, b), (b, b - 2)], fill=edge, width=width)
    elif style == "ink":
        draw.rounded_rectangle(
            (a + 1, a, b - 1, b), radius=6, fill=fill, outline=edge, width=width
        )
        draw.ellipse((a, a + 4, a + 5, a + 10), fill=fill, outline=edge)
        draw.ellipse((b - 4, b - 10, b, b - 4), fill=fill, outline=edge)
    else:
        draw.rounded_rectangle(
            (a, a, b, b),
            radius={"post": 4, "celestial": 6, "rain": 5, "cartoon": 5}[style],
            fill=fill,
            outline=edge,
            width=width,
        )


def skin(theme, name):
    s = SPECS[theme]
    c = palette(theme)
    style = s["material"]
    secondary, tertiary = SECONDARY[style]
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    if name == "icon-frame":
        return image
    selected = name in ("row-selected", "tab-selected", "card-selected")
    is_card = name in ("card", "card-selected", "artwork-frame")
    base = c["accent"] if selected else c["surface"]
    alpha = 170 if name in ("row", "card", "artwork-frame") else 255
    outline(
        d,
        style,
        rgba(base, alpha),
        rgba(c["line"]),
        width=2 if style == "cartoon" else 1,
    )
    if theme == "ink-exchange" and name == "card":
        # Grid labels sit near the lower slice. Give them a solid ink bed
        # without hiding the background through the rest of the tile.
        d.rectangle((3, 20, 28, 27), fill=rgba(base))
    # Embellishments stay inside the six-pixel slice edge, outside live text.
    if style == "print":
        d.polygon([(2, 2), (9, 2), (2, 5)], fill=rgba(secondary))
        d.line((23, 29, 28, 29), fill=rgba(tertiary), width=2)
    elif style == "instrument":
        d.rectangle((2, 2, 5, 4), fill=rgba(secondary))
        d.line((26, 27, 29, 24), fill=rgba(tertiary), width=2)
        if is_card:
            for x, y in [(3, 3), (28, 3), (3, 28), (28, 28)]:
                d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=rgba(c["muted"]))
    elif style == "post":
        d.line((5, 2, 26, 2), fill=rgba("#fff8e5"))
        d.line((4, 29, 27, 29), fill=rgba(tertiary))
        for x in range(5, 29, 5):
            d.point((x, 30), fill=rgba(c["line"]))
        if selected:
            d.ellipse((1, 2, 5, 6), fill=rgba(secondary))
    elif style == "celestial":
        d.arc((1, 1, 9, 9), 180, 270, fill=rgba(secondary), width=2)
        d.arc((22, 22, 30, 30), 0, 90, fill=rgba(secondary), width=2)
        d.line((12, 2, 23, 2), fill=rgba(secondary))
        d.point((27, 4), fill=rgba(tertiary))
    elif style == "forest":
        d.line((3, 3, 28, 3), fill=rgba(tertiary))
        d.line((3, 28, 28, 28), fill=rgba(tertiary))
        if selected:
            d.polygon(
                [(24, 0), (28, 0), (28, 6), (26, 4), (24, 6)], fill=rgba(secondary)
            )
    elif style == "jazz":
        d.rectangle((0, 0, 7, 2), fill=rgba(secondary))
        d.rectangle((26, 25, 31, 31), fill=rgba(tertiary))
        d.rectangle((29, 25, 31, 28), fill=rgba(base))
    elif style == "rain":
        d.line((5, 2, 26, 2), fill=rgba("#becdc0", 170))
        d.line((5, 29, 26, 29), fill=rgba(secondary))
        d.ellipse((-2, 13, 2, 17), fill=(0, 0, 0, 0))
        d.ellipse((29, 13, 33, 17), fill=(0, 0, 0, 0))
    elif style == "ink":
        d.line((7, 2, 23, 2), fill=rgba(secondary), width=2)
        d.line((8, 29, 24, 29), fill=rgba(tertiary), width=2)
    elif style == "nautical":
        d.line((4, 3, 27, 3), fill=rgba(tertiary))
        d.line((4, 28, 27, 28), fill=rgba(tertiary))
        if selected:
            d.ellipse((24, 25, 29, 30), fill=rgba(secondary))
    elif style == "cartoon":
        d.arc((2, 2, 13, 13), 185, 270, fill=rgba(tertiary), width=2)
        d.ellipse((24, 26, 28, 30), fill=rgba(secondary))
    return coverage(image)


def control(theme, name):
    c = palette(theme)
    style = SPECS[theme]["material"]
    a, b = SECONDARY[style]
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    ink = rgba(c["text"])
    edge = rgba(c["line"])
    accent = rgba(c["accent"])
    if name.startswith("battery-"):
        d.rounded_rectangle(
            (3, 9, 27, 23), 2, fill=rgba(c["surface"]), outline=ink, width=2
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
            d.rectangle((6, 12, 6 + 4 * level, 20), fill=rgba(a if level == 1 else b))
        if name.endswith("charging"):
            d.line([(17, 10), (12, 16), (18, 16), (14, 23)], fill=ink, width=2)
        if name.endswith("unknown"):
            d.line([(12, 13), (17, 13), (17, 16), (14, 18)], fill=ink, width=2)
            d.point((14, 20), fill=ink)
    elif name == "wireless-idle":
        for r in (7, 12):
            d.arc((16 - r, 22 - r, 16 + r, 22 + r), 215, 325, fill=ink, width=2)
        d.ellipse((14, 22, 18, 26), fill=rgba(b))
    elif name == "update-available":
        d.rounded_rectangle((8, 3, 24, 29), 4, fill=accent, outline=edge, width=2)
        d.line((16, 7, 16, 20), fill=rgba(c["ink"]), width=2)
        d.line([(11, 16), (16, 21), (21, 16)], fill=rgba(c["ink"]), width=2)
    elif name.startswith("check-"):
        d.rounded_rectangle(
            (5, 5, 27, 27), 2, fill=rgba(c["surface"]), outline=ink, width=2
        )
        if name == "check-on":
            d.line([(9, 16), (14, 21), (24, 10)], fill=accent, width=3)
    elif name.startswith("toggle-"):
        on = name == "toggle-on"
        d.rounded_rectangle(
            (2, 8, 30, 24), 8, fill=accent if on else rgba(c["muted"]), outline=edge
        )
        x = 21 if on else 10
        d.ellipse(
            (x - 6, 10, x + 6, 22),
            fill=rgba(c["ink"] if on else c["surface"]),
            outline=edge,
        )
    elif name.startswith("arrow-"):
        points = {
            "left": [(20, 7), (10, 16), (20, 25)],
            "right": [(12, 7), (22, 16), (12, 25)],
            "up": [(7, 20), (16, 10), (25, 20)],
            "down": [(7, 12), (16, 22), (25, 12)],
        }[name[6:]]
        d.line(points, fill=accent, width=3)
    elif name == "scroll-track":
        d.rounded_rectangle((13, 1, 18, 30), 2, fill=rgba(c["muted"], 85))
    elif name == "scroll-thumb":
        d.rounded_rectangle((10, 1, 21, 30), 4, fill=accent, outline=edge)
        for y in (12, 16, 20):
            d.line((13, y, 18, y), fill=rgba(c["ink"]))
    elif name == "busy":
        for i in range(8):
            t = i * math.tau / 8
            x = 16 + 10 * math.cos(t)
            y = 16 + 10 * math.sin(t)
            d.ellipse(
                (x - 2, y - 2, x + 2, y + 2),
                fill=rgba(
                    a if i % 2 else c["accent"], 85 if i < 3 else 170 if i < 5 else 255
                ),
            )
    return coverage(image)


def material(theme, focused=False):
    """Complete shade field, not a tiny repeated texture behind every label."""
    style = SPECS[theme]["material"]
    seed = list(SPECS).index(theme) + 101
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:192, :256]
    noise = rng.normal(0, 1.2, (192, 256))
    v = 128 + noise
    if style in ("print", "jazz"):
        v += 2 * np.sin((x * 0.4 + y) / 37)
    elif style == "instrument":
        v += 1.5 * np.sin(y / 19) + 3 * np.exp(-(((y - 34) / 32) ** 2))
    elif style == "post":
        v += 2 * np.sin(x / 29) + np.sin(y / 21)
    elif style == "celestial":
        v += 7 * np.exp(-((x - 52) ** 2 + (y - 16) ** 2) / 8500)
    elif style == "forest":
        v += 3 * np.sin(y / 23 + np.sin(x / 55))
    elif style == "rain":
        v += 5 * np.cos(x / 130 + y / 85)
    elif style == "ink":
        v += 4 * np.sin(x / 97 - y / 67)
    elif style == "nautical":
        v += 4 * np.sin(y / 30) + 2 * np.cos(x / 55)
    # The cartoon pack intentionally uses flat cel color with no material grain.
    elif style == "cartoon":
        v = np.full((192, 256), 128.0)
    if focused:
        v += 3
    a = np.clip(v, 0, 255).astype("uint8")
    return Image.fromarray(np.stack([a, a, a], axis=2))


def reading_surface(theme, screen):
    s = SPECS[theme]
    c = palette(theme)
    style = s["material"]
    rgb = np.array(ImageColor.getrgb(c["background"]))
    y, x = np.mgrid[:192, :256]
    rng = np.random.default_rng(700 + list(SPECS).index(theme))
    grain = rng.normal(0, 0.85, (192, 256))
    pixels = np.empty((192, 256, 4), dtype=np.uint8)
    pixels[:, :, :3] = np.clip(rgb[None, None, :] + grain[:, :, None], 0, 255)
    # Visible scene strips keep illustrations vivid; reading zones protect text.
    if screen == "top" and s["layout"] == "scene":
        alpha = np.where((y < 24) | (y >= 118), 220, 0)
    elif screen == "top":
        alpha = np.where((y < 25) | (y >= 151), 220, np.where(x < 132, 190, 145))
    else:
        alpha = np.where((y < 43) | (y >= 177), 230, 100)
    if style == "cartoon":
        pixels[:, :, :3] = rgb
    pixels[:, :, 3] = alpha
    image = Image.fromarray(pixels)
    # Keep the original scene visible, but quiet only the space behind native
    # title and item details. Each mask follows its theme's composition.
    top_details = {
        "nerv-interface": ((6, 25, 143, 132), "#f4ecdb", 172),
        "evening-post": ((82, 25, 247, 131), "#f4edde", 140),
        "moonlight-letters": ((119, 24, 222, 141), "#1b203c", 160),
        "grand-line-charts": ((3, 25, 173, 175), "#fff1cf", 182),
        "ink-exchange": ((113, 45, 250, 139), "#241b39", 149),
    }
    if screen == "top" and theme in top_details:
        bounds, ink, strength = top_details[theme]
        mask = Image.new("L", image.size)
        ImageDraw.Draw(mask).rounded_rectangle(bounds, radius=9, fill=strength)
        wash = Image.new("RGBA", image.size, ink)
        wash.putalpha(mask.filter(ImageFilter.GaussianBlur(5)))
        image = Image.alpha_composite(image, wash)
    if screen == "bottom" and style in ("post", "forest", "nautical"):
        d = ImageDraw.Draw(image)
        a, b = SECONDARY[style]
        d.line((5, 43, 5, 175), fill=rgba(b, 170))
        d.line((250, 43, 250, 175), fill=rgba(a, 85))
    return image


def ambient(theme, frame):
    c = palette(theme)
    style = SPECS[theme]["material"]
    a, b = SECONDARY[style]
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    phase = frame * math.tau / 8
    if style == "print":
        d.polygon(
            [
                (6, 10),
                (14, 12),
                (16, 8),
                (18, 12),
                (26, 10),
                (23, 21),
                (16, 24),
                (9, 21),
            ],
            fill=rgba("#f2ede3"),
        )
        d.line((11, 16, 14, 17), fill=rgba(c["ink"]), width=2)
        d.line((18, 17, 21, 16), fill=rgba(c["ink"]), width=2)
        d.line((3, 26, 9 + frame * 2, 26), fill=rgba(a), width=2)
    elif style == "instrument":
        d.rectangle((5, 5, 27, 27), outline=rgba(c["line"]), width=2)
        for i in range(3):
            d.rectangle(
                (8 + i * 6, 9, 11 + i * 6, 23),
                fill=rgba(a if i == frame % 3 else b, 255 if i == frame % 3 else 85),
            )
    elif style == "post":
        d.ellipse((6, 8, 25, 23), fill=rgba(b))
        d.line([(9, 22), (15, 17), (23, 10)], fill=rgba(c["surface"]), width=2)
        d.point((25, 6 + frame), fill=rgba(a))
    elif style == "celestial":
        d.ellipse((5, 5, 26, 26), fill=rgba(a))
        d.ellipse((13, 2, 29, 20), fill=(0, 0, 0, 0))
        r = 2 + int(math.sin(phase) > 0)
        d.line((23 - r, 24, 23 + r, 24), fill=rgba(b))
        d.line((23, 24 - r, 23, 24 + r), fill=rgba(b))
    elif style == "forest":
        # Navi has a luminous body and four pale blue wings.
        spread = int(2 * math.sin(phase))
        for x in (5, 19):
            d.ellipse((x, 5 + spread, x + 8, 16), fill=rgba("#a3d8fa", 200))
            d.ellipse((x + 1, 17, x + 7, 24 - spread), fill=rgba("#b6dffc", 175))
        d.ellipse((12, 11, 20, 20), fill=rgba("#f5fcff"))
    elif style == "jazz":
        for i in range(4):
            h = 5 + int((1 + math.sin(phase + i)) * 6)
            d.rectangle(
                (5 + i * 6, 27 - h, 8 + i * 6, 27),
                fill=rgba(a if i % 2 else c["accent"]),
            )
    elif style == "rain":
        d.pieslice((5, 8, 27, 28), 180, 360, fill=rgba(a))
        d.line([(16, 18), (16, 25), (13, 27)], fill=rgba(c["text"]), width=2)
        for i in range(3):
            py = (frame * 3 + i * 8) % 23
            d.line((5 + i * 10, py, 4 + i * 10, py + 3), fill=rgba(b), width=1)
    elif style == "ink":
        d.polygon(
            [
                (16, 3),
                (28, 18),
                (23, 18),
                (24, 27),
                (18, 24),
                (16, 28),
                (13, 24),
                (8, 27),
                (9, 18),
                (4, 18),
            ],
            fill=rgba(b),
        )
        d.rounded_rectangle((9, 12, 23, 21), 4, fill=rgba("#253044"))
        for x in (11, 18):
            d.ellipse((x, 14, x + 4, 19), fill=rgba("#fff9e8"))
        d.point((4 + frame * 3, 4), fill=rgba(a))
    elif style == "nautical":
        # A Log Pose is a glass globe on a wrist strap, with one magnetic needle.
        d.rounded_rectangle((11, 1, 21, 31), 2, fill=rgba("#976039"))
        d.ellipse((4, 4, 28, 28), fill=rgba("#c3e5e3", 180), outline=rgba(b), width=2)
        t = math.sin(phase) * 0.3
        d.line(
            (16, 16, 16 + int(8 * math.sin(t)), 16 - int(8 * math.cos(t))),
            fill=rgba("#bb4644"),
            width=2,
        )
        d.ellipse((14, 14, 18, 18), fill=rgba("#f4d39a"))
        d.arc((7, 7, 24, 24), 205, 265, fill=rgba("#fff8e8"), width=2)
    else:
        # BMO keeps the game's identity even in the reserved 16px header accent.
        ink = rgba("#273d43")
        d.rounded_rectangle((8, 3, 25, 27), 2, fill=rgba("#58bba5"), outline=ink)
        d.rounded_rectangle((10, 6, 23, 16), 1, fill=rgba("#d1efca"), outline=ink)
        for x in (13, 20):
            if frame == 4:
                d.line((x - 1, 10, x + 1, 10), fill=ink)
            else:
                d.point((x, 10), fill=ink)
        d.arc((14, 10, 19, 14), 0, 180, fill=ink)
        d.line((11, 21, 15, 21), fill=rgba("#f6cd4f"))
        d.line((13, 19, 13, 23), fill=rgba("#f6cd4f"))
        d.ellipse((20, 19, 23, 22), fill=rgba("#d95166"))
        d.line((12, 28, 12, 30), fill=ink)
        d.line((21, 28, 21, 30), fill=ink)
        d.line((7, 19, 4, 19 + round(2 * math.sin(phase))), fill=ink)
        d.line((26, 19, 28, 16 + round(2 * math.sin(phase))), fill=ink)
    return coverage(im)


def cues(theme, folder):
    """Short designed UI cues; never synthesizes or overwrites background music."""
    seed = list(SPECS).index(theme) + 17
    rng = np.random.default_rng(seed)
    rate = 16000
    style = SPECS[theme]["material"]
    frequencies = {
        "print": (380, 570),
        "instrument": (620, 930),
        "post": (880, 1174),
        "celestial": (1047, 1568),
        "forest": (660, 990),
        "jazz": (440, 554),
        "rain": (523, 784),
        "ink": (392, 587),
        "nautical": (740, 1109),
        "cartoon": (698, 932),
    }[style]
    for action, seconds in [("cursor", 0.035), ("confirm", 0.13), ("back", 0.09)]:
        t = np.arange(round(seconds * rate)) / rate
        f = frequencies[0]
        phase = math.tau * f * t
        if style in ("post", "rain", "forest", "nautical"):
            sample = np.sin(phase) * np.exp(-t * 45) + 0.13 * rng.normal(
                0, 1, len(t)
            ) * np.exp(-t * 150)
        elif style in ("celestial", "jazz"):
            sample = np.sin(phase) + 0.35 * np.sin(phase * 2.01) * np.exp(-t * 30)
        elif style == "cartoon":
            sample = np.sin(math.tau * (f * t + 900 * t * t))
        else:
            sample = np.sin(phase) + 0.12 * np.sin(phase * 3)
        if action == "confirm":
            sample += 0.55 * np.sin(math.tau * frequencies[1] * t)
        if action == "back":
            sample = np.sin(math.tau * (f * 0.75 * t - 400 * t * t))
        envelope = (
            np.minimum(1, t / 0.002)
            * np.minimum(1, (seconds - t) / 0.006)
            * np.exp(-t * (18 if action == "cursor" else 12))
        )
        pcm = np.asarray(
            np.clip(sample * envelope * 0.10, -0.9, 0.9) * 32767, dtype="<i2"
        )
        with wave.open(str(folder / (action + ".wav")), "wb") as stream:
            stream.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            stream.writeframes(pcm.tobytes())
