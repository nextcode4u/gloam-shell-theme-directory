"""Validate complete packs, source provenance, native readability and custom intros."""

import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from fandom_assets import SPECS, component, reading_surface
from package_collection import package
from splash_motion import render
from theme_validate import check, parse_ini, splash_info


def luminance(rgb):
    values = [(v >> 3) / 31 for v in rgb]
    values = [
        v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values
    ]
    return sum(v * w for v, w in zip(values, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    high, low = sorted(
        (luminance(ImageColor.getrgb(a)), luminance(ImageColor.getrgb(b))), reverse=True
    )
    return (high + 0.05) / (low + 0.05)


class FandomCollectionTests(unittest.TestCase):
    def test_poster_backings_follow_the_legacy_title_and_details_positions(self):
        for theme, spec in SPECS.items():
            if spec["layout"] != "poster":
                continue
            with self.subTest(theme=theme):
                surface = reading_surface(theme, "top")
                self.assertGreaterEqual(surface.getpixel((12, 35))[3], 235)
                self.assertGreaterEqual(surface.getpixel((132, 136))[3], 235)
                self.assertEqual(surface.getpixel((86, 80))[3], 0)
                for x in (130, 160, 220):
                    for y in (131, 136, 146):
                        self.assertEqual(surface.getpixel((x, y))[3], 255)

    def test_panel_skins_keep_rounded_cutouts_and_a_readable_material_fill(self):
        for theme, spec in SPECS.items():
            with self.subTest(theme=theme):
                panel = component(theme, "panel")
                self.assertEqual(panel.getpixel((0, 0))[3], 0)
                self.assertEqual(
                    panel.getpixel((16, 16)),
                    (*ImageColor.getrgb(spec["colors"][1]), 255),
                )

    def test_reading_surfaces_protect_tabs_without_a_second_scene_panel(self):
        for theme, spec in SPECS.items():
            with self.subTest(theme=theme):
                surface = reading_surface(theme, "top")
                for x in (12, 64, 128, 192, 243):
                    self.assertGreaterEqual(surface.getpixel((x, 169))[3], 235)
                if spec["layout"] == "scene":
                    self.assertEqual(surface.getpixel((128, 125))[3], 0)

    def test_reading_backing_dims_but_does_not_hide_busy_art(self):
        for theme, alpha_cap in (
            ("green-hill", 155),
            ("night-shift", 155),
            ("fallen-human", 155),
            ("digital-circus", 155),
            ("deoxys-signal", 175),
        ):
            with self.subTest(theme=theme):
                surface = reading_surface(theme, "bottom")
                self.assertEqual(surface.getpixel((1, 90))[3], 0)
                for y in (48, 90, 167):
                    alpha = surface.getpixel((128, y))[3]
                    self.assertGreaterEqual(alpha, 110)
                    self.assertLessEqual(alpha, alpha_cap)
                with Image.open(
                    ROOT / "themes" / theme / "backgrounds/material-bottom.png"
                ) as installed:
                    self.assertEqual(
                        installed.convert("RGBA").tobytes(), surface.tobytes()
                    )
        card = component("digital-circus", "card")
        self.assertEqual(card.getpixel((16, 10))[3], 170)
        self.assertEqual(card.getpixel((16, 26))[3], 255)

    @unittest.skipUnless(
        os.environ.get("GLOAM_SOURCE"), "Set GLOAM_SOURCE for native splash checks"
    )
    def test_custom_intros_match_the_native_player(self):
        gloam = Path(os.environ["GLOAM_SOURCE"])
        with tempfile.TemporaryDirectory() as tmp:
            executable = Path(tmp) / "splash-player"
            pixels = Path(tmp) / "pixels.rgb"
            subprocess.run(
                [
                    "cc",
                    "-std=c11",
                    "-D_DEFAULT_SOURCE",
                    "-g",
                    "-fsanitize=address,undefined",
                    "-ffunction-sections",
                    "-fdata-sections",
                    "-Wl,--gc-sections",
                    "-I" + str(gloam / "arm9/include"),
                    "-I" + str(gloam / "third_party/stb"),
                    "-I" + str(gloam / "third_party/lodepng"),
                    str(gloam / "arm9/source/splash.c"),
                    str(gloam / "arm9/source/image_decode.c"),
                    str(gloam / "arm9/source/image_input.c"),
                    str(ROOT / "tests/native_splash_preview.c"),
                    "-o",
                    str(executable),
                ],
                check=True,
            )
            for theme in SPECS:
                package = ROOT / "themes" / theme / "splash.gsp"
                data = package.read_bytes()
                for tick, reduced in ((0, False), (30, False), (66, False), (0, True)):
                    with self.subTest(theme=theme, tick=tick, reduced=reduced):
                        subprocess.run(
                            [
                                str(executable),
                                str(package),
                                str(tick),
                                str(int(reduced)),
                                str(pixels),
                            ],
                            check=True,
                        )
                        self.assertEqual(
                            pixels.read_bytes(), render(data, tick, reduced).tobytes()
                        )

    def test_reviewed_source_pins_cover_every_retained_master(self):
        entries = json.loads(
            (ROOT / "config/fandom-art.json").read_text(encoding="utf-8")
        )["sources"]
        actual = {
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / "source/art/fandom").iterdir()
            if p.is_file()
        }
        self.assertEqual(set(entries), actual)
        for name, spec in entries.items():
            self.assertEqual(
                hashlib.sha256((ROOT / name).read_bytes()).hexdigest(),
                spec["sha256"],
                name,
            )
            self.assertTrue(spec["origin"])
        for theme, spec in SPECS.items():
            for suffix in ("icons", "panorama"):
                self.assertIn(f"source/art/fandom/{theme}-{suffix}.png", entries)
            for path in spec.get("icon_overrides", {}).values():
                self.assertIn(path, entries)

    def test_packs_are_complete_and_readable_at_rgb555_precision(self):
        music = json.loads(
            (ROOT / "config/theme-music.json").read_text(encoding="utf-8")
        )["themes"]
        for theme in SPECS:
            with self.subTest(theme=theme):
                folder = ROOT / "themes" / theme
                config = parse_ini((folder / "theme.ini").read_text(encoding="utf-8"))
                result = check(folder, config)
                self.assertTrue(result["valid"], result["errors"])
                colors = config["colors"]
                for foreground, background in [
                    ("text", "background"),
                    ("text", "surface"),
                    ("muted", "surface"),
                    ("accent", "surface"),
                    ("selection_text", "accent"),
                ]:
                    self.assertGreaterEqual(
                        contrast(colors[foreground], colors[background]),
                        4.5,
                        (theme, foreground, background),
                    )
                top = Image.open(folder / "backgrounds/top.png").convert("RGB")
                bottom = Image.open(folder / "backgrounds/bottom.png").convert("RGB")
                self.assertEqual(top.size, (256, 192))
                self.assertEqual(bottom.size, (256, 192))
                self.assertNotEqual(top.tobytes(), bottom.tobytes())
                for name in (
                    "folder",
                    "game",
                    "application",
                    "system",
                    "camera",
                    "audio",
                    "book",
                ):
                    with Image.open(folder / "icons" / f"{name}.png") as icon:
                        self.assertEqual(icon.size, (32, 32))
                        self.assertEqual(icon.getchannel("A").getextrema(), (0, 255))
                        self.assertIsNotNone(icon.getchannel("A").getbbox())
                data = (folder / "assets.gfx").read_bytes()
                self.assertEqual(data[:8], b"GLMART02")
                size = struct.unpack_from("<I", data, 8)[0]
                self.assertEqual(len(zlib.decompress(data[16:])), size)
                self.assertLessEqual(size, 512 * 1024)
                self.assertLessEqual(len(data), 256 * 1024)
                self.assertIn(
                    music[theme]["title"],
                    (folder / "MUSIC.md").read_text(encoding="utf-8"),
                )
        # Independently licensed recordings, not the same loop on every pack.
        self.assertEqual(len({music[t]["wav_sha256"] for t in SPECS}), len(SPECS))

    def test_intros_load_backgrounds_once_and_have_individual_motion(self):
        first_frames = set()
        last_frames = set()
        for theme in SPECS:
            with self.subTest(theme=theme):
                data = (ROOT / "themes" / theme / "splash.gsp").read_bytes()
                splash_info(data)
                self.assertLessEqual(len(data), 192 * 1024)
                self.assertEqual(data[:8], b"GLOMSP03")
                self.assertEqual(data[20], 4)
                frames = [
                    struct.unpack_from("<H", data, 32 + i * 64 + 8)[0] for i in range(4)
                ]
                self.assertEqual(frames, [1, 1, 12, 12])
                length, poster = struct.unpack_from("<HH", data, 16)
                self.assertEqual(length, 72)
                self.assertEqual(poster, 66)
                first = render(data, 0)
                last = render(data, poster)
                self.assertNotEqual(first.tobytes(), last.tobytes())
                self.assertEqual(
                    last.tobytes(), render(data, 0, reduced=True).tobytes()
                )
                first_frames.add(hashlib.sha256(first.tobytes()).digest())
                last_frames.add(hashlib.sha256(last.tobytes()).digest())
        self.assertEqual(len(first_frames), len(SPECS))
        self.assertEqual(len(last_frames), len(SPECS))

    def test_zip_retains_third_party_art_terms_and_excludes_work_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "green-hill.zip"
            package(output, ["green-hill"])
            with zipfile.ZipFile(output) as archive:
                prefix = "_nds/dsi-frontend/themes/green-hill/"
                credits = archive.read(prefix + "CREDITS.md").decode()
                self.assertIn("Amitzy", credits)
                self.assertIn("CC BY-NC-SA 3.0", credits)
                self.assertIn(
                    "Attribution-NonCommercial-ShareAlike 3.0",
                    archive.read(prefix + "ART-LICENSE.txt").decode(),
                )
                self.assertIn(prefix + "art/sonic.png", archive.namelist())
                for name in archive.namelist():
                    self.assertNotIn("source/art/", name)
                    self.assertNotIn("prompt", name.lower())
                    self.assertFalse(name.endswith("preview.png"))


if __name__ == "__main__":
    unittest.main()
