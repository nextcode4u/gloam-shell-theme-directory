# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepared materials, skins and motion for the extended fandom collection."""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageOps
from pop_culture_assets import coverage
from theme_preview import composition_boxes

ROOT = Path(__file__).resolve().parents[1]
SPECS = json.loads((ROOT / "config/fandom-themes.json").read_text(encoding="utf-8"))[
    "themes"
]


def palette(theme):
    return dict(
        zip(
            ["background", "surface", "line", "text", "muted", "accent", "ink"],
            SPECS[theme]["colors"],
        )
    )


def rgba(value, alpha=255):
    return (*ImageColor.getrgb(value), alpha)


@lru_cache(maxsize=32)
def material(theme, focused=False):
    """Use a continuous illustration-derived field, with quiet text contrast."""
    with Image.open(ROOT / "themes" / theme / "backgrounds/bottom.png") as source:
        gray = np.asarray(
            source.convert("L").filter(ImageFilter.GaussianBlur(2)), dtype=float
        )
    deviation = max(1, float(gray.std()))
    field = np.clip(
        128 + (gray - gray.mean()) * (3 if focused else 5) / deviation, 0, 255
    )
    return Image.fromarray(field.astype("uint8"), "L").convert("RGBA")


def component(theme, name):
    """Different bounded nine-slice shapes, with artwork only in their trim."""
    c, s = palette(theme), SPECS[theme]["style"]
    selected = name in ("row-selected", "tab-selected", "card-selected")
    fill = rgba(c["accent"] if selected else c["surface"])
    edge = rgba(c["ink"] if selected else c["line"])
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    if s == "block":
        d.rectangle((0, 1, 31, 30), fill=fill, outline=edge, width=2)
        for x in range(2, 30, 7):
            d.rectangle((x, 1, x + 3, 3), fill=rgba("#89ab60"))
        d.line((2, 28, 29, 28), fill=rgba("#78513b"), width=2)
    elif s == "speed":
        contour = [(0, 8), (7, 1), (31, 1), (31, 23), (24, 30), (0, 30)]
        d.polygon(contour, fill=fill)
        d.line(contour + [contour[0]], fill=edge, width=2)
        for y in (9, 17, 25):
            d.rectangle((0, y, 2, y + 3), fill=rgba("#fff2ca"))
    elif s in ("deco", "gem"):
        inset = 5 if s == "deco" else 8
        points = [
            (inset, 0),
            (31 - inset, 0),
            (31, inset),
            (31, 31 - inset),
            (31 - inset, 31),
            (inset, 31),
            (0, 31 - inset),
            (0, inset),
        ]
        d.polygon(points, fill=fill)
        d.line(points + [points[0]], fill=edge, width=2)
        d.line((inset, 3, 31 - inset, 3), fill=rgba("#fff2d5", 170))
        if s == "gem":
            d.line((1, inset, 5, inset + 3), fill=rgba("#c5f0e4"))
            d.line((26, 24, 30, 27), fill=rgba("#eec0e8"))
    elif s == "scroll":
        d.rectangle((2, 2, 29, 29), fill=fill, outline=edge)
        d.rounded_rectangle((0, 0, 4, 31), radius=2, fill=rgba("#79533b"))
        d.rounded_rectangle((27, 0, 31, 31), radius=2, fill=rgba("#79533b"))
        d.line((2, 3, 2, 28), fill=rgba("#d8b07a"))
    elif s in ("camera", "military", "metal"):
        d.rounded_rectangle((0, 0, 31, 31), radius=2, fill=fill, outline=edge, width=2)
        d.line((3, 2, 28, 2), fill=rgba(c["text"], 170))
        for x in (2, 29):
            for y in (2, 29):
                d.point((x, y), fill=rgba("#c3c6b4"))
        if s == "camera":
            d.rectangle((1, 13, 3, 18), fill=rgba("#dfae5b"))
            d.rectangle((28, 5, 30, 8), fill=rgba("#d35b57"))
    elif s == "battle":
        d.rectangle((0, 0, 31, 31), fill=fill, outline=edge, width=2)
        d.rectangle((3, 3, 28, 28), outline=rgba(c["text"], 85))
        d.polygon([(2, 9), (5, 6), (8, 9), (5, 13)], fill=rgba("#e57479"))
    else:
        radius = {
            "enamel": 5,
            "radar": 9,
            "wave": 7,
            "clinic": 9,
            "circus": 6,
            "elemental": 4,
        }.get(s, 5)
        d.rounded_rectangle(
            (0, 1, 31, 30), radius=radius, fill=fill, outline=edge, width=2
        )
        if s == "radar":
            d.ellipse((2, 3, 5, 6), fill=rgba("#e79361"))
            d.ellipse((26, 25, 29, 28), fill=rgba("#9cd2b1"))
        elif s == "circus":
            for x, color in ((2, "#ee7370"), (14, "#e6c66f"), (27, "#8bcfbd")):
                d.ellipse((x, 1, x + 2, 3), fill=rgba(color))
        elif s == "elemental":
            for x, y, color in [
                (2, 3, "#d99362"),
                (27, 3, "#a6d8e3"),
                (2, 27, "#9fb97b"),
                (27, 27, "#e5d3ac"),
            ]:
                d.point((x, y), fill=rgba(color))
        else:
            d.line((6, 3, 25, 3), fill=rgba(c["text"], 170))
    if name == "panel":
        # Scene titles and dialog explanations share this skin. Keep its fill
        # opaque for text; matching surface ink enables the prepared material.
        im = Image.new("RGBA", (32, 32))
        d = ImageDraw.Draw(im)
        radius = 2 if s == "block" else 6
        d.rounded_rectangle(
            (0, 0, 31, 31),
            radius=radius,
            fill=rgba(c["surface"]),
            outline=rgba(c["line"], 170),
        )
        d.line((7, 2, 24, 2), fill=rgba(c["text"], 85))
        d.line((7, 29, 24, 29), fill=rgba(c["accent"], 85))
        # Put details inside the fixed six-pixel corners so nine-slicing never
        # stretches a rivet, jewel or colored stud across the reading area.
        if s in ("camera", "metal", "military", "enamel", "radar"):
            for x, y in ((4, 4), (27, 4), (4, 27), (27, 27)):
                d.point((x, y), fill=rgba(c["text"], 170))
                d.point((x + 1, y + 1), fill=rgba(c["background"]))
        elif s in ("gem", "deco"):
            for x, y in ((4, 4), (27, 27)):
                d.line((x - 1, y, x + 1, y), fill=rgba(c["accent"], 170))
                d.point((x, y - 1), fill=rgba(c["text"], 170))
        elif s == "scroll":
            for x in (2, 29):
                d.line((x, 7, x, 24), fill=rgba("#d8b07a", 170))
        elif s in ("circus", "elemental"):
            colors = ("#ee7370", "#e6c66f", "#8bcfbd", "#c9b3e6")
            for (x, y), color in zip(((4, 4), (27, 4), (4, 27), (27, 27)), colors):
                d.point((x, y), fill=rgba(color))
        elif s in ("speed", "wave"):
            d.arc((2, 2, 10, 10), 180, 270, fill=rgba(c["accent"], 170))
            d.arc((21, 21, 29, 29), 0, 90, fill=rgba(c["text"], 170))
    elif name in ("header", "footer"):
        # Continuous prepared texture supplies the detail across full-width bars.
        im = Image.new("RGBA", (32, 32), rgba(c["background"], 170))
        d = ImageDraw.Draw(im)
        d.line((0, 31, 31, 31), fill=rgba(c["line"], 170))
        d.line((0, 0, 31, 0), fill=rgba(c["text"], 85))
    elif name in ("icon-frame", "artwork-frame"):
        ImageDraw.Draw(im).rectangle((5, 5, 26, 26), fill=(0, 0, 0, 0))
    elif not selected:
        alpha = im.getchannel("A")
        for y in range(5, 27):
            for x in range(5, 27):
                if alpha.getpixel((x, y)):
                    alpha.putpixel((x, y), 170)
        im.putalpha(alpha)
    if theme in ("dragon-radar", "overworld", "digital-circus") and name == "card":
        # Make label ink independent of high-contrast art below unselected tiles.
        ImageDraw.Draw(im).rectangle((4, 20, 27, 27), fill=fill)
    return coverage(im)


