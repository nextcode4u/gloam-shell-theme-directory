# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded, independently styled controls for the nine lore themes."""
import json
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageOps
from pop_culture_assets import COMPONENTS, coverage

ROOT = Path(__file__).resolve().parents[1]
SPECS = json.loads((ROOT / "config/lore-themes.json").read_text())["themes"]


def palette(theme):
    return dict(
        zip(
            "background surface line text muted accent ink".split(),
            SPECS[theme]["colors"],
        )
    )


def color(value, alpha=255):
    return (*ImageColor.getrgb(value), alpha)


def silhouette(draw, style, fill, edge):
    if style == "television":
        draw.rounded_rectangle(
            (0, 1, 31, 30), radius=5, fill=fill, outline=edge, width=2
        )
        draw.line((5, 3, 25, 3), fill=edge)
    elif style == "nautical":
        draw.polygon(
            [(3, 1), (28, 0), (31, 4), (30, 29), (26, 31), (1, 30), (0, 4)], fill=fill
        )
        draw.line(
            [(3, 1), (28, 0), (31, 4), (30, 29), (26, 31), (1, 30), (0, 4), (3, 1)],
            fill=edge,
            width=2,
        )
    elif style == "cosmos":
        draw.rounded_rectangle(
            (1, 1, 30, 30), radius=9, fill=fill, outline=edge, width=2
        )
        draw.ellipse((2, 2, 6, 6), fill=edge)
    elif style == "laboratory":
        draw.rounded_rectangle(
            (0, 1, 31, 30), radius=4, fill=fill, outline=edge, width=2
        )
        draw.line((5, 28, 26, 28), fill=edge)
    elif style == "stitched":
        draw.polygon(
            [(0, 4), (6, 0), (27, 2), (31, 7), (29, 28), (23, 31), (1, 29)], fill=fill
        )
        draw.line(
            [(0, 4), (6, 0), (27, 2), (31, 7), (29, 28), (23, 31), (1, 29), (0, 4)],
            fill=edge,
            width=2,
        )
        for y in (7, 13, 19, 25):
            draw.line((0, y, 4, y + 1), fill=edge)
    elif style == "brush":
        draw.polygon(
            [(0, 3), (7, 1), (29, 2), (31, 5), (30, 27), (24, 30), (1, 29)], fill=fill
        )
        draw.line([(1, 4), (5, 2), (28, 3), (30, 6)], fill=edge, width=2)
        draw.line([(1, 27), (7, 29), (28, 28)], fill=edge, width=2)
    elif style == "sponge":
        draw.rounded_rectangle(
            (0, 1, 31, 30), radius=6, fill=fill, outline=edge, width=2
        )
        draw.ellipse((2, 3, 5, 6), outline=edge)
        draw.ellipse((26, 25, 29, 28), outline=edge)
    elif style == "chamber":
        draw.polygon([(0, 0), (26, 0), (31, 5), (31, 31), (5, 31), (0, 26)], fill=fill)
        draw.line(
            [(0, 0), (26, 0), (31, 5), (31, 31), (5, 31), (0, 26), (0, 0)], fill=edge
        )
        draw.rectangle((27, 7, 30, 11), fill=edge)
    else:  # Amestrian military enamel and brass rivets.
        draw.rounded_rectangle((0, 0, 31, 31), radius=2, fill=fill, outline=edge)
        for x in (2, 28):
            for y in (2, 28):
                draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=edge)


def death_city_component(name):
    """Cutout frames, bone trim and red seams, with a quiet reading center."""
    c = palette("death-city")
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    selected = name in ("row-selected", "tab-selected", "card-selected")
    fill = color(c["accent"] if selected else c["surface"])
    rim = color(c["ink"] if selected else "#aaa3af")
    contour = [(1, 3), (25, 1), (30, 4), (31, 24), (27, 30), (4, 31), (1, 27)]
    if name in ("header", "footer", "panel"):
        d.rectangle((0, 0, 31, 31), fill=color(c["background"]))
        if name != "panel":
            d.line((0, 30, 31, 30), fill=color("#6b596b"))
            d.line((1, 0, 8, 0), fill=color("#b75659"))
            d.line((24, 31, 30, 31), fill=color("#b75659"))
    else:
        d.polygon(contour, fill=fill)
        d.line(contour + [contour[0]], fill=rim, width=1)
        # The corners carry the motif; stitches never run behind live labels.
        for a, b in [
            ((1, 6), (5, 7)),
            ((1, 11), (5, 12)),
            ((27, 24), (31, 25)),
            ((26, 29), (30, 30)),
        ]:
            d.line((a, b), fill=color("#a93949"), width=2)
        if name in ("icon-frame", "artwork-frame"):
            d.rectangle((5, 5, 26, 26), fill=(0, 0, 0, 0))
        elif not selected:
            d.rectangle((5, 5, 26, 26), fill=color(c["surface"], 170))
        elif name == "tab-selected":
            d.polygon([(25, 1), (28, 3), (25, 6), (22, 3)], fill=color("#a93949"))
    return coverage(image)


