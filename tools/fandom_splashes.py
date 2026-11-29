# SPDX-License-Identifier: GPL-3.0-or-later
"""Short, individually choreographed fandom intros, prepared entirely offline."""
import math
import tempfile
from pathlib import Path

import numpy as np
import pack_splash
from build_theme_splashes import face, font_source
from fandom_assets import ROOT, SPECS, palette
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

FRAMES = 12
FPS = 10
DURATION = FRAMES / FPS


def icon(folder, name, size):
    with Image.open(folder / "icons" / (name + ".png")) as image:
        return ImageOps.contain(
            image.convert("RGBA"), (size, size), Image.Resampling.LANCZOS
        )


def place(canvas, image, x, y):
    canvas.alpha_composite(
        image, (round(x - image.width / 2), round(y - image.height / 2))
    )


def scene(folder, screen, step):
    """A distinct visual sequence for each pack; the last frame is always calm."""
    spec = SPECS[folder.name]
    mode = spec["splash"]
    c = palette(folder.name)
    t = step / (FRAMES - 1)
    p = 1 - (1 - t) ** 3
    # Animate sparse overlays over two single-frame illustrated backgrounds.
    # This avoids storing the entire painting again for every animation frame.
    image = Image.new("RGBA", (256, 192))
    d = ImageDraw.Draw(image)
    hero = icon(folder, "game", 54)
    if mode == "vortex":
        # The TARDIS materializes rather than a generic title zoom.
        hero = icon(folder, "folder", max(20, round(72 - 24 * p)))
        hero = hero.rotate((1 - p) * 55, resample=Image.Resampling.BICUBIC, expand=True)
        place(image, hero, 128 + 32 * (1 - p), 85)
        if t < 0.85:
            d = ImageDraw.Draw(image)
            for radius in (35, 52, 70):
                d.arc(
                    (128 - radius, 85 - radius, 128 + radius, 85 + radius),
                    int(t * 360),
                    int(t * 360) + 140,
                    fill=(142, 223, 239, 180),
                    width=2,
                )
    elif mode == "radar":
        d.ellipse(
            (66, 28, 190, 152),
            fill=(11, 48, 37, 240),
            outline=(172, 219, 162, 255),
            width=2,
        )
        for r in (23, 42, 61):
            d.ellipse((128 - r, 90 - r, 128 + r, 90 + r), outline=(78, 121, 77, 255))
        angle = t * math.tau - 1.5
        d.line(
            (128, 90, 128 + 58 * math.cos(angle), 90 + 58 * math.sin(angle)),
            fill=(223, 245, 137, 255),
            width=2,
        )
        for i in range(7):
            if t > i / 10:
                x, y = 128 + 43 * math.cos(i * math.tau / 7), 90 + 39 * math.sin(
                    i * math.tau / 7
                )
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 210, 98, 255))
        if screen == "bottom":
            place(image, hero, 128, 90)
    elif mode == "leaves":
        for i in range(9):
            x = (i * 37 + t * 140) % 280 - 12
            y = (i * 23 + t * 91) % 180
            d.ellipse((x, y, x + 5, y + 2), fill=(160 + i * 5, 183 - i * 4, 106, 170))
        if screen == "bottom":
            place(image, icon(folder, "folder", 58), 128, 96 + 5 * (1 - p))
    elif mode == "blocks":
        cover = Image.new("RGBA", (256, 192), c["background"])
        draw = ImageDraw.Draw(cover)
        for y in range(6):
            for x in range(8):
                rank = (x * 5 + y * 7) % 48
                if rank < round(p * 48):
                    draw.rectangle(
                        (x * 32, y * 32, x * 32 + 31, y * 32 + 31), fill=(0, 0, 0, 0)
                    )
        image.alpha_composite(cover)
        if screen == "bottom":
            place(image, icon(folder, "application", 54), 128, 92)
    elif mode == "rings":
        if t < 0.9:
            for i in range(5):
                x = (i * 62 + t * 260) % 318 - 31
                d.ellipse((x, 66, x + 25, 100), outline=(255, 215, 94, 255), width=4)
                d.arc(
                    (x + 3, 69, x + 22, 97),
                    210,
                    300,
                    fill=(255, 250, 191, 255),
                    width=2,
                )
        hero_path = folder / "art/sonic.png"
        if hero_path.is_file():
            with Image.open(hero_path) as source:
                hero = ImageOps.contain(
                    source.convert("RGBA"), (86, 110), Image.Resampling.LANCZOS
                )
        place(image, hero, 48 + 80 * p, 98)
    elif mode == "signal":
        # A telemetry burst resolves into a stable meteor signal.
        for index in range(4):
            radius = round(18 + ((t * 58 + index * 17) % 68))
            strength = max(0, 190 - radius * 2)
            d.ellipse(
                (128 - radius, 90 - radius, 128 + radius, 90 + radius),
                outline=(151, 221, 242, strength),
                width=2,
            )
        place(image, icon(folder, "application", 52), 128, 92)
        if screen == "bottom":
            crystal = icon(folder, "game", 24)
            for index in range(4):
                if t > 0.12 + index * 0.15:
                    place(image, crystal, 68 + index * 40, 128)
    elif mode == "surveillance":
        # A brief camera acquisition, not a jump scare or continual flashing.
        if step < 3:
            rng = np.random.default_rng(184 + step)
            noise = Image.fromarray(
                rng.integers(0, 100, (192, 256), dtype=np.uint8), "L"
            ).convert("RGBA")
            noise.putalpha(170 if step == 0 else 85)
            image.alpha_composite(noise)
        d = ImageDraw.Draw(image)
        d.rectangle((12, 12, 244, 180), outline=(206, 226, 193, 255))
        d.ellipse((20, 20, 25, 25), fill=(221, 111, 94, 255))
        for y in range(24, 174, 8):
            d.line((16, y, 240, y), fill=(12, 22, 18, 35))
        if screen == "bottom":
            place(image, icon(folder, "camera", 58), 128, 92)
    elif mode == "ember":
        for i in range(15):
            x = (i * 43 + 13) % 256
            y = (180 - i * 17 - t * 76) % 192
            d.ellipse((x, y, x + 2, y + 2), fill=(246, 164 + i % 5 * 15, 67, 170))
        if screen == "bottom":
            place(image, hero, 128, 100 - 6 * p)
    elif mode == "tide":
        mask = Image.new("L", (256, 192))
        m = ImageDraw.Draw(mask)
        points = [
            (x, round(192 * (1 - p) + 8 * math.sin(x / 27 + t * math.tau)))
            for x in range(256)
        ]
        m.polygon([(0, 192), *points, (255, 192)], fill=255)
        image = Image.composite(
            image, Image.new("RGBA", (256, 192), c["background"]), mask
        )
        if screen == "bottom":
            place(image, hero, 128, 92)
    elif mode == "soul":
        place(image, hero, 72 + 56 * p, 82 + 12 * math.sin(t * math.pi))
        star = icon(folder, "save", 22)
        for i in range(3):
            if t > 0.2 + i * 0.2:
                place(image, star, 80 + i * 48, 134)
    elif mode in ("curtains", "curtain-pop"):
        width = round(128 * (1 - p))
        shade = (99, 25, 48, 255) if mode == "curtains" else (184, 43, 72, 255)
        if width:
            d.rectangle((0, 0, width, 191), fill=shade)
            d.rectangle((255 - width, 0, 255, 191), fill=shade)
            for x in range(0, width, 9):
                d.line((x, 0, x, 191), fill=(234, 147, 117, 80))
                d.line((255 - x, 0, 255 - x, 191), fill=(234, 147, 117, 80))
        if screen == "bottom":
            place(
                image,
                icon(folder, "system", 60),
                128,
                94 + 8 * (1 - p) * math.cos(t * math.tau * 2),
            )
    elif mode == "elements":
        colors = [(144, 199, 218), (169, 192, 120), (239, 151, 99), (236, 218, 170)]
        for i, col in enumerate(colors):
            angle = i * math.tau / 4 + t * 0.35
            r = 38 + 15 * (1 - p)
            x, y = 128 + math.cos(angle) * r, 90 + math.sin(angle) * r
            if t > i * 0.12:
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(*col, 210))
        place(image, icon(folder, "system", 44), 128, 90)
    elif mode == "gems":
        for i, col in enumerate(
            [(245, 180, 199), (160, 221, 210), (202, 183, 234), (248, 217, 143)]
        ):
            angle = i * math.tau / 4 + (1 - p) * 0.7
            r = 33 + 35 * (1 - p)
            x, y = 128 + math.cos(angle) * r, 90 + math.sin(angle) * r
            d.polygon(
                [(x, y - 8), (x + 7, y), (x, y + 8), (x - 7, y)],
                fill=(*col, 220),
                outline=(255, 246, 235, 255),
            )
        if screen == "bottom":
            place(image, hero, 128, 90)
    elif mode == "gate":
        # Gates slide sideways, revealing the wall landscape beneath.
        width = round(128 * (1 - p))
        for left, right in ((0, width), (256 - width, 255)):
            if right >= left:
                d.rectangle((left, 0, right, 191), fill=(78, 86, 84, 255))
                for y in range(0, 192, 16):
                    d.line((left, y, right, y), fill=(131, 135, 117, 255))
        if screen == "bottom":
            place(image, hero, 128, 92)
    else:
        raise ValueError("Missing splash choreography: " + mode)
    return image


