"""The shipped desktop/device packs remain complete, bounded and attributable."""

import configparser
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from theme_media import image_pixels
from inspired_assets import SPECS, COMPONENTS
from theme_icons import CELLS
from package_collection import package, INSPIRED_COLLECTION


class InspiredCollectionTests(unittest.TestCase):
    def test_source_masters_and_complete_runtime_inputs(self):
        sources = json.loads(
            (ROOT / "config/inspired-art.json").read_text(encoding="utf-8")
        )["sources"]
        for relative, record in sources.items():
            self.assertEqual(
                hashlib.sha256((ROOT / relative).read_bytes()).hexdigest(),
                record["sha256"],
            )
        font_pairs, silhouettes = set(), set()
        for name in SPECS:
            with self.subTest(theme=name):
                folder = ROOT / "themes" / name
                config = configparser.ConfigParser()
                config.read(folder / "theme.ini", encoding="utf-8")
                for section in ("fonts", "audio", "backgrounds"):
                    for key, relative in config[section].items():
                        if key == "strength":
                            continue
                        path = folder / relative
                        self.assertTrue(path.resolve().is_relative_to(folder.resolve()))
                        self.assertTrue(path.is_file(), relative)
                for directory, names in (("icons", CELLS), ("components", COMPONENTS)):
                    for kind in names:
                        with Image.open(folder / directory / (kind + ".png")) as image:
                            self.assertEqual(image.size, (32, 32))
                            self.assertEqual(image.mode, "RGBA")
                with Image.open(folder / "icons/folder.png") as icon:
                    silhouettes.add(icon.getchannel("A").tobytes())
                font_pairs.add(
                    tuple(
                        (folder / "fonts" / (role + ".dsfont")).read_bytes()
                        for role in ("ui", "heading")
                    )
                )
                prepared = (folder / "assets.gfx").read_bytes()
                self.assertEqual(prepared[:8], b"GLMART02")
                runtime = sum(
                    p.stat().st_size
                    for p in folder.rglob("*")
                    if p.is_file() and p.suffix != ".md" and "preview" not in p.name
                )
                self.assertLess(runtime, 2 * 1024 * 1024, name)
        self.assertEqual(len(font_pairs), 7)
        self.assertEqual(len(silhouettes), 7)

    def test_text_contrast_on_actual_control_surfaces(self):
        def luminance(rgb):
            # Check the colors the DS can actually display, after RGB555 packing.
            values = [(channel >> 3) / 31 for channel in rgb]
            linear = [
                v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                for v in values
            ]
            return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))

        for theme in (
            "portal-terminal",
            "synthwave",
            "aero-glass",
            "desktop-98",
            "classic-ds",
            "pokedex",
        ):
            folder = ROOT / "themes" / theme
            config = configparser.ConfigParser()
            config.read(folder / "theme.ini", encoding="utf-8")
            for component in (
                "header",
                "footer",
                "panel",
                "row",
                "row-selected",
                "card-selected",
                "tab-selected",
            ):
                with Image.open(
                    folder / "components" / (component + ".png")
                ) as surface:
                    pixel = surface.getpixel((16, 16))
                    base = ImageColor.getrgb(config["colors"]["surface"])
                    blended = tuple(
                        round(c * pixel[3] / 255 + b * (1 - pixel[3] / 255))
                        for c, b in zip(pixel[:3], base)
                    )
                    background = luminance(blended)
                if component in ("row-selected", "card-selected"):
                    keys = ("selection_text",)
                elif component == "tab-selected":
                    keys = ("tab_text",)
                elif component in ("header", "footer") and config.has_option(
                    "colors", component + "_text"
                ):
                    keys = (component + "_text",)
                else:
                    keys = ("text", "muted", "accent")
                for key in keys:
                    ink = luminance(ImageColor.getrgb(config["colors"][key]))
                    ratio = (max(ink, background) + 0.05) / (
                        min(ink, background) + 0.05
                    )
                    self.assertGreaterEqual(ratio, 4.5, (theme, component, key, ratio))

        # Aero's upper pane is translucent: also check the composed wallpaper,
        # not just the isolated component centers, where actual labels appear.
        folder = ROOT / "themes/aero-glass"
        with Image.open(folder / "backgrounds/top.png") as background, Image.open(
            folder / "backgrounds/material-top.png"
        ) as surface:
            composed = Image.alpha_composite(background.convert("RGBA"), surface)
        config.read(folder / "theme.ini", encoding="utf-8")
        for box in ((12, 28, 244, 44), (120, 51, 244, 138)):
            for key in ("text", "muted", "accent"):
                ink = luminance(ImageColor.getrgb(config["colors"][key]))
                for rgb in image_pixels(composed.crop(box)):
                    paper = luminance(rgb[:3])
                    ratio = (max(ink, paper) + 0.05) / (min(ink, paper) + 0.05)
                    self.assertGreaterEqual(ratio, 4.5, ("aero-glass", box, key))

    def test_classic_ds_full_width_status_and_separate_cursor_corners(self):
        folder = ROOT / "themes/classic-ds"
        with Image.open(folder / "backgrounds/top.png") as wallpaper:
            left, right = wallpaper.getpixel((0, 12)), wallpaper.getpixel((255, 12))
            self.assertEqual(left, right)
            self.assertGreater(left[2], left[0])
        for name in ("row-selected", "card-selected", "tab-selected"):
            with Image.open(folder / "components" / (name + ".png")) as cursor:
                # The cursor is four brackets, with open space between them.
                self.assertEqual(cursor.getpixel((16, 0))[3], 0)
                self.assertEqual(cursor.getpixel((0, 16))[3], 0)
                corner = cursor.getpixel((1, 1))
                self.assertGreater(corner[2], corner[0])
                self.assertEqual(corner[3], 255)
        for name, dominant in (("battery-low", 0), ("battery-full", 1)):
            with Image.open(folder / "components" / (name + ".png")) as status:
                pixels = [p for p in image_pixels(status) if p[3] == 255]
                self.assertTrue(
                    any(
                        p[dominant]
                        > max(p[(dominant + 1) % 3], p[(dominant + 2) % 3]) + 40
                        for p in pixels
                    )
                )

    def test_desktop98_has_pixel_icons_and_native_workspace_surfaces(self):
        folder = ROOT / "themes/desktop-98"
        config = configparser.ConfigParser()
        config.read(folder / "theme.ini", encoding="utf-8")
        for screen in ("top", "bottom"):
            with Image.open(folder / config["backgrounds"][screen]) as workspace:
                self.assertEqual(workspace.size, (256, 192))
                self.assertLessEqual(len(workspace.getcolors()), 5)
            self.assertFalse(config.has_option("backgrounds", screen + "_surface"))
        self.assertEqual(len(list((folder / "backgrounds").glob("*.png"))), 2)
        for path in (folder / "icons").glob("*.png"):
            with Image.open(path) as icon:
                self.assertTrue(set(image_pixels(icon.getchannel("A"))) <= {0, 255})
                self.assertLessEqual(len(icon.getcolors()), 32, path.name)

    def test_pokedex_keeps_casing_outside_readable_celadon_surfaces(self):
        folder = ROOT / "themes/pokedex"
        for screen in ("top", "bottom"):
            with Image.open(
                folder / "backgrounds" / ("material-" + screen + ".png")
            ) as surface:
                self.assertEqual(surface.getpixel((0, 0))[3], 0)
                self.assertGreaterEqual(surface.getpixel((128, 100))[3], 170)
                self.assertLessEqual(surface.getpixel((128, 100))[3], 205)
                r, g, b, _ = surface.getpixel((128, 100))
                self.assertGreater(g, r)
                self.assertGreater(g, b)
        for name in ("panel", "row", "card"):
            with Image.open(folder / "components" / (name + ".png")) as component:
                self.assertEqual(component.getpixel((16, 16))[3], 255, name)
        for name in ("icon-frame", "artwork-frame"):
            with Image.open(folder / "components" / (name + ".png")) as component:
                self.assertEqual(component.getpixel((16, 16))[3], 0, name)
        with Image.open(folder / "backgrounds/top.png") as top, Image.open(
            folder / "backgrounds/bottom.png"
        ) as bottom:
            self.assertNotEqual(top.tobytes(), bottom.tobytes())

    def test_pokedex_text_contrast_across_both_preblended_reading_areas(self):
        from theme_native.theme_prepared_surfaces import screens, color555

        folder = ROOT / "themes/pokedex"
        config = configparser.ConfigParser()
        config.read(folder / "theme.ini", encoding="utf-8")

        def light(pixel):
            values = [((pixel >> shift) & 31) / 31 for shift in (0, 5, 10)]
            return sum(
                w * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
                for v, w in zip(values, (0.2126, 0.7152, 0.0722))
            )

        inks = [
            light(color555(config["colors"][key]))
            for key in ("text", "muted", "accent")
        ]
        for _, _, data in screens(folder, config, lambda root, path: root / path):
            pixels = struct.unpack_from("<" + "H" * (256 * 192), data, 8)
            for y in range(32, 171):
                for x in range(10, 247):
                    background = light(pixels[y * 256 + x])
                    for ink in inks:
                        ratio = (max(ink, background) + 0.05) / (
                            min(ink, background) + 0.05
                        )
                        self.assertGreaterEqual(ratio, 4.5, (x, y, ratio))

    def test_intros_use_three_still_layers_not_full_screen_movies(self):
        for name in SPECS:
            with self.subTest(theme=name):
                data = (ROOT / "themes" / name / "splash.gsp").read_bytes()
                self.assertEqual(data[:8], b"GLOMSP03")
                self.assertEqual(
                    struct.unpack_from("<II", data, 8),
                    (len(data), zlib.crc32(data[16:])),
                )
                self.assertEqual(struct.unpack_from("<HHB", data, 16), (72, 66, 3))
                self.assertEqual(struct.unpack_from("<II", data, 24), (0, 0))
                self.assertLess(len(data), 128 * 1024)
                for layer in range(3):
                    self.assertEqual(
                        struct.unpack_from("<H", data, 40 + layer * 64)[0], 1
                    )

    def test_installable_collection_has_notices_and_no_previews(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "collection.zip"
            package(target, INSPIRED_COLLECTION)
            with zipfile.ZipFile(target) as zipped:
                names = zipped.namelist()
                self.assertEqual(len([n for n in names if n.endswith("/theme.ini")]), 7)
                self.assertFalse(
                    any(
                        "preview" in Path(n).name or Path(n).name.startswith(".")
                        for n in names
                    )
                )
                for theme in SPECS:
                    prefix = "_nds/dsi-frontend/themes/" + theme + "/"
                    for name in (
                        "splash.gsp",
                        "assets.gfx",
                        "CREDITS.md",
                        "MUSIC.md",
                        "MUSIC-LICENSE.txt",
                        "fonts/LICENSE.txt",
                    ):
                        self.assertIn(prefix + name, names)