def component(theme, name):
    if theme == "death-city":
        return death_city_component(name)
    c = palette(theme)
    image = Image.new("RGBA", (32, 32))
    draw = ImageDraw.Draw(image)
    selected = name in ("row-selected", "tab-selected", "card-selected")
    fill = c["accent"] if selected else c["surface"]
    edge = c["ink"] if selected else c["line"]
    silhouette(draw, SPECS[theme]["style"], color(fill), color(edge))
    # Broad reading areas stay quiet; only edge trim contributes decoration.
    if name in ("header", "footer", "panel"):
        image = Image.new(
            "RGBA", (32, 32), color(c["background"], 255 if name == "panel" else 170)
        )
        draw = ImageDraw.Draw(image)
        draw.line((0, 31, 31, 31), fill=color(c["line"]))
    elif name in ("icon-frame", "artwork-frame"):
        image.putalpha(image.getchannel("A").point(lambda a: a))
        ImageDraw.Draw(image).rectangle((5, 5, 26, 26), fill=(0, 0, 0, 0))
    elif not selected:
        # Coverage is quantized to Gloam's supported four levels.
        alpha = image.getchannel("A")
        for y in range(5, 27):
            for x in range(5, 27):
                if alpha.getpixel((x, y)):
                    alpha.putpixel((x, y), 170)
        image.putalpha(alpha)
    if theme == "royal-cosmos" and name == "card":
        # The lower slice stretches behind Grid labels at every column count.
        ImageDraw.Draw(image).rectangle((4, 20, 27, 27), fill=color(fill))
    return coverage(image)


def control(theme, name, colors=None):
    c = colors if colors is not None else palette(theme)
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    ink, accent, muted = color(c["text"]), color(c["accent"]), color(c["muted"])
    if name.startswith("battery-"):
        d.rounded_rectangle((3, 8, 26, 23), radius=2, outline=ink, width=2)
        d.rectangle((27, 12, 29, 19), fill=ink)
        level = {"empty": 0, "low": 1, "half": 2, "high": 3, "full": 4}.get(name[8:], 4)
        for i in range(level):
            d.rectangle((6 + i * 5, 11, 9 + i * 5, 20), fill=accent)
        if name.endswith("charging"):
            d.polygon(
                [(17, 8), (10, 17), (15, 17), (12, 24), (22, 13), (17, 13)], fill=ink
            )
        if name.endswith("unknown"):
            d.ellipse((12, 12, 17, 17), outline=ink, width=2)
            d.point((15, 20), fill=ink)
    elif name.startswith("arrow-"):
        d.polygon([(11, 5), (23, 16), (11, 27), (8, 23), (16, 16), (8, 9)], fill=accent)
        if name.endswith("left"):
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if name.endswith("up"):
            image = image.rotate(90)
        if name.endswith("down"):
            image = image.rotate(-90)
    elif name.startswith("check-"):
        d.rounded_rectangle((4, 4, 27, 27), radius=3, outline=ink, width=2)
        if name.endswith("on"):
            d.line([(8, 16), (13, 22), (24, 9)], fill=accent, width=4)
    elif name.startswith("toggle-"):
        d.rounded_rectangle((2, 8, 29, 24), radius=8, fill=muted, outline=ink)
        x = 20 if name.endswith("on") else 10
        d.ellipse((x - 6, 10, x + 6, 22), fill=accent)
    elif name == "wireless-idle":
        for box in ((3, 3, 29, 29), (8, 8, 24, 24)):
            d.arc(box, 220, 320, fill=ink, width=2)
        d.ellipse((14, 21, 17, 24), fill=accent)
    elif name == "update-available":
        d.rounded_rectangle((5, 3, 26, 28), radius=4, outline=ink, width=2)
        d.line((16, 8, 16, 22), fill=accent, width=3)
        d.line([(10, 16), (16, 22), (22, 16)], fill=accent, width=3)
    elif name == "scroll-track":
        d.rounded_rectangle((13, 1, 18, 30), radius=2, fill=muted)
    elif name == "scroll-thumb":
        d.rounded_rectangle((9, 2, 22, 29), radius=5, fill=accent, outline=ink)
    else:
        d.arc((5, 5, 27, 27), 20, 290, fill=accent, width=4)
    return coverage(image)


def material(theme, focused=False):
    """Continuous full-screen shading, never a repeated small texture."""
    index = list(SPECS).index(theme)
    y, x = np.mgrid[:192, :256]
    shade = (
        128 + 10 * np.sin((x + index * 21) / 140) + 5 * np.cos((y - index * 13) / 85)
    )
    if focused:
        shade += 5 * np.exp(-(((x - 70) / 95) ** 2))
    return Image.fromarray(np.uint8(np.clip(shade, 0, 255)), "L").convert("RGBA")


