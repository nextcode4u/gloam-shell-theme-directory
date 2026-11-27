# SPDX-License-Identifier: GPL-3.0-or-later
"""The complete pack and private audio import stay useful and publication-safe."""

import configparser
import hashlib
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import wave

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_danielle_plaid as builder
from theme_validate import check, parse_ini
from package_collection import ALL_THEMES


def contrast(a, b):
    def luminance(value):
        values = [v / 255 for v in ImageColor.getrgb(value)]
        values = [
            v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values
        ]
        return sum(a * b for a, b in zip(values, (0.2126, 0.7152, 0.0722)))

    x, y = sorted((luminance(a), luminance(b)))
    return (y + 0.05) / (x + 0.05)


class DaniellePlaidTest(unittest.TestCase):
    def test_complete_pack_and_contrast(self):
        root = ROOT / "themes/danielle-plaid"
        config = parse_ini((root / "theme.ini").read_text())
        result = check(root, config)
        self.assertTrue(result["valid"], result["errors"])
        self.assertIn(builder.ID, ALL_THEMES)
        self.assertNotIn("music", config["audio"])
        self.assertFalse((root / "sounds/loop.wav").exists())
        self.assertNotEqual(
            (root / "backgrounds/top.png").read_bytes(),
            (root / "backgrounds/bottom.png").read_bytes(),
        )
        for name in builder.converter("pack_theme_assets").ICONS:
            with Image.open(root / "icons" / (name + ".png")) as image:
                self.assertEqual(image.size, (32, 32))
                self.assertIsNotNone(image.getchannel("A").getbbox())
        for name in builder.converter("pack_theme_assets").COMPONENTS:
            with Image.open(root / "components" / (name + ".png")) as image:
                self.assertEqual(image.size, (32, 32))
                self.assertLessEqual(
                    set(image.getchannel("A").tobytes()), {0, 85, 170, 255}
                )
        colors = config["colors"]
        for text, background in [
            ("text", "surface"),
            ("muted", "surface"),
            ("accent", "surface"),
            ("selection_text", "accent"),
        ]:
            self.assertGreaterEqual(contrast(colors[text], colors[background]), 4.5)
        for name, foreground in [
            ("row", "text"),
            ("row-selected", "selection_text"),
            ("footer", "footer_text"),
            ("header", "header_text"),
        ]:
            with Image.open(root / "components" / (name + ".png")) as image:
                rgb = image.convert("RGB").getpixel((16, 16))
                self.assertGreaterEqual(
                    contrast(colors[foreground], "#%02x%02x%02x" % rgb), 4.5, name
                )

    def test_private_import_cannot_write_public_theme(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "loop.wav"
            source.write_bytes(b"not opened because the output is forbidden")
            with self.assertRaisesRegex(ValueError, "outside public"):
                builder.personal_copy(source, ROOT / "themes/danielle-plaid")

    @unittest.skipUnless(
        shutil.which("ffmpeg"), "FFmpeg needed for local audio conversion"
    )
    def test_private_music_preserves_duration_and_rejects_oversize_before_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            source = temp / "music with spaces.wav"
            with wave.open(str(source), "wb") as output:
                output.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
                output.writeframes(b"\0\0" * 22050)
            digest = hashlib.sha256(source.read_bytes()).digest()
            destination = temp / "personal"
            builder.personal_copy(source, destination)
            with wave.open(str(destination / "sounds/loop.wav"), "rb") as recording:
                self.assertEqual(recording.getframerate(), 9600)
                self.assertEqual(recording.getnframes(), 9600)
                self.assertEqual(
                    (recording.getnchannels(), recording.getsampwidth()), (1, 2)
                )
            self.assertEqual(hashlib.sha256(source.read_bytes()).digest(), digest)
            config = configparser.ConfigParser()
            config.read(destination / "theme.ini")
            self.assertEqual(config["audio"]["music"], "sounds/loop.wav")
            old = (destination / "sounds/loop.wav").read_bytes()
            with wave.open(str(source), "wb") as output:
                output.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                output.writeframes(b"\0\0" * (8000 * 56))
            with self.assertRaisesRegex(ValueError, "exceeds"):
                builder.personal_copy(source, destination)
            self.assertEqual((destination / "sounds/loop.wav").read_bytes(), old)
            self.assertFalse((ROOT / "themes/danielle-plaid/sounds/loop.wav").exists())


if __name__ == "__main__":
    unittest.main()
