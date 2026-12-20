"""Distribution and native-budget checks for the ten illustrated fan themes."""

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import wave
import zipfile
import zlib

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from theme_media import image_pixels
from pop_culture_assets import SPECS, COMPONENTS
from package_collection import ALL_THEMES, package
from theme_icons import CELLS
from theme_validate import check, parse_ini, splash_info


class PopCultureTests(unittest.TestCase):
    def test_text_contrast_survives_native_color_quantization(self):
        def luminance(hex_color):
            values = [(v >> 3) / 31 for v in ImageColor.getrgb(hex_color)]
            linear = [
                v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                for v in values
            ]
            return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))

        for theme, spec in SPECS.items():
            background, surface, _, text, muted, accent, ink = spec["colors"]
            for a, b in (
                (text, background),
                (text, surface),
                (muted, surface),
                (accent, surface),
                (ink, accent),
            ):
                light, dark = sorted((luminance(a), luminance(b)), reverse=True)
                self.assertGreaterEqual(
                    (light + 0.05) / (dark + 0.05), 4.5, (theme, a, b)
                )

    def test_all_packs_pass_the_authoring_contract(self):
        self.assertEqual(len(SPECS), 10)
        for theme in SPECS:
            with self.subTest(theme=theme):
                folder = ROOT / "themes" / theme
                result = check(
                    folder,
                    parse_ini((folder / "theme.ini").read_text(encoding="utf-8")),
                )
                self.assertTrue(result["valid"], result["errors"])
                self.assertIn(theme, ALL_THEMES)

    def test_reviewed_sources_and_native_icons(self):
        sources = json.loads(
            (ROOT / "config/pop-culture-art.json").read_text(encoding="utf-8")
        )["sources"]
        expected = {
            f"source/art/pop-culture/{theme}-{suffix}.png"
            for theme in SPECS
            for suffix in ("panorama", "icons")
        }
        expected.update(
            f"source/art/pop-culture/{theme}-icons.svg"
            for theme, spec in SPECS.items()
            if spec.get("vector_icons")
        )
        expected.update(
            f"source/art/pop-culture/{theme}-lore.{suffix}"
            for theme, spec in SPECS.items()
            if spec.get("lore_icons")
            for suffix in ("svg", "png")
        )
        self.assertEqual(set(sources), expected)
        for name, item in sources.items():
            self.assertEqual(
                hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), item["sha256"]
            )
        for theme in SPECS:
            for name in CELLS:
                with Image.open(
                    ROOT / "themes" / theme / "icons" / f"{name}.png"
                ) as icon:
                    self.assertEqual(icon.size, (32, 32))
                    self.assertIsNotNone(icon.getchannel("A").getbbox())

    def test_packs_have_independent_art_type_and_selection(self):
        for relative in (
            "icons/folder.png",
            "components/row-selected.png",
            "backgrounds/top.png",
            "fonts/heading.dsfont",
        ):
            fingerprints = {
                hashlib.sha256(
                    (ROOT / "themes" / theme / relative).read_bytes()
                ).hexdigest()
                for theme in SPECS
            }
            self.assertGreaterEqual(len(fingerprints), 8, relative)
        self.assertGreaterEqual(len({spec["layout"] for spec in SPECS.values()}), 7)
        for theme in SPECS:
            folder = ROOT / "themes" / theme / "backgrounds"
            self.assertNotEqual(
                (folder / "top.png").read_bytes(), (folder / "bottom.png").read_bytes()
            )

    def test_graphics_and_motion_keep_existing_budgets(self):
        for theme in SPECS:
            with self.subTest(theme=theme):
                folder = ROOT / "themes" / theme
                data = (folder / "assets.gfx").read_bytes()
                self.assertEqual(data[:8], b"GLMART02")
                self.assertLessEqual(len(data), 256 * 1024)
                raw_size, count = struct.unpack_from("<II", data, 8)
                raw = zlib.decompress(data[16:])
                self.assertEqual(len(raw), raw_size)
                self.assertLessEqual(raw_size, 512 * 1024)
                self.assertGreater(count, 50)
                for name in COMPONENTS:
                    with Image.open(folder / "components" / f"{name}.png") as image:
                        self.assertEqual(image.size, (32, 32))
                        self.assertLessEqual(
                            set(image_pixels(image.getchannel("A"))), {0, 85, 170, 255}
                        )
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

    def test_licensed_music_and_all_companions_ship_together(self):
        music = json.loads(
            (ROOT / "config/theme-music.json").read_text(encoding="utf-8")
        )["themes"]
        self.assertEqual(len({music[t]["isrc"] for t in SPECS}), 10)
        for theme in SPECS:
            with self.subTest(theme=theme), tempfile.TemporaryDirectory() as temp:
                folder = ROOT / "themes" / theme
                with wave.open(str(folder / "sounds/loop.wav"), "rb") as stream:
                    self.assertEqual(
                        (
                            stream.getnchannels(),
                            stream.getsampwidth(),
                            stream.getframerate(),
                        ),
                        (1, 2, 16000),
                    )
                    self.assertLessEqual(stream.getnframes() * 2, 1024 * 1024)
                out = Path(temp) / "theme.zip"
                package(out, [theme])
                prefix = f"_nds/dsi-frontend/themes/{theme}/"
                with zipfile.ZipFile(out) as archive:
                    for name in (
                        "theme.ini",
                        "assets.gfx",
                        "splash.gsp",
                        "CREDITS.md",
                        "MUSIC.md",
                        "MUSIC-LICENSE.txt",
                        "fonts/LICENSE.txt",
                    ):
                        self.assertIn(prefix + name, archive.namelist())
                    self.assertNotIn(prefix + "preview.png", archive.namelist())
                    self.assertFalse(
                        any(
                            "source/art/" in name or "prompt" in name
                            for name in archive.namelist()
                        )
                    )