def reading_surface(theme, screen):
    if theme == "death-city":
        c = palette(theme)
        image = Image.new("RGBA", (256, 192))
        d = ImageDraw.Draw(image)
        d.rectangle((3, 2, 252, 23), fill=color(c["background"], 170))
        d.rectangle((3, 176, 252, 191), fill=color(c["background"], 220))
        if screen == "bottom":
            d.rectangle((4, 25, 251, 42), fill=color(c["background"], 230))
            d.rectangle((4, 43, 251, 174), fill=color(c["background"], 110))
        else:
            d.rounded_rectangle((5, 142, 250, 175), 5, fill=color(c["background"], 222))
        return image
    c = palette(theme)
    image = Image.new("RGBA", (256, 192))
    d = ImageDraw.Draw(image)
    # Header/footer are baked once; browser cards provide their own protection.
    d.rectangle((3, 2, 252, 23), fill=color(c["background"], 205))
    d.rectangle((3, 176, 252, 191), fill=color(c["background"], 220))
    if screen == "top":
        layout = SPECS[theme]["layout"]
        if layout == "scene":
            # The native Scene title strip is below the illustration.
            d.rectangle((5, 119, 250, 153), fill=color(c["background"], 235))
        elif layout == "gallery":
            d.rectangle((5, 27, 250, 44), fill=color(c["background"], 220))
        elif layout in ("panorama", "journal"):
            d.rectangle((5, 27, 250, 44), fill=color(c["background"], 205))
            d.rectangle((5, 119, 250, 153), fill=color(c["background"], 220))
        else:
            d.rounded_rectangle(
                (5, 27, 250, 149), radius=7, fill=color(c["background"], 190)
            )
        if theme == "royal-cosmos":
            # Quiet the instrument readouts, not the illustrated icon area.
            d.rounded_rectangle((115, 46, 249, 139), 6, fill=color("#241f4c", 203))
            d.rounded_rectangle((5, 142, 250, 175), 5, fill=color("#241f4c", 222))
        elif theme == "celestial-brush":
            # Journal puts the heading and facts in the blossom-heavy right half.
            # Use the warm paper already present behind the game's ink work.
            d.rounded_rectangle((81, 25, 248, 118), 6, fill=color(c["surface"], 198))
            d.rounded_rectangle((5, 153, 250, 175), 4, fill=color(c["background"], 218))
        elif theme in ("egadd-lab", "bikini-bottom", "aperture-chamber"):
            # These icon docks include an active text caption through y=175.
            d.rounded_rectangle((5, 142, 250, 175), 5, fill=color(c["background"], 219))
        elif theme in ("great-sea", "midnight-channel"):
            # Label-style docks start at y=156. Their inactive labels also
            # need a reading surface over water highlights and TV reflections.
            dock = "#ceecf0" if theme == "great-sea" else "#28251e"
            d.rounded_rectangle((5, 154, 250, 175), 4, fill=color(dock, 219))
    else:
        d.rectangle((4, 25, 251, 42), fill=color(c["background"], 215))
        if theme == "midnight-channel":
            d.rectangle((4, 43, 251, 175), fill=color(c["background"], 85))
        elif theme in ("aperture-chamber", "celestial-brush", "bikini-bottom"):
            # Keep narrow settings rows readable without flattening the artwork.
            opacity = {
                "aperture-chamber": 142,
                "celestial-brush": 145,
                "bikini-bottom": 136,
            }
            d.rectangle((4, 43, 251, 175), fill=color(c["background"], opacity[theme]))
    return image


def ambient(theme, frame):
    # Reuse each pack's retained object art, with a bounded 1px float or rotation.
    # All eight prepared frames are still loaded once; no runtime file decoding.
    role = {
        "death-city": "folder",
        "aperture-chamber": "system-menu",
        "midnight-channel": "video",
        "great-sea": "system-menu",
        "royal-cosmos": "folder",
        "egadd-lab": "game",
        "celestial-brush": "application",
        "bikini-bottom": "video",
        "state-alchemist": "system",
    }[theme]
    with Image.open(ROOT / "themes" / theme / "icons" / (role + ".png")) as source:
        sprite = ImageOps.contain(
            source.convert("RGBA"), (27, 27), Image.Resampling.LANCZOS
        )
    if theme in ("royal-cosmos", "state-alchemist", "aperture-chamber"):
        sprite = sprite.rotate(frame * 45, resample=Image.Resampling.BICUBIC)
    image = Image.new("RGBA", (32, 32))
    bob = round(math.sin(frame * math.tau / 8))
    image.alpha_composite(
        sprite, ((32 - sprite.width) // 2, (32 - sprite.height) // 2 + bob)
    )
    return image


def cues(theme, folder):
    index = list(SPECS).index(theme)
    for event, length, pitch in [
        ("cursor", 0.045, 300),
        ("confirm", 0.12, 480),
        ("back", 0.09, 220),
    ]:
        rate = 16000
        t = np.arange(round(length * rate)) / rate
        f = pitch * (1 + index / 24)
        envelope = np.sin(np.pi * t / length) ** 2 * np.exp(-t * 16)
        signal = 0.65 * np.sin(math.tau * f * t) + 0.22 * np.sin(math.tau * f * 2 * t)
        pcm = np.int16(np.clip(signal * envelope * 4400, -32767, 32767))
        with wave.open(str(folder / (event + ".wav")), "wb") as out:
            out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            out.writeframes(pcm.tobytes())