def build(theme, folder, *, preview=None):
    c = palette(theme)
    font_path, weight = font_source(
        ROOT, theme, False, Path("/usr/share/fonts/truetype/dejavu")
    )
    title_font = face(font_path, 15, weight)
    small_font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 9
    )
    with tempfile.TemporaryDirectory(prefix="gloam-fandom-splash-") as work:
        work = Path(work)
        frames = []
        for screen in ("top", "bottom"):
            target = work / screen
            target.mkdir()
            for step in range(FRAMES):
                image = scene(folder, screen, step)
                if screen == "bottom":
                    overlay = Image.new("RGBA", (256, 192))
                    d = ImageDraw.Draw(overlay)
                    d.rounded_rectangle(
                        (10, 139, 246, 183),
                        radius=5,
                        fill=(*ImageColor.getrgb(c["background"]), 220),
                    )
                    # Fit the title; proportional font bounds are measured.
                    name = SPECS[theme]["name"]
                    font = title_font
                    for size in range(15, 9, -1):
                        font = face(font_path, size, weight)
                        if d.textbbox((0, 0), name, font=font)[2] <= 224:
                            break
                    d.text((128, 153), name, font=font, anchor="mm", fill=c["text"])
                    d.text(
                        (128, 171),
                        "GLOAM SHELL NDX",
                        font=small_font,
                        anchor="mm",
                        fill=c["muted"],
                    )
                    image.alpha_composite(overlay)
                image.save(target / f"{step:03d}.png")
                with Image.open(folder / "backgrounds" / f"{screen}.png") as source:
                    composed = source.convert("RGBA")
                composed.alpha_composite(image)
                if screen == "top":
                    frames.append(composed.copy())
                else:
                    frames[step] = pair(frames[step], composed)
        data = pack_splash.build(
            top=folder / "backgrounds/top.png",
            bottom=folder / "backgrounds/bottom.png",
            top_logo=work / "top",
            bottom_logo=work / "bottom",
            logo_width=256,
            fps=FPS,
            duration=DURATION,
            poster=(FRAMES - 1) / FPS,
            effect="none",
            fit="native",
            background=c["background"],
            compress=True,
        )
        if preview:
            preview.parent.mkdir(parents=True, exist_ok=True)
            frames[0].save(
                preview,
                save_all=True,
                append_images=frames[1:],
                duration=1000 // FPS,
                loop=0,
                disposal=2,
            )
        return data


def pair(top, bottom):
    image = Image.new("RGB", (256, 396), "#12171d")
    image.paste(top.convert("RGB"), (0, 0))
    image.paste(bottom.convert("RGB"), (0, 204))
    return image
