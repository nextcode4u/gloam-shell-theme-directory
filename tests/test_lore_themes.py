"""Keep the new collection readable, complete and inside native asset budgets."""

import configparser
import copy
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
import xml.etree.ElementTree as ET

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from theme_media import image_pixels
from lore_assets import SPECS, COMPONENTS
from package_collection import ALL_THEMES, package
from theme_icons import CELLS
from build_lore_collection import icon_crop_boxes
from theme_validate import check, parse_ini, splash_info


def luminance(rgb):
    values = [(v >> 3) / 31 for v in rgb]
    values = [
        v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values
    ]
    return sum(a * b for a, b in zip(values, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


class LoreThemeTests(unittest.TestCase):
    def test_retained_art_is_pinned_and_native_sets_are_distinct(self):
        sources = json.loads((ROOT / "config/lore-art.json").read_text())["sources"]
        expected = {
            f"source/art/lore/{t}-{suffix}.png"
            for t in SPECS
            for suffix in ("panorama", "icons")
        }
        expected.update(
            f"source/art/lore/{t}-{suffix}.svg"
            for t, spec in SPECS.items()
            if spec.get("artwork") == "vector"
            for suffix in ("icons", "panorama")
        )
        expected.add("source/art/lore/death-city-moon.png")
        expected.update(
            path for spec in SPECS.values() for path in spec.get("art_sources", [])
        )
        expected.update(
            path
            for spec in SPECS.values()
            for path in spec.get("icon_overrides", {}).values()
        )
        self.assertEqual(set(sources), expected)
        for name, entry in sources.items():
            self.assertEqual(
                hashlib.sha256((ROOT / name).read_bytes()).hexdigest(),
                entry["sha256"],
                name,
            )
        self.assertEqual(len(SPECS), 9)
        for relative in (
            "icons/folder.png",
            "icons/game.png",
            "components/row-selected.png",
            "fonts/heading.dsfont",
        ):
            fingerprints = {
                (ROOT / "themes" / t / relative).read_bytes() for t in SPECS
            }
            self.assertGreaterEqual(
                len(fingerprints),
                7 if relative.startswith("fonts/") else len(SPECS),
                relative,
            )
        self.assertGreaterEqual(len({s["layout"] for s in SPECS.values()}), 7)

    def test_small_text_and_selection_survive_native_quantization(self):
        for theme in SPECS:
            folder = ROOT / "themes" / theme
            p = configparser.ConfigParser()
            p.read(folder / "theme.ini")
            colors = p["colors"]
            for text, background in [
                ("text", "background"),
                ("text", "surface"),
                ("muted", "surface"),
                ("accent", "surface"),
                ("selection_text", "accent"),
            ]:
                self.assertGreaterEqual(
                    contrast(
                        ImageColor.getrgb(colors[text]),
                        ImageColor.getrgb(colors[background]),
                    ),
                    4.5,
                    (theme, text, background),
                )
            for component, text in [
                ("header", "header_text"),
                ("footer", "footer_text"),
                ("row", "text"),
                ("row-selected", "selection_text"),
            ]:
                with Image.open(folder / "components" / f"{component}.png") as im:
                    for x, y in [(10, 12), (16, 16), (22, 20)]:
                        pixel = im.getpixel((x, y))
                        base = ImageColor.getrgb(colors["background"])
                        background = tuple(
                            round((a * pixel[3] + b * (255 - pixel[3])) / 255)
                            for a, b in zip(pixel[:3], base)
                        )
                        self.assertGreaterEqual(
                            contrast(ImageColor.getrgb(colors[text]), background),
                            4.5,
                            (theme, component, x, y),
                        )

    def test_runtime_assets_follow_the_authoring_contract_and_budgets(self):
        for theme in SPECS:
            with self.subTest(theme=theme):
                folder = ROOT / "themes" / theme
                result = check(folder, parse_ini((folder / "theme.ini").read_text()))
                self.assertTrue(result["valid"], result["errors"])
                self.assertIn(theme, ALL_THEMES)
                data = (folder / "assets.gfx").read_bytes()
                self.assertEqual(data[:8], b"GLMART02")
                self.assertLessEqual(len(data), 256 * 1024)
                raw_size, count = struct.unpack_from("<II", data, 8)
                self.assertEqual(len(zlib.decompress(data[16:])), raw_size)
                self.assertLessEqual(raw_size, 512 * 1024)
                self.assertGreater(count, 50)
                for name in COMPONENTS:
                    with Image.open(folder / "components" / f"{name}.png") as im:
                        self.assertEqual(im.size, (32, 32))
                        self.assertLessEqual(
                            set(image_pixels(im.getchannel("A"))), {0, 85, 170, 255}
                        )
                for name in CELLS:
                    with Image.open(folder / "icons" / f"{name}.png") as im:
                        self.assertEqual(im.size, (32, 32))
                        self.assertIsNotNone(im.getchannel("A").getbbox())
                with Image.open(folder / "backgrounds/top.png") as top, Image.open(
                    folder / "backgrounds/bottom.png"
                ) as bottom:
                    self.assertEqual(top.size, bottom.size)
                    self.assertEqual(top.size, (256, 192))
                    self.assertNotEqual(top.tobytes(), bottom.tobytes())
                motion = (folder / "motion/ambient.gtm").read_bytes()
                self.assertEqual(
                    motion[:16], b"GLMFX001" + bytes([8, 32, 32, 0, 0, 0, 0, 0])
                )
                self.assertEqual(len(motion), 16 + 8 * 2304)
                self.assertGreater(
                    len(
                        {motion[16 + i * 2304 : 16 + (i + 1) * 2304] for i in range(8)}
                    ),
                    1,
                )
                splash_info((folder / "splash.gsp").read_bytes())

    def test_generated_moon_keeps_transparency_and_native_color_details(self):
        with Image.open(ROOT / "source/art/lore/death-city-moon.png") as source:
            image = source.convert("RGBA")
            colors = list(image_pixels(image))
            # Ensure real cutout alpha and preserve the characteristic yellow,
            # black eye, white teeth and red mouth details after importing art.
            self.assertEqual(image.getchannel("A").getextrema(), (0, 255))
            for predicate in (
                lambda r, g, b: r > 150 and g > 110 and b < 100,
                lambda r, g, b: max(r, g, b) < 45,
                lambda r, g, b: min(r, g, b) > 190,
                lambda r, g, b: r > g + 40 and r > b + 30,
            ):
                self.assertGreater(
                    sum(a > 200 and predicate(r, g, b) for r, g, b, a in colors), 50
                )
        with Image.open(ROOT / "themes/death-city/icons/folder.png") as icon:
            colors = list(image_pixels(icon.convert("RGBA")))
            self.assertGreater(
                sum(
                    r > 150 and g > 100 and b < 120 and a > 200 for r, g, b, a in colors
                ),
                30,
            )
            self.assertEqual(icon.getchannel("A").getextrema(), (0, 255))

    def test_egadd_package_keeps_external_art_credits_and_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "theme.zip"
            package(output, ["egadd-lab"])
            with zipfile.ZipFile(output) as archive:
                prefix = "_nds/dsi-frontend/themes/egadd-lab/"
                credits = archive.read(prefix + "CREDITS.md").decode()
                self.assertIn("MadFanatic", credits)
                self.assertIn("CC BY-NC-SA 3.0", credits)
                self.assertIn("cropped and resized", credits)
                license_text = archive.read(prefix + "ART-LICENSE.txt").decode()
                self.assertIn("Attribution-NonCommercial-ShareAlike 3.0", license_text)

    def test_all_vector_masters_have_local_unique_ids(self):
        # Repeated pineapple/reflector drawings must not steal another cell's
        # clip or gradient when the atlas is rendered as one SVG document.
        for source in (ROOT / "source/art/lore").glob("*.svg"):
            tree = ET.parse(source)
            ids = [node.attrib["id"] for node in tree.iter() if "id" in node.attrib]
            self.assertEqual(len(ids), len(set(ids)), source.name)
            references = []
            for node in tree.iter():
                for value in node.attrib.values():
                    if value.startswith("url(#") and value.endswith(")"):
                        references.append(value[5:-1])
            self.assertTrue(set(references).issubset(ids), source.name)

    def test_generated_masters_have_real_alpha_and_native_cutouts(self):
        for theme, spec in SPECS.items():
            if spec.get("artwork") not in ("generated-raster", "mixed-raster"):
                continue
            with self.subTest(theme=theme):
                with Image.open(ROOT / f"source/art/lore/{theme}-icons.png") as master:
                    self.assertEqual(master.mode, "RGBA")
                    self.assertGreaterEqual(min(master.size), 1024)
                    alpha = master.getchannel("A")
                    self.assertEqual(alpha.getextrema(), (0, 255))
                    # A pictured checkerboard previously came back with alpha
                    # everywhere above 116. Reject such an opaque backdrop.
                    self.assertGreater(
                        sum(a == 0 for a in image_pixels(alpha)),
                        master.width * master.height // 5,
                    )
                for role in ("folder", "game", "application", "camera"):
                    with Image.open(
                        ROOT / "themes" / theme / "icons" / (role + ".png")
                    ) as icon:
                        self.assertEqual(icon.getchannel("A").getextrema(), (0, 255))

    def test_generated_crop_coordinates_reject_outside_padding(self):
        for theme, spec in SPECS.items():
            with Image.open(ROOT / f"source/art/lore/{theme}-icons.png") as image:
                self.assertEqual(len(icon_crop_boxes(spec, image.size)), 16)
        spec = copy.deepcopy(SPECS["midnight-channel"])
        spec["icon_boxes"][2][0] = -1
        with self.assertRaisesRegex(ValueError, "outside"):
            icon_crop_boxes(spec, (1278, 1230))

    def test_native_prop_silhouettes_survive_reduction(self):
        # These previously became an upright Game Boy and generic square face.
        with Image.open(ROOT / "themes/great-sea/icons/application.png") as icon:
            x0, y0, x1, y1 = icon.getchannel("A").getbbox()
            self.assertGreater(x1 - x0, (y1 - y0) * 1.1)
        with Image.open(ROOT / "themes/royal-cosmos/icons/config.png") as icon:
            colors = list(image_pixels(icon.convert("RGBA")))
            self.assertGreater(
                sum(
                    r > 130 and b > 80 and b > g * 1.1 and a > 200
                    for r, g, b, a in colors
                ),
                10,
            )
        for theme in SPECS:
            with self.subTest(theme=theme):
                url = SPECS[theme].get("reference_url", "")
                self.assertTrue(url.startswith("https://"))
                self.assertIn(url, (ROOT / "themes" / theme / "CREDITS.md").read_text())

    def test_runtime_zip_keeps_credits_and_omits_authoring_files(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "collection.zip"
            package(out, tuple(SPECS))
            with zipfile.ZipFile(out) as archive:
                self.assertIsNone(archive.testzip())
                for theme in SPECS:
                    prefix = f"_nds/dsi-frontend/themes/{theme}/"
                    for name in (
                        "theme.ini",
                        "assets.gfx",
                        "splash.gsp",
                        "CREDITS.md",
                        "MUSIC.md",
                        "MUSIC-LICENSE.txt",
                        "fonts/LICENSE.txt",
                    ):
                        self.assertEqual(
                            archive.read(prefix + name),
                            (ROOT / "themes" / theme / name).read_bytes(),
                        )
                    self.assertNotIn(prefix + "preview.png", archive.namelist())
                self.assertFalse(
                    any(
                        "source/art/" in n or "prompt" in n or n.endswith(".svg")
                        for n in archive.namelist()
                    )
                )