def control(theme, name):
    """Use the established control semantics; match each pack's edge materials."""
    from lore_assets import control as base_control

    image = base_control(theme, name, palette(theme))
    if SPECS[theme]["style"] == "block":
        # Crisp pixel-grid control silhouettes are intentional for Minecraft.
        image = image.resize((16, 16), Image.Resampling.NEAREST).resize(
            (32, 32), Image.Resampling.NEAREST
        )
    return image


def reading_surface(theme, screen):
    c = palette(theme)
    im = Image.new("RGBA", (256, 192))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 2, 252, 23), fill=rgba(c["background"], 205))
    d.rectangle((3, 176, 252, 191), fill=rgba(c["background"], 220))
    if screen == "bottom":
        d.rectangle((4, 25, 251, 42), fill=rgba(c["background"], 220))
        # Tone down busy art behind Settings and the narrow browser rows.
        # Dim the whole list bay, not the two-screen artwork or its colored trim.
        opacity = {
            "hidden-leaf": 143,
            "green-hill": 149,
            "night-shift": 112,
            "fallen-human": 130,
            "digital-circus": 140,
            "deoxys-signal": 165,
        }.get(theme, 0)
        if opacity:
            d.rectangle((4, 43, 251, 175), fill=rgba(c["background"], opacity))
    else:
        spec = SPECS[theme]
        layout = spec["layout"]
        tabs_y = 144 if spec["tabs"] == "icons" else 155
        if layout != "scene":
            # Poster predates the named compositions and has its own renderer.
            # It must not fall through composition_boxes()'s Journal geometry.
            if layout == "poster":
                boxes = {
                    "title": (12, 29, 232, 16),
                    "information": (130, 53, 114, 90),
                    "tabs": (0, tabs_y, 256, 32 if spec["tabs"] == "icons" else 20),
                }
            else:
                boxes = composition_boxes(
                    {
                        "top_layout": layout,
                        "tab_style": spec["tabs"],
                        "tabs_position": "bottom",
                    }
                )
            tabs_y = boxes["tabs"][1]
            x, y, width, height = boxes["title"]
            # Match the actual bounded heading instead of tinting a broad band.
            d.rounded_rectangle(
                (x - 4, y - 2, x + width + 3, y + height + 2),
                radius=3,
                fill=rgba(c["background"], 235),
            )
            info = boxes["information"]
            if info:
                x, y, width, height = info
                if layout == "poster":
                    # The native Poster hint is a separate line at y=131.
                    # Give even a 16px body font its own padded, opaque chip.
                    d.rounded_rectangle(
                        (126, 126, 249, 150),
                        radius=5,
                        fill=rgba(c["surface"]),
                        outline=rgba(c["line"], 170),
                    )
                    last_line = 54
                else:
                    last_line = next(
                        (
                            offset
                            for minimum, offset in ((78, 66), (60, 48), (42, 30))
                            if height >= minimum
                        ),
                        0,
                    )
                d.rounded_rectangle(
                    (x - 4, y - 3, x + width + 3, min(y + last_line + 15, tabs_y - 4)),
                    radius=4,
                    fill=rgba(c["background"], 235),
                )
        # Back every tab, including unselected icons and the icon-dock caption.
        # Scene's live title panel is drawn by Gloam; don't bake a second one in.
        d.rounded_rectangle(
            (4, tabs_y - 2, 251, 175),
            radius=8,
            fill=rgba(c["background"], 240),
            outline=rgba(c["line"], 170),
        )
    return im


def ambient(theme, frame):
    role = SPECS[theme].get("ambient_role", "game")
    with Image.open(ROOT / "themes" / theme / "icons" / f"{role}.png") as source:
        sprite = ImageOps.contain(
            source.convert("RGBA"), (26, 26), Image.Resampling.LANCZOS
        )
    im = Image.new("RGBA", (32, 32))
    # Calm float; full-screen movement belongs in the skippable splash only.
    im.alpha_composite(
        sprite,
        (
            (32 - sprite.width) // 2,
            (32 - sprite.height) // 2 + round(math.sin(frame * math.tau / 8)),
        ),
    )
    return im
