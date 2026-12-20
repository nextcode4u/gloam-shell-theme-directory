# SPDX-License-Identifier: GPL-3.0-or-later
"""Contributor previews must expose text and valid layout bounds."""

import copy
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from theme_media import image_pixels
from theme_media import png
from theme_preview import render
from theme_project import ThemeProject


class PreviewGeometryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = ThemeProject(self.temp.name)
        self.config = copy.deepcopy(self.project.data["config"])
        self.config["colors"].update(
            background="#000000",
            surface="#202020",
            text="#ffffff",
            muted="#00ffff",
            accent="#ff00ff",
        )

    def apply(self, **layout):
        self.config.setdefault("layout", {}).update(layout)
        self.project.update(config=self.config)

    def test_dense_preview_reuses_art_and_settings_follow_focus(self):
        from unittest.mock import patch
        import theme_preview

        self.apply(view="grid")
        with patch("theme_preview.load_skin", wraps=theme_preview.load_skin) as load:
            render(self.project, density="10x6")
        names = [call.args[1] for call in load.call_args_list]
        self.assertLessEqual(names.count("card"), 2)
        self.assertEqual(names.count("icon-frame"), 1)
        first = render(self.project, sample="settings", selected=0)
        last = render(self.project, sample="settings", selected=4)
        self.assertNotEqual(
            first.crop((0, 26, 256, 168)).tobytes(),
            last.crop((0, 26, 256, 168)).tobytes(),
        )

    def test_grid_zoom_centers_tiles_and_keeps_focus_visible(self):
        from theme_preview import grid_geometry

        self.apply(view="grid", icon_size="large")
        for columns, rows in [(3, 2), (4, 3), (6, 4), (8, 5), (10, 6)]:
            density = f"{columns}x{rows}"
            with self.subTest(density=density):
                geometry = grid_geometry(self.config["layout"], density, True, 12, 0)
                self.assertEqual(geometry[:2], (columns, rows))
                self.assertEqual(geometry[3], rows <= 4)
                image = render(self.project, selected=59, density=density)
                width, height = 244 // columns, 128 // rows
                left = (256 - width * columns) // 2
                x = left + (59 % columns) * width
                y = 204 + 41 + (rows - 1) * height
                self.assertEqual(image.getpixel((x, y)), (255, 0, 255))
                self.assertNotEqual(image.getpixel((x + width - 1, y)), (255, 0, 255))
        self.assertFalse(grid_geometry({}, "6x4", True, 16, 2)[3])

    def test_focus_changes_both_screens_and_shelf_stays_centered(self):
        self.apply()
        for view in ("classic", "extended", "list", "shelf", "grid"):
            a = render(self.project, view=view, selected=0)
            b = render(self.project, view=view, selected=5)
            for y in (0, 204):
                box = (0, y, 256, y + 192)
                self.assertNotEqual(a.crop(box).tobytes(), b.crop(box).tobytes())
            if view == "shelf":
                self.assertEqual(b.getpixel((97, 204 + 143)), (255, 0, 255))

    def test_smallest_valid_scene_cover_can_be_previewed(self):
        self.apply(
            top_layout="scene",
            scene_cover_x="18",
            scene_cover_y="34",
            scene_cover_width="8",
            scene_cover_height="8",
        )
        self.assertEqual(render(self.project).size, (256, 396))

    def test_scene_icon_frame_is_square_and_centered_in_a_portrait_cover_box(self):
        self.apply(
            top_layout="scene",
            scene_cover_x="18",
            scene_cover_y="34",
            scene_cover_width="48",
            scene_cover_height="72",
        )
        image = render(self.project)
        self.assertEqual(image.getpixel((20, 40))[:3], (0, 0, 0))
        self.assertEqual(image.getpixel((17, 45))[:3], (32, 32, 32))

    def test_poster_has_the_details_and_frame_contributors_need_to_check(self):
        for style in ("labels", "icons"):
            with self.subTest(style=style):
                self.apply(top_layout="poster", tab_style=style)
                image = render(self.project)
                self.assertEqual(image.getpixel((11, 49))[:3], (32, 32, 32))
                for box in (
                    (130, 53, 244, 66),
                    (130, 105, 244, 118),
                    (130, 131, 244, 144),
                ):
                    colors = image_pixels(image.crop(box).convert("RGB"))
                    self.assertTrue(
                        any(
                            (r > 80 and b > 80 and g < 40)
                            or (g > 80 and b > 80 and r < 40)
                            for r, g, b in colors
                        ),
                        box,
                    )

    def test_custom_heading_face_changes_the_header_preview(self):
        self.apply(top_layout="poster")
        before = render(self.project)
        self.project.write_asset(
            "fonts/heading.dsfont",
            (ROOT / "themes/happy-hotel/fonts/heading.dsfont").read_bytes(),
        )
        self.config.setdefault("fonts", {})["heading"] = "fonts/heading.dsfont"
        self.project.update(config=self.config)
        after = render(self.project)
        for offset in (0, 204):
            box = (10, offset + 3, 140, offset + 23)
            self.assertNotEqual(before.crop(box).tobytes(), after.crop(box).tobytes())

    def test_sidebars_show_the_native_card_extent_and_storage_metadata(self):
        for name, offset in (("sidebar", 0), ("sidebar_left", 78)):
            with self.subTest(layout=name):
                self.apply(top_layout=name)
                image = render(self.project)
                self.assertEqual(image.getpixel((offset + 110, 150))[:3], (32, 32, 32))
                colors = image_pixels(
                    image.crop((offset + 119, 115, offset + 168, 146)).convert("RGB")
                )
                self.assertTrue(any(g > 80 and b > 80 and r < 40 for r, g, b in colors))

    def test_chrome_reaches_the_native_header_and_footer_edges(self):
        self.project.write_asset(
            "components/header.png", png(Image.new("RGB", (32, 32), "red"))
        )
        self.project.write_asset(
            "components/footer.png", png(Image.new("RGB", (32, 32), "lime"))
        )
        self.config.setdefault("components", {})["directory"] = "components"
        self.apply(top_layout="poster", chrome="full")
        image = render(self.project)
        for offset in (0, 204):
            self.assertEqual(image.getpixel((5, offset + 3))[:3], (255, 0, 0))
            self.assertEqual(image.getpixel((5, offset + 191))[:3], (0, 255, 0))
