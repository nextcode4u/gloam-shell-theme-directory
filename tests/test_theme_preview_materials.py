# SPDX-License-Identifier: GPL-3.0-or-later
"""Material authoring previews should show actual shading, not a flat substitute."""
import itertools
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from theme_media import png
from theme_preview import skin
from theme_project import ThemeProject


class MaterialPreviewTests(unittest.TestCase):
    def test_omitted_border_uses_the_native_eight_pixel_default(self):
        source = Image.new("RGBA", (32, 32), "white")
        for x in range(8):
            for y in range(32):
                source.putpixel((x, y), (x * 30, 0, 0, 255))
        self.asset("components/panel.png", source)
        options = self.project.data["config"]["components"]
        options.pop("border")
        inherited = Image.new("RGBA", (256, 192))
        skin(self.project, inherited, "panel", (10, 40, 180, 64), None)
        options["border"] = "8"
        explicit = Image.new("RGBA", (256, 192))
        skin(self.project, explicit, "panel", (10, 40, 180, 64), None)
        self.assertEqual(inherited.tobytes(), explicit.tobytes())

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = ThemeProject(self.temp.name)
        self.project.data["config"]["components"] = {
            "directory": "components",
            "border": "6",
            "alpha": "coverage",
        }

    def asset(self, name, image):
        self.project.write_asset(name, png(image))

    def test_material_is_screen_anchored_and_preserves_trim_and_cutouts(self):
        source = Image.new("RGBA", (32, 32), (128, 128, 128, 255))
        source.putpixel((0, 0), (0, 0, 0, 0))
        for x in range(6, 26):
            source.putpixel((x, 0), (255, 0, 0, 255))
        self.asset("components/panel.png", source)
        field = Image.new("RGB", (256, 192), "black")
        field.paste("white", (128, 0, 256, 192))
        self.asset("materials/base.png", field)
        self.project.data["config"]["components"]["material"] = "materials/base.png"
        screen = Image.new("RGBA", (256, 192), "blue")
        skin(self.project, screen, "panel", (10, 40, 80, 80), None)
        skin(self.project, screen, "panel", (150, 40, 220, 80), None)
        self.assertLess(screen.getpixel((40, 60))[0], screen.getpixel((180, 60))[0])
        self.assertEqual(screen.getpixel((10, 40)), (0, 0, 255, 255))
        self.assertEqual(screen.getpixel((20, 40)), (255, 0, 0, 255))

    def test_focus_material_and_missing_focus_fallback(self):
        for name in ("row", "row-selected"):
            self.asset(
                "components/" + name + ".png",
                Image.new("RGBA", (32, 32), (128, 128, 128, 255)),
            )
        self.asset("materials/base.png", Image.new("RGB", (256, 192), "black"))
        self.asset("materials/focus.png", Image.new("RGB", (256, 192), "white"))
        options = self.project.data["config"]["components"]
        options.update(
            material="materials/base.png", focus_material="materials/focus.png"
        )
        screen = Image.new("RGBA", (256, 192))
        skin(self.project, screen, "row", (10, 40, 100, 70), None)
        skin(self.project, screen, "row-selected", (10, 80, 100, 110), None)
        self.assertGreater(screen.getpixel((40, 90))[0], screen.getpixel((40, 50))[0])
        options["focus_material"] = "materials/missing.png"
        skin(self.project, screen, "row-selected", (10, 80, 100, 110), None)
        self.assertEqual(screen.getpixel((40, 90)), screen.getpixel((40, 50)))

    def test_tile_fill_keeps_the_pattern_density_in_a_wide_panel(self):
        source = Image.new("RGBA", (32, 32))
        source.putdata(
            [
                (255, 255, 255, 255) if x % 2 else (0, 0, 0, 255)
                for y in range(32)
                for x in range(32)
            ]
        )
        self.asset("components/panel.png", source)
        options = self.project.data["config"]["components"]
        counts = []
        for mode in ("stretch", "tile"):
            options["fill"] = mode
            screen = Image.new("RGBA", (256, 192))
            skin(self.project, screen, "panel", (10, 40, 210, 80), None)
            row = [screen.getpixel((x, 60)) for x in range(16, 204)]
            counts.append(sum(a != b for a, b in itertools.pairwise(row)))
        self.assertGreater(counts[1], counts[0] * 2)
