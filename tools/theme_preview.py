# SPDX-License-Identifier: GPL-3.0-or-later
"""Fast authoring composition; optional native renderer uses an isolated SD fixture."""

from __future__ import annotations

import configparser
import io
from pathlib import Path
import os
import shutil
import struct
import subprocess
import tempfile
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageColor
from theme_media import image_pixels
from theme_schema import COLORS, FOLDER_ALIASES, folder_key
from theme_validate import inside, font_info, folder_sprites


def content_preview(project, top, palette, mode, selected=0, folders=None, names=None):
    """Illustrative fixture for the bounded native content presets."""
    p = palette
    folders = folders or folder_art(project)
    draw = theme_draw(project, top)
    if mode == "smart":
        mode = "folder"
    title = (
        "sd:/roms"
        if mode == "folder"
        else "Home activity" if mode == "activity" else sample_name(selected, names)
    )
    text(draw, (12, 31), title, p["text"], 232, size=13)
    if mode == "context":
        skin(project, top, "card-selected", (10, 51, 74, 111), p["surface"])
        top.alpha_composite(folders(sample_name(selected, names), 40), (22, 61))
        for y, value, color in (
            (54, "Nintendo DS", p["accent"]),
            (70, "Header selects launch route", p["text"]),
            (86, "Save slot: 0 / 2 overrides", p["muted"]),
            (102, "Checked again at launch", p["muted"]),
        ):
            text(draw, (82, y), value, color, 160, size=10)
        text(
            draw,
            (12, 117),
            "Example studio / Adventure / 2026",
            p["text"],
            232,
            size=10,
        )
        text(
            draw,
            (12, 131),
            "Optional title description / Y: details",
            p["muted"],
            232,
            size=10,
        )
    elif mode == "neighbors":
        for i in range(3):
            focused = i == 1
            x, y, w, h = (89, 50, 78, 79) if focused else (12 + i * 82, 60, 66, 61)
            skin(
                project,
                top,
                "card-selected" if focused else "card",
                (x, y, x + w, y + h),
                p["surface"],
            )
            size = min(w - 20, h - 20)
            top.alpha_composite(
                folders(sample_name(max(0, selected + i - 1), names), size),
                (x + (w - size) // 2, y + (h - size) // 2),
            )
        text(
            draw,
            (12, 132),
            f"{selected+1} / {max(6,selected+1)}",
            p["muted"],
            232,
            size=10,
        )
    else:
        text(
            draw,
            (12, 52),
            (
                "12 files / 3 folders"
                if mode == "folder"
                else "3 pins / 2 collections / 4 requests"
            ),
            p["text"],
            232,
            size=10,
        )
        if mode == "folder":
            text(draw, (12, 68), "DS/DSi 8 / Music 4", p["muted"], 232, size=10)
        for i in range(3):
            y = 87 if mode == "folder" else 72
            skin(
                project,
                top,
                "card",
                (18 + i * 78, y, 82 + i * 78, y + 45),
                p["surface"],
            )
            top.alpha_composite(icon(project, "folder", 24), (38 + i * 78, y + 10))
        text(
            draw,
            (12, 132),
            (
                "Current folder / no recursive scan"
                if mode == "folder"
                else "Recent requests do not measure playtime"
            ),
            p["muted"],
            232,
            size=10,
        )
    horizontal_tabs(
        project,
        top,
        p,
        (
            144
            if project.data["config"].get("layout", {}).get("tab_style") == "icons"
            else 155
        ),
    )


COMPOSED_LAYOUTS = (
    "spotlight",
    "gallery",
    "journal",
    "panorama",
    "dossier",
    "portrait",
)


def composition_boxes(layout):
    """Mirror Gloam's bounded composition geometry, including icon-tab captions."""
    kind = layout.get("top_layout", "gallery")
    above = layout.get("tabs_position") == "top" or (
        not layout.get("tabs_position") and kind == "gallery"
    )
    tabs_height = 32 if layout.get("tab_style") == "icons" else 20
    tabs_y = 26 if above else 176 - tabs_height
    top = tabs_y + tabs_height + 6 if above else 27
    bottom = 173 if above else tabs_y - 6
    height = bottom - top - 24
    title, info = (12, top, 232, 16), None
    if kind == "spotlight":
        art = (76, top + 24, 104, min(height, 104))
    elif kind == "gallery":
        art, info = (14, top + 24, 92, height), (120, top + 24, 124, height)
    elif kind == "panorama":
        art, title = (48, top + 4, 160, bottom - top - 30), (12, bottom - 18, 232, 16)
    elif kind == "dossier":
        art, info = (154, top + 24, 88, height), (12, top + 24, 128, height)
    elif kind == "portrait":
        art = (14, top + 4, 96, bottom - top - 8)
        title, info = (124, top + 2, 120, 16), (124, top + 26, 120, bottom - top - 26)
    else:
        art = (14, top + 4, 60, min(bottom - top - 8, 84))
        title, info = (86, top + 2, 158, 16), (86, top + 26, 158, bottom - top - 26)
    return dict(
        artwork=art, title=title, information=info, tabs=(0, tabs_y, 256, tabs_height)
    )


def text(draw, xy, value, fill, width=236, size=11):
    packs = getattr(draw, "theme_fonts", {})
    pack = packs.get("heading" if size >= 13 else "ui")
    if pack:
        glyphs, height = pack
        x, y = xy
        rgb = ImageColor.getrgb(fill)
        for character in value:
            glyph = glyphs.get(ord(character), glyphs.get(63))
            if glyph is None:
                continue
            advance, mask = glyph
            if x + advance > xy[0] + width:
                break
            ink = Image.new("RGBA", mask.size, rgb + (255,))
            ink.putalpha(mask)
            draw.theme_image.alpha_composite(ink, (int(x), int(y)))
            x += advance
        return
    font = ImageFont.load_default(size=size)
    while value and draw.textlength(value, font=font) > width:
        value = value[:-1]
    draw.text(xy, value, font=font, fill=fill)


@lru_cache(maxsize=16)
def glyph_pack(data):
    info = font_info(data, True)
    height = info["height"]
    glyphs = {}
    proportional = data[:8] == b"DSFONT03"
    count = info["glyphs"]
    stride = 2 + height * 4 if proportional else 24
    for index in range(count):
        start = 16 + index * stride
        advance = data[start] if proportional else 7
        rows = struct.unpack_from(
            "<" + ("I" if proportional else "H") * height,
            data,
            start + 2 if proportional else start,
        )
        mask = Image.new("L", (advance, height))
        mask.putdata(
            [
                ((rows[y] >> (2 * x)) & 3) * 85
                for y in range(height)
                for x in range(advance)
            ]
        )
        cp = index + 32 if index < 95 else index - 95 + 160
        glyphs[cp] = (advance, mask)
    return glyphs, height


def theme_draw(project, image):
    draw = ImageDraw.Draw(image)
    draw.theme_fonts = {}
    draw.theme_image = image
    for role in ("ui", "heading"):
        relative = project.data["config"].get("fonts", {}).get(role, "builtin")
        if relative == "builtin":
            continue
        try:
            draw.theme_fonts[role] = glyph_pack(
                inside(project.theme, relative).read_bytes()
            )
        except (ValueError, OSError):
            pass
    if "heading" not in draw.theme_fonts and "heading" not in project.data[
        "config"
    ].get("fonts", {}):
        draw.theme_fonts["heading"] = draw.theme_fonts.get("ui")
    return draw


def heading(draw, xy, value, fill, width=236):
    """Center the heading face on the same 12px baseline used by Gloam."""
    height = (draw.theme_fonts.get("heading") or ({}, 12))[1]
    text(draw, (xy[0], xy[1] - (height - 12) // 2), value, fill, width, size=13)


SLICED_SKINS = (
    "header",
    "footer",
    "panel",
    "row-selected",
    "tab-selected",
    "card",
    "card-selected",
    "row",
    "icon-frame",
    "artwork-frame",
)


@lru_cache(maxsize=16)
def material_field(data):
    """Decode the same opaque four-bit, screen-anchored shades as Gloam."""
    with Image.open(io.BytesIO(data)) as image:
        if image.size != (256, 192):
            return None
        image = image.convert("RGBA")
        if image.getchannel("A").getextrema() != (255, 255):
            return None
        return tuple(
            (77 * r + 150 * g + 29 * b) >> 12 for r, g, b, _ in image_pixels(image)
        )


def skin_material(project, name):
    if name not in SLICED_SKINS[:8]:
        return None
    options = project.data["config"].get("components", {})
    choices = (
        ("focus_material", "material")
        if name in ("row-selected", "card-selected")
        else ("material",)
    )
    for option in choices:
        relative = options.get(option)
        if not relative:
            continue
        try:
            field = material_field(inside(project.theme, relative).read_bytes())
            if field is not None:
                return field
        except (OSError, ValueError):
            continue
    return None


@lru_cache(maxsize=128)
def slice_positions(length, border, tiled):
    """Keep source trim intact even when the destination is shorter than it."""
    edge = min(border, length // 2)
    result = []
    for position in range(length):
        if edge and position < edge:
            source = 0 if edge == 1 else position * (border - 1) // (edge - 1)
        elif edge and position >= length - edge:
            source = (
                31
                if edge == 1
                else 32
                - border
                + (position - length + edge) * (border - 1) // (edge - 1)
            )
        elif tiled:
            source = border + (position - edge) % (32 - 2 * border)
        else:
            source = border + (position - edge) * (32 - 2 * border) // (
                length - 2 * edge
            )
        result.append(source)
    return tuple(result)


def load_skin(project, name):
    options = project.data["config"].get("components", {})
    directory = options.get("directory", "")
    path = inside(project.theme, directory + "/" + name + ".png") if directory else None
    if not path or not path.is_file():
        return None
    with Image.open(path) as image:
        if image.size != (32, 32):
            return None
        source = image.convert("RGBA")
    if options.get("alpha") == "coverage":
        source.putalpha(source.getchannel("A").point(lambda a: round(a / 85) * 85))
    else:
        source.putalpha(source.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    field = skin_material(project, name) if source.getpixel((16, 16))[3] else None
    return source, field


def skin(project, screen, name, box, fallback, cache=None):
    x, y, right, bottom = box
    width, height = right - x, bottom - y
    if width <= 0 or height <= 0:
        return
    if cache is None:
        cache = {}
    if name not in cache:
        cache[name] = load_skin(project, name)
    if cache[name] is None:
        if fallback is not None:
            ImageDraw.Draw(screen).rectangle(
                (x, y, right - 1, bottom - 1), fill=fallback
            )
        return
    source, field = cache[name]
    options = project.data["config"].get("components", {})
    border = int(options.get("border", "8"))
    tiled = options.get("fill") == "tile" and name in SLICED_SKINS
    columns = slice_positions(width, border, tiled)
    rows = slice_positions(height, border, tiled)
    base = tuple(c >> 3 for c in source.getpixel((16, 16))[:3])
    shades = [
        tuple(max(0, min(31, c + shade - 8)) * 255 // 31 for c in base)
        for shade in range(16)
    ]
    pixels = []
    samples = source.load()
    for row, source_y in enumerate(rows):
        for column, source_x in enumerate(columns):
            r, g, b, alpha = samples[source_x, source_y]
            xx, yy = x + column, y + row
            if (
                field is not None
                and alpha
                and (r >> 3, g >> 3, b >> 3) == base
                and 0 <= xx < 256
                and 0 <= yy < 192
            ):
                r, g, b = shades[field[yy * 256 + xx]]
            pixels.append((r, g, b, alpha))
    patch = Image.new("RGBA", (width, height))
    patch.putdata(pixels)
    screen.alpha_composite(patch, (x, y))


def icon(project, name, size=32):
    directory = project.data["config"].get("icons", {}).get("directory", "icons")
    path = inside(project.theme, directory + "/" + name + ".png")
    if path.is_file():
        with Image.open(path) as image:
            return image.convert("RGBA").resize((size, size), Image.Resampling.NEAREST)
    from theme_media import starter_icon

    return starter_icon(name, COLORS | project.data["config"].get("colors", {})).resize(
        (size, size), Image.Resampling.NEAREST
    )


def folder_slots(project):
    """Resolve once per preview so grid cells never rescan the icon directory."""
    directory = project.data["config"].get("icons", {}).get("directory")
    try:
        return folder_sprites(project.theme, directory) if directory else {}
    except (OSError, ValueError):
        return {}


def folder_art(project, slots=None):
    if slots is None:
        slots = folder_slots(project)

    @lru_cache(maxsize=64)
    def draw(path, size):
        if path:
            try:
                if path.stat().st_size <= 65536:
                    with Image.open(path) as image:
                        if image.size == (32, 32) and image.format == "PNG":
                            return image.convert("RGBA").resize(
                                (size, size), Image.Resampling.NEAREST
                            )
            except (OSError, ValueError):
                pass
        return icon(project, "folder", size)

    def resolve(label, size):
        key = folder_key(label)
        return draw(slots.get(key) or slots.get(FOLDER_ALIASES.get(key)), size)

    return resolve


def tab_highlight(project, screen, palette, box):
    """Shared tab highlight and text roles, matching draw_tab_highlight."""
    x, y, width, height = box
    mode = project.data["config"].get("layout", {}).get("tab_highlight", "skin")
    draw = ImageDraw.Draw(screen)
    if mode == "skin":
        skin(
            project,
            screen,
            "tab-selected",
            (x, y, x + width, y + height),
            palette["accent"],
        )
        return palette.get("tab_text", palette["ink"])
    if mode == "underline":
        draw.rectangle(
            (x, y + height - 2, x + width - 1, y + height - 1), fill=palette["accent"]
        )
    else:
        draw.rectangle((x, y, x + width - 1, y + height - 1), outline=palette["accent"])
    return palette["text"]


def side_tabs(project, screen, palette, left=False):
    layout = project.data["config"].get("layout", {})
    style, rail = layout.get("tab_style", "labels"), -178 if left else 0
    draw = theme_draw(project, screen)
    if style == "pager":
        color = tab_highlight(project, screen, palette, (rail + 182, 60, 65, 76))
        screen.alpha_composite(icon(project, "tab-games", 24), (rail + 202, 68))
        text(draw, (rail + 186, 101), "Games", color, 57)
        text(draw, (rail + 193, 119), "2/6", color, 49)
        text(draw, (rail + 188, 40), "< L/R >", palette["muted"], 56, size=10)
        return
    for i, label in enumerate(("Home", "Games", "Apps", "Media", "System", "Files")):
        if style == "icons":
            x, y = rail + 181 + (i % 2) * 35, 38 + (i // 2) * 34
            if i == 1:
                tab_highlight(project, screen, palette, (x, y, 32, 32))
            screen.alpha_composite(
                icon(project, "tab-" + label.lower(), 20), (x + 6, y + 6)
            )
        else:
            y = 38 + i * 20
            color = (
                tab_highlight(project, screen, palette, (rail + 182, y - 2, 65, 16))
                if i == 1
                else palette["muted"]
            )
            inset = 188
            if style == "numbered":
                text(draw, (rail + 185, y), f"{i + 1:02}", color, 14)
                inset = 205
            text(draw, (rail + inset, y), label, color, 244 - inset)
    if style == "icons":
        text(draw, (rail + 188, 144), "Games", palette["text"], 56)


def horizontal_tabs(project, screen, palette, y):
    layout = project.data["config"].get("layout", {})
    style = layout.get("tab_style", "labels")
    draw = theme_draw(project, screen)
    if style == "pager":
        color = tab_highlight(project, screen, palette, (30, y, 196, 18))
        text(draw, (10, y + 3), "<", palette["accent"], 7)
        text(draw, (239, y + 3), ">", palette["accent"], 7)
        text(draw, (38, y + 3), "Games", color, 135)
        text(draw, (177, y + 3), "2/6", color, 42)
        return
    count, gap = int(layout.get("tab_visible", "3")), int(layout.get("tab_gap", "4"))
    width = (242 - gap * (count - 1)) // count
    for i, label in enumerate(("Home", "Games", "Apps", "Media", "System")[:count]):
        x = 7 + i * (width + gap)
        color = (
            tab_highlight(project, screen, palette, (x, y, width, 18))
            if i == 1
            else palette["muted"]
        )
        if style == "icons":
            screen.alpha_composite(
                icon(project, "tab-" + label.lower(), 16),
                (x + (width - 16) // 2, y + 1),
            )
        else:
            inset = 4
            if style == "numbered":
                text(draw, (x + 3, y + 3), f"{i + 1:02}", color, 14)
                inset = 20
            text(draw, (x + inset, y + 3), label, color, width - inset - 4)
    if style == "icons":
        text(draw, (12, y + 20), "Games", palette["text"], 232)


def browser_text_metrics(style, font_height=12):
    line = max(13, font_height + 1)
    height = (
        max(26, line + font_height) if style == "extended" else max(12, font_height)
    )
    return height, line


def browser_row_height(project, style, size, available=128, font_height=12):
    """Match native complete-row fitting without a blank strip above the footer."""
    icon_pixels = {"small": 16, "medium": 24, "large": 32}[size]
    text_height, _ = browser_text_metrics(style, font_height)
    minimum = text_height + 2
    content = text_height
    if style == "list":
        minimum = max(16, minimum)
    else:
        content = max(content, icon_pixels)
        directory = project.data["config"].get("components", {}).get("directory", "")
        framed = False
        if directory:
            path = inside(project.theme, directory + "/icon-frame.png")
            if path.is_file():
                try:
                    with Image.open(path) as image:
                        framed = image.size == (32, 32)
                except (OSError, ValueError):
                    pass
        minimum = max(minimum, icon_pixels + (4 if framed else 2))
    padding = int(project.data["config"].get("layout", {}).get("row_padding", "0"))
    minimum = max(minimum, content + (padding if 0 <= padding <= 12 else 0))
    rows = available // minimum
    return available // rows if rows else minimum


GRID_PRESETS = {
    "3x2": (3, 2, 32),
    "4x3": (4, 3, 28),
    "6x4": (6, 4, 22),
    "8x5": (8, 5, 20),
    "10x6": (10, 6, 16),
}
FOLDERS = (
    "Adventure",
    "Homebrew",
    "Nintendo DS",
    "Puzzle",
    "A long title to check clipping",
    "Music collection",
)


def sample_name(index, names=None):
    names = names or FOLDERS
    return names[index] if index < len(names) else f"Folder {index + 1}"


def grid_geometry(layout, density, labels, font, bezel):
    """Mirror the file browser's 244 x 128 viewport and minimum label clearance."""
    size = layout.get("icon_size", "large")
    stacked = size != "small"
    if density in GRID_PRESETS:
        columns, rows, pixels = GRID_PRESETS[density]
        stacked = True
        labels = labels and rows <= 4 and 128 // rows - font - 2 * bezel - 2 >= 16
    else:
        columns = {
            "small": 2,
            "medium": 3,
            "large": int(layout.get("large_grid_columns", "4")),
        }[size]
        pixels = {"small": 16, "medium": 24, "large": 32}[size]
        minimum = pixels + 2 * bezel + 2
        if labels and stacked:
            minimum = max(
                46 if size == "large" else 40, min(26, pixels) + 2 * bezel + font + 2
            )
        elif labels:
            minimum = max(minimum, font + 2)
        preferred = (pixels + 20 if stacked else 20) + int(layout.get("row_padding", 0))
        rows = max(1, 128 // max(preferred, minimum))
        if stacked:
            rows = max(rows, min(3 if labels else 4, 128 // minimum))
    width, height = 244 // columns, 128 // rows
    space = height - 2 * bezel - (font + 2 if labels and stacked else 0)
    return columns, rows, min(pixels, space, width - 2 * bezel - 2), labels, stacked


def browser_cards(
    project,
    screen,
    draw,
    palette,
    style,
    selected,
    density,
    labels,
    folders=None,
    names=FOLDERS,
    targets=None,
):
    folders = folders or folder_art(project)
    layout = project.data["config"].get("layout", {})
    size = layout.get("icon_size", "large")
    font = (draw.theme_fonts.get("ui") or ({}, 12))[1]
    frame = load_skin(project, "icon-frame")
    # Keep decoded art only for this render so edits are visible on the next frame.
    cache = {"icon-frame": frame}
    bezel = 2 if frame else 0
    if style == "shelf":
        columns, rows, pixels = 3, 1, {"small": 32, "medium": 40, "large": 48}[size]
        first, left, top, width, height = selected - 1, 17, 56, 80, 84
        draw.rectangle((10, 140, 245, 141), fill=palette["line"])
        draw.rectangle((97, 143, 158, 144), fill=palette["accent"])
        text(draw, (12, 42), f"{selected + 1} / {len(names)}", palette["muted"])
        if labels:
            text(draw, (12, 151), sample_name(selected, names), palette["text"], 230)
        draw.line((12, 168, 243, 168), fill=palette["line"])
        progress = 12 + 224 * selected // (len(names) - 1)
        draw.rectangle((progress, 167, progress + 7, 169), fill=palette["accent"])
    else:
        columns, rows, pixels, labels, stacked = grid_geometry(
            layout, density, labels, font, bezel
        )
        width, height = 244 // columns, 128 // rows
        first = max(0, selected // columns + 1 - rows) * columns
        left, top = (256 - columns * width) // 2, 41
        size_label = palette.get("header_link_text", palette["accent"])
        if density != "10x6":
            draw.rectangle((132, 11, 145, 12), fill=size_label)
        if density != "3x2":
            draw.rectangle((158, 11, 171, 12), fill=size_label)
            draw.rectangle((164, 5, 165, 18), fill=size_label)
    for cell in range(columns * rows):
        index = first + cell
        x, y = left + (cell % columns) * width, top + (cell // columns) * height
        if index >= 60:
            break
        current = index == selected
        if style == "shelf":
            if not 0 <= index < len(names):
                continue
            box = (x, y, x + 62, y + 84)
            ix, iy = x + (62 - pixels) // 2, y + (84 - pixels) // 2
        else:
            box = (x, y, x + width - 1, y + height - 1)
            ix = x + (4 if labels and not stacked else (width - pixels) // 2)
            space = height - (font + 2 if labels and stacked else 0)
            iy = y + (space - pixels) // 2
        if targets is not None and index <= targets["limit"]:
            targets["cells"].append([index, *box])
            targets["columns"] = columns if style == "grid" else 1
        fallback = palette["surface"] if style == "shelf" else None
        skin(
            project,
            screen,
            "card-selected" if current else "card",
            box,
            palette["accent"] if current else fallback,
            cache,
        )
        if frame:
            skin(
                project,
                screen,
                "icon-frame",
                (ix - 2, iy - 2, ix + pixels + 2, iy + pixels + 2),
                None,
                cache,
            )
        screen.alpha_composite(folders(sample_name(index, names), pixels), (ix, iy))
        if style == "grid" and labels:
            inset = 5 if stacked else 4 + pixels + bezel + 2
            ty = height - font - 2 if stacked else (height - font) // 2
            ink = (
                palette.get("selection_text", palette["ink"])
                if current
                else palette["text"]
            )
            text(
                draw,
                (x + inset, y + ty),
                sample_name(index, names),
                ink,
                width - inset - 5,
            )


def preview_backgrounds(project, config, p, layout):
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_dict(config)
    from theme_native.theme_prepared_surfaces import screens

    output = [Image.new("RGBA", (256, 192), p["background"]) for _ in range(2)]
    try:
        for _, index, data in screens(project.theme, parser, inside):
            values = struct.unpack_from("<49152H", data, 8)
            image = Image.new("RGBA", (256, 192))
            image.putdata(
                [
                    (
                        (v & 31) * 255 // 31,
                        ((v >> 5) & 31) * 255 // 31,
                        ((v >> 10) & 31) * 255 // 31,
                        255,
                    )
                    for v in values
                ]
            )
            output[index] = image
            if struct.unpack_from("<I", data, 4)[0] & 4:
                values = struct.unpack_from("<24064H", data, 8 + 98304)
                strip = Image.new("RGBA", (256, 94))
                strip.putdata(
                    [
                        (
                            (v & 31) * 255 // 31,
                            ((v >> 5) & 31) * 255 // 31,
                            ((v >> 10) & 31) * 255 // 31,
                            255,
                        )
                        for v in values
                    ]
                )
                image.paste(strip, (0, 24))
    except (OSError, ValueError):
        pass
    for screen in output:
        if layout.get("chrome", "full") == "full":
            skin(project, screen, "header", (4, 2, 252, 24), None)
            skin(project, screen, "footer", (4, 176, 252, 192), None)
    return output


def render(
    project,
    sample="browser",
    view=None,
    selected=1,
    guides=False,
    density="",
    labels=True,
    folder="",
    parent="",
    targets=None,
    backdrops=None,
):
    # These are display strings only. No preview action browses the host filesystem.
    for label in (folder, parent):
        if len(label.encode()) > 63 or any(c in "/\\" or ord(c) < 32 for c in label):
            raise ValueError("Use a single folder name up to 63 bytes.")
    slots = folder_slots(project)
    names = FOLDERS
    if parent:
        names = ("Favorites", "Classics", "Homebrew", "Multiplayer", "Puzzle", "Sports")
    elif folder:
        # Show the requested spelling first, then the rest of the theme's set.
        matched = folder_key(folder)
        if matched not in slots:
            matched = FOLDER_ALIASES.get(matched)
        names = (folder, *(path.stem for key, path in slots.items() if key != matched))
        names += FOLDERS[len(names) :]
    config = project.data["config"]
    folders = folder_art(project, slots)
    p = COLORS | config.get("colors", {})
    layout = config.get("layout", {})
    style = view or layout.get("view", "extended")
    icon_size = layout.get("icon_size", "large")
    limit = 4 if sample == "settings" else 59 if style == "grid" else len(names) - 1
    selected = max(0, min(selected, limit))
    title = sample_name(selected, names)
    if targets is not None:
        targets.update(
            cells=[],
            columns=1,
            limit=limit,
            selected=selected,
            title=title,
            style=style,
        )
    if backdrops is None:
        output = preview_backgrounds(project, config, p, layout)
    else:
        if not backdrops:
            backdrops.extend(preview_backgrounds(project, config, p, layout))
        output = [screen.copy() for screen in backdrops]
    top, bottom = output
    d = theme_draw(project, top)
    header = config.get("theme", {}).get(
        "header", config.get("theme", {}).get("name", "Gloam")
    )
    heading(
        d,
        (10, 7),
        header,
        p.get("header_text", p["text"]),
        width=122 if config.get("motion", {}).get("ambient") else 138,
    )
    text(d, (201, 7), "2 / 6", p.get("header_text", p["muted"]), width=48, size=10)
    cd = config.get("components", {}).get("directory", "components")
    for name, x in (("battery-high", 164), ("wireless-idle", 182)):
        file = inside(project.theme, cd + "/" + name + ".png")
        if file.is_file():
            with Image.open(file) as image:
                top.alpha_composite(image.convert("RGBA").resize((14, 14)), (x, 6))
    composition = layout.get("top_layout", "sidebar")
    content = layout.get("top_content", "theme")
    if sample == "settings":
        settings = (
            (
                "Theme",
                config.get("theme", {}).get("name", "My theme"),
                "Choose a theme from the SD card.",
            ),
            ("Icon size", icon_size.title(), "Change the size of browser icons."),
            ("Browser view", style.title(), "Choose a layout for this tab."),
            ("Reduced motion", "Off", "Limit animations and scrolling."),
            ("Background music", "Theme", "Use the theme's music while browsing."),
        )
        label, value, help_text = settings[selected]
        if targets is not None:
            targets["title"] = label
        skin(project, top, "panel", (5, 26, 251, 168), p["surface"])
        heading(d, (12, 35), label, p["text"], 232)
        text(d, (12, 62), value, p["accent"], 232)
        text(d, (12, 93), help_text, p["text"], 232)
        text(
            d,
            (12, 147),
            "Preview only" if targets is not None else "Preferences saved",
            p["muted"],
            232,
        )
    elif content not in ("theme", "layout"):
        content_preview(project, top, p, content, selected, folders, names)
    elif composition in ("sidebar", "sidebar_left"):
        offset = 78 if composition == "sidebar_left" else 0
        art_x, art_y = offset + 15, 53
        skin(
            project, top, "card", (art_x, art_y, art_x + 96, art_y + 104), p["surface"]
        )
        padding = max(4, int(config.get("components", {}).get("border", "8")))
        body_height = (d.theme_fonts.get("ui") or ({}, 12))[1]
        label_y = art_y + 104 - padding - body_height * 2 - 2
        outer = min(68, 96 - padding * 2, label_y - 2 - art_y - padding)
        top.alpha_composite(
            folders(title, outer - 4),
            (art_x + (96 - outer) // 2 + 2, art_y + padding + 2),
        )
        text(d, (art_x + padding, label_y), "FOLDER", p["text"], 96 - padding * 2)
        heading(d, (offset + 12, 31), title, p["text"], 154)
        text(d, (offset + 119, 59), "FOLDER", p["accent"], 49)
        text(d, (offset + 119, 115), "DSi", p["muted"], 49)
        text(d, (offset + 119, 131), "SD CARD", p["muted"], 56)
        text(d, (offset + 12, 164), "Y: item details", p["muted"], 154)
        side_tabs(project, top, p, composition == "sidebar_left")
    else:
        boxes = composition_boxes(layout) if composition in COMPOSED_LAYOUTS else None
        art = (
            boxes["artwork"]
            if boxes
            else {
                "scene": (
                    int(layout.get("scene_cover_x", "18")),
                    int(layout.get("scene_cover_y", "34")),
                    int(layout.get("scene_cover_width", "48")),
                    int(layout.get("scene_cover_height", "72")),
                ),
                "poster": (
                    10,
                    48,
                    108,
                    92 if layout.get("tab_style") == "icons" else 104,
                ),
            }[composition]
        )
        x, y, w, h = art
        if composition == "scene":
            size = min(w, h)
            x, y = x + (w - size) // 2, y + (h - size) // 2
            w = h = size
            box = (x - 2, y - 2, x + size + 2, y + size + 2)
        else:
            size = 80 if composition == "poster" else min(w - 12, h - 12, 80)
            box = (x, y, x + w, y + h)
        skin(project, top, "card", box, p["surface"])
        top.alpha_composite(
            folders(title, size), (x + (w - size) // 2, y + (h - size) // 2)
        )
        if composition == "scene":
            heading_height = (d.theme_fonts.get("heading") or ({}, 12))[1]
            body_height = (d.theme_fonts.get("ui") or ({}, 12))[1]
            icons = layout.get("tab_style") == "icons"
            height = heading_height + 8 if icons else 34
            padding = 4 if icons else (height - heading_height - body_height - 2) // 2
            bottom_edge = 140 if icons else 153
            panel_y = bottom_edge - height
            heading_pack = d.theme_fonts.get("heading")
            name_width = (
                sum(heading_pack[0].get(ord(c), (7,))[0] for c in title)
                if heading_pack
                else 7 * len(title)
            )
            width = min(244, max(24, name_width + 12)) if icons else 244
            x = (256 - width) // 2
            skin(
                project,
                top,
                "panel",
                (x, panel_y, x + width, bottom_edge),
                p["surface"],
            )
            text(
                d,
                (x + 6, panel_y + padding),
                title,
                p["text"],
                width - 12,
                size=13,
            )
            if layout.get("tab_style") != "icons":
                text(
                    d,
                    (12, panel_y + padding + heading_height + 2),
                    "FOLDER / Y: details",
                    p["muted"],
                    232,
                    size=9,
                )
        elif boxes:
            tx, ty, tw, _ = boxes["title"]
            heading(d, (tx, ty + 2), title, p["text"], tw)
            if boxes["information"]:
                ix, iy, iw, ih = boxes["information"]
                text(d, (ix, iy), "FOLDER", p["accent"], iw)
                if ih >= 60:
                    text(d, (ix, iy + 48), "SD card", p["muted"], iw)
                if ih >= 78:
                    text(d, (ix, iy + 66), "Y: details", p["muted"], iw)
        else:
            heading(d, (12, 31), title, p["text"], 232)
            text(d, (130, 53), "FOLDER", p["accent"], 112)
            text(d, (130, 105), "Nintendo DSi", p["muted"], 112)
            text(d, (130, 131), "Y: details", p["muted"], 112)
        nav_y = (
            boxes["tabs"][1]
            if boxes
            else (144 if layout.get("tab_style") == "icons" else 155)
        )
        horizontal_tabs(project, top, p, nav_y)
    text(
        d,
        (10, 178),
        "L/R pages" if sample == "settings" else "20:30  L/R tabs",
        p.get("footer_text", p["muted"]),
        164,
        size=9,
    )
    text(d, (202, 178), "SD OK", p.get("footer_text", p["accent"]), 48, size=9)
    d = theme_draw(project, bottom)
    heading(
        d,
        (10, 7),
        "Appearance" if sample == "settings" else "Games",
        p.get("header_text", p["text"]),
        170,
    )
    if sample == "settings":
        text(d, (202, 7), "1 / 7", p.get("header_text", p["muted"]), 48, size=9)
        text(d, (10, 23), "L previous                 R next", p["muted"], 236, size=9)
    else:
        text(
            d, (188, 7), "Settings", p.get("header_link_text", p["accent"]), 58, size=9
        )
        text(
            d,
            (10, 23),
            "sd:/roms" + ("/" + parent if parent else ""),
            p.get("header_text", p["muted"]),
            225,
            size=9,
        )
    if sample == "settings":
        for i, (label, value, _) in enumerate(settings):
            y = 46 + i * 23
            if targets is not None:
                targets["cells"].append([i, 8, y - 2, 248, y + 21])
            skin(
                project,
                bottom,
                "row-selected" if i == selected else "row",
                (8, y - 2, 248, y + 21),
                p["accent"] if i == selected else None,
            )
            text(
                d,
                (14, y + 3),
                label,
                p.get("selection_text", p["ink"]) if i == selected else p["text"],
                140,
                size=10,
            )
            text(
                d,
                (162, y + 3),
                value,
                p.get("selection_text", p["ink"]) if i == selected else p["accent"],
                80,
                size=10,
            )
    elif style in ("grid", "shelf"):
        browser_cards(
            project,
            bottom,
            d,
            p,
            style,
            selected,
            density,
            labels,
            folders,
            names,
            targets,
        )
    else:
        font_height = getattr(d, "theme_fonts", {}).get("ui", ({}, 12))[1]
        text_height, text_line = browser_text_metrics(style, font_height)
        height = browser_row_height(project, style, icon_size, font_height=font_height)
        size = {"small": 16, "medium": 24, "large": 32}[icon_size]
        rows = max(1, 128 // height)
        first = max(0, selected - rows + 1)
        for i, label in enumerate(names[first : first + rows], start=first):
            y = 41 + (i - first) * height
            if targets is not None:
                targets["cells"].append([i, 6, y, 250, y + height])
            skin(
                project,
                bottom,
                "row-selected" if i == selected else "row",
                (6, y, 250, y + height),
                p["accent"] if i == selected else None,
            )
            if style != "list":
                bottom.alpha_composite(
                    folders(label, size), (14, y + (height - size) // 2)
                )
            x = 14 if style == "list" else 14 + size + 6
            text_y = y + (height - text_height) // 2
            color = p.get("selection_text", p["ink"]) if i == selected else p["muted"]
            text(d, (x, text_y), label, color, 234 - x, size=11)
            if style == "extended":
                text(d, (x, text_y + text_line), "FOLDER", color, 234 - x, size=9)
    text(
        d,
        (10, 178),
        (
            "L/R pages  B / START close"
            if sample == "settings"
            else "A Open  B Back  X Search  Y Info  SEL"
        ),
        p.get("footer_text", p["muted"]),
        236,
        size=9,
    )
    if guides:
        for screen in output:
            guide = ImageDraw.Draw(screen)
            guide.rectangle((6, 4, 249, 187), outline="#ee53a4")
            guide.line((0, 173, 255, 173), fill="#ee53a4")
    result = Image.new("RGB", (256, 396), "#11151c")
    result.paste(top.convert("RGB"), (0, 0))
    result.paste(bottom.convert("RGB"), (0, 204))
    return result


def native(project, executable, sample="browser"):
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("Choose a trusted local Gloam host preview executable.")
    with tempfile.TemporaryDirectory(prefix="gloam-native-preview-") as temp:
        root = Path(temp)
        sd = root / "sd"
        folder = sd / "_nds/dsi-frontend/themes" / project.data["id"]
        folder.parent.mkdir(parents=True)
        shutil.copytree(project.theme, folder)
        for name in ("Adventure", "Homebrew", "Nintendo DS", "Puzzle"):
            (sd / "roms" / name).mkdir(parents=True)
        # Gloam restores per-tab preferences at boot. Seed this temporary
        # card with the pack defaults, matching BrowserStyle and IconSize.
        layout = project.data["config"].get("layout", {})
        views = {
            "classic": 0,
            "extended": 1,
            "list": 2,
            "grid": 3,
            "shelf": 4,
            "index": 5,
        }
        sizes = {"small": 0, "large": 1, "medium": 2}
        view = views.get(layout.get("view"), 1)
        size = sizes.get(layout.get("icon_size"), 1)
        (sd / "_nds/dsi-frontend/state.ini").write_text(
            f"version=1\ntheme_id={project.data['id']}\ncategory=1\n"
            f"browser_style={view}\nicon_size={size}\n"
        )
        args = [str(executable), str(sd), str(root / "preview"), "1"]
        if sample == "settings":
            args.append("settings")
        result = subprocess.run(
            args,
            capture_output=True,
            timeout=60,
            env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"),
        )
        if result.returncode:
            raise ValueError(
                result.stderr.decode(errors="replace")[:2000]
                or "Native preview rejected the package."
            )
        image = Image.new("RGB", (256, 396), "#11151c")
        for name, y in (("top", 0), ("bottom", 204)):
            with Image.open(root / f"preview-{name}.ppm") as source:
                image.paste(source, (0, y))
        return image


def motion_preview(project, kind="ambient", play=False):
    """Bounded authoring-only APNGs; Gloam still consumes the existing GTM format."""
    config = project.data["config"]
    palette = COLORS | config.get("colors", {})
    motion = config.get("motion", {})
    images, durations = [], []
    if kind in ("ambient", "overlay"):
        path = inside(project.theme, motion.get("ambient", "motion/ambient.gtm"))
        if not path.is_file() or path.stat().st_size > 16 + 8 * 2304:
            raise ValueError("Import a header accent before previewing it.")
        data = path.read_bytes()
        if (
            len(data) < 16
            or data[:8] != b"GLMFX001"
            or not 1 <= data[8] <= 8
            or data[9:11] != b"  "
            or any(data[11:16])
            or len(data) != 16 + data[8] * 2304
        ):
            raise ValueError("Invalid header accent package.")
        base = (
            None
            if kind == "overlay"
            else render(project).crop((0, 0, 256, 24)).convert("RGBA")
        )
        ticks = max(5, min(120, int(motion.get("ambient_ticks", "12"))))
        for index in range(data[8] if play else 1):
            offset = 16 + index * 2304
            pixels = struct.unpack_from("<1024H", data, offset)
            alpha = data[offset + 2048 : offset + 2304]
            icon = Image.new("RGBA", (16, 16))
            # Native rendering samples every second source pixel, retaining coverage.
            icon.putdata(
                [
                    (
                        (pixels[i] & 31) * 255 // 31,
                        ((pixels[i] >> 5) & 31) * 255 // 31,
                        ((pixels[i] >> 10) & 31) * 255 // 31,
                        ((alpha[i // 4] >> (2 * (i % 4))) & 3) * 85,
                    )
                    for y in range(16)
                    for x in range(16)
                    for i in (y * 64 + x * 2,)
                ]
            )
            if kind == "overlay":
                images.append(icon)
                durations.append(ticks * 1000 / 60)
                continue
            image = Image.new("RGBA", (256, 88), palette["background"])
            image.alpha_composite(base)
            image.alpha_composite(icon, (136, 4))
            image.alpha_composite(
                icon.resize((48, 48), Image.Resampling.NEAREST), (12, 34)
            )
            draw = ImageDraw.Draw(image)
            draw.rectangle((134, 2, 153, 21), outline=palette["accent"])
            text(draw, (72, 42), "3x detail", palette["text"], 174)
            text(
                draw,
                (72, 59),
                "Frame " + str(index + 1) + " / " + str(data[8]),
                palette["muted"],
                174,
            )
            images.append(image)
            durations.append(ticks * 1000 / 60)
    elif kind == "focus":
        enabled = motion.get("focus", "off") == "pulse"
        for elapsed in [0, 4, 12] if play and enabled else [12]:
            image = Image.new("RGBA", (256, 48), palette["background"])
            skin(project, image, "row-selected", (6, 4, 250, 44), palette["surface"])
            draw = theme_draw(project, image)
            text(
                draw,
                (18, 15),
                "Selected item",
                palette.get("selection_text", palette["text"]),
                220,
            )
            if elapsed < 12:
                gleam = Image.new("RGBA", (1, 34), palette["accent"])
                gleam.putalpha(170 if elapsed < 4 else 85)
                image.alpha_composite(gleam, (8, 7))
            images.append(image)
            durations.append(
                [4 * 1000 / 60, 8 * 1000 / 60, 800][[0, 4, 12].index(elapsed)]
            )
    else:
        raise ValueError("Unknown motion preview.")
    output = io.BytesIO()
    images[0].save(
        output,
        "PNG",
        save_all=len(images) > 1,
        append_images=images[1:],
        duration=durations,
        loop=0,
        disposal=0,
        blend=0,
    )
    return output.getvalue()
