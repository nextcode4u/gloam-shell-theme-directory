"""Keep the new collection readable, complete and inside native asset budgets."""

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
import xml.etree.ElementTree as ET

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lore_assets import SPECS, COMPONENTS
from package_collection import ALL_THEMES, package
from theme_icons import CELLS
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
        expected.update(f"source/art/lore/{t}-icons.svg" for t in SPECS)
        expected.update(
            f"source/art/lore/{t}-panorama.svg"
            for t in SPECS
            if t not in ("midnight-channel", "state-alchemist")
        )
        expected.update(
            (
                "source/art/lore/death-city-moon.svg",
                "source/art/lore/death-city-moon.png",
            )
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
                            set(im.getchannel("A").getdata()), {0, 85, 170, 255}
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

    def test_death_city_redraw_keeps_the_eye_grin_and_transparent_cutout(self):
        with Image.open(ROOT / "source/art/lore/death-city-moon.png") as source:
            image = source.convert("RGBA")
            scale = image.width / 700
            pixel = lambda x, y: image.getpixel((round(x * scale), round(y * scale)))
            # The large black socket and white pupil are independent from the
            # golden rim. A missing gradient/clip previously exported black art.
            self.assertLess(max(pixel(249, 326)[:3]), 35)
            self.assertGreater(min(pixel(232, 326)[:3]), 230)
            self.assertEqual(pixel(500, 70)[3], 0)
            gold = pixel(88, 250)
            self.assertGreater(gold[0], 120)
            self.assertGreater(gold[1], gold[2] + 60)
            red = pixel(102, 540)
            self.assertGreater(red[0], red[1] + 50)
            region = image.crop(
                (
                    round(120 * scale),
                    round(420 * scale),
                    round(410 * scale),
                    round(610 * scale),
                )
            )
            teeth = sum(
                r > 210 and g > 200 and b > 150 and a > 240
                for r, g, b, a in region.getdata()
            )
            self.assertGreater(teeth, region.width * region.height // 3)
        with Image.open(ROOT / "themes/death-city/icons/folder.png") as icon:
            colors = list(icon.convert("RGBA").getdata())
            self.assertGreater(
                sum(r > g + 35 and r > b + 25 and a > 200 for r, g, b, a in colors), 3
            )
            self.assertGreater(
                sum(min(r, g, b) > 200 and a > 200 for r, g, b, a in colors), 5
            )
        for suffix in ("icons", "panorama", "moon"):
            tree = ET.parse(ROOT / f"source/art/lore/death-city-{suffix}.svg")
            identifiers = [
                node.attrib["id"] for node in tree.iter() if "id" in node.attrib
            ]
            self.assertEqual(len(identifiers), len(set(identifiers)), suffix)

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
