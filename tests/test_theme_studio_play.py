# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the two-screen sandbox without modifying the project."""
import importlib.util
import os
import re
import unittest

from PIL import Image
from test_theme_studio_user_journeys import editor


@unittest.skipUnless(
    os.environ.get("GLOAM_STUDIO_BROWSER") and importlib.util.find_spec("playwright"),
    "Optional Chromium preview checks",
)
class PreviewPlay(unittest.TestCase):
    def test_play(self):
        with editor() as (page, root, expect):
            before = (root / "theme/theme.ini").read_bytes()
            title = page.locator("#play-title")
            screen = page.locator("#preview-viewport")
            page.locator("#play-toggle").click()
            expect(title).to_have_text("Homebrew")
            screen.press("ArrowDown")
            expect(title).to_have_text("Nintendo DS")
            screen.press("Enter")
            expect(title).to_have_text("Favorites")
            screen.press("s")
            expect(title).to_have_text("Theme")
            screen.press("ArrowDown")
            expect(title).to_have_text("Icon size")
            screen.press("Backspace")
            expect(title).to_have_text("Favorites")
            page.locator("#play-back").click()
            expect(title).to_have_text("Nintendo DS")
            page.locator("#preview-view").select_option("grid")
            page.locator("#preview-density").select_option("10x6")
            expect(page.locator("#preview")).to_have_attribute("data-columns", "10")
            screen.press("ArrowDown")
            expect(title).to_have_text("Folder 13")
            for _ in range(6):
                screen.press("ArrowDown")
            expect(title).to_have_text("Folder 60")
            rect = page.locator("#preview").bounding_box()
            page.mouse.click(
                rect["x"] + rect["width"] * 17 / 256,
                rect["y"] + rect["height"] * 255 / 396,
            )
            expect(title).to_have_text("Adventure")
            screen.press("Escape")
            expect(page.locator("#play-controls")).to_be_hidden()
            self.assertEqual(before, (root / "theme/theme.ini").read_bytes())

    def test_custom_folder_and_motion(self):
        with editor() as (page, root, expect):
            page.locator("[data-section=icons]").click()
            name = page.get_by_label("Folder name", exact=True)
            name.fill("Space Traders")
            art = root / "test.png"
            Image.new("RGB", (32, 32), "#de3020").save(art)
            with page.expect_file_chooser() as chosen:
                page.get_by_role("button", name="Import folder icon…").click()
            chosen.value.set_files(str(art))
            page.get_by_role("button", name="Convert and assign").click()
            expect(page.locator("#artboard-name")).to_contain_text("Space Traders.png")
            name.fill("space-traders")
            expect(page.locator("#folder-preview")).to_contain_text("Space Traders.png")
            page.get_by_role("button", name="Try on screens").click()
            expect(page.locator("#play-title")).to_have_text("space-traders")
            page.locator("#play-folder").select_option("Space Traders")
            expect(page.locator("#play-title")).to_have_text("Space Traders")
            page.locator("[data-section=motion]").click()
            source = root / "motion.gif"
            Image.new("RGB", (32, 32), "red").save(
                source,
                save_all=True,
                append_images=[Image.new("RGB", (32, 32), "blue")],
                duration=110,
            )
            with page.expect_file_chooser() as chosen:
                page.get_by_role("button", name="Import header GIF / PNG…").click()
            chosen.value.set_files(str(source))
            accent = page.locator("#play-accent")
            expect(accent).to_have_js_property("naturalWidth", 16)
            page.get_by_label("Selection feedback", exact=True).select_option("pulse")
            expect(page.locator("#play-gleam")).to_have_js_property("hidden", False)
            page.emulate_media(reduced_motion="reduce")
            expect(accent).to_have_attribute("src", re.compile("play=0"))
            page.locator("#reset-preview").click()
            expect(page.locator("#play-controls")).to_be_hidden()

    def test_folder_batch(self):
        with editor() as (page, root, expect):
            page.locator("[data-section=icons]").click()
            files = [root / name for name in ("gba.png", "nds.png")]
            for file in files:
                Image.new("RGB", (32, 32), "green").save(file)
            with page.expect_file_chooser() as chosen:
                page.get_by_role("button", name="Add PNG set…").click()
            chosen.value.set_files([str(file) for file in files])
            panel = page.locator("#inspector-content")
            expect(panel).to_contain_text("2 / 48 assigned")
            page.locator("#undo").click()
            expect(panel).to_contain_text("0 / 48 assigned")
            page.locator("#redo").click()
            expect(panel).to_contain_text("2 / 48 assigned")
            page.get_by_label("Folder name", exact=True).fill("Nintendo DS")
            remove = page.get_by_role("button", name="Remove folder icon")
            expect(remove).to_be_disabled()
            page.get_by_label("Folder name", exact=True).fill("nds")
            page.once("dialog", lambda d: d.accept())
            remove.click()
            expect(panel).to_contain_text("1 / 48 assigned")
            expect(page.locator("#folder-preview")).not_to_contain_text("/nds.png")
