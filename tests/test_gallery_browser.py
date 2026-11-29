# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional end-user gallery checks, using only local theme fixtures."""

import functools
import importlib.util
import os
import sys
import threading
import unittest
import zipfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
import test_gallery as fixtures

gallery = fixtures.gallery


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@unittest.skipUnless(
    os.environ.get("GLOAM_STUDIO_BROWSER") and importlib.util.find_spec("playwright"),
    "Set GLOAM_STUDIO_BROWSER to Chromium for real-browser gallery checks",
)
class GalleryJourneys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        cls.fixture = fixtures.GalleryTests("runTest")
        cls.fixture.setUp()
        cls.fixture.data["themes"][0]["author"] = "Zora"
        cls.fixture.data["themes"][0]["description"] = "A quiet Pokédex theme."
        cls.fixture.data["themes"][1]["author"] = "Ada"
        cls.fixture.save_catalog()
        with patch.object(
            gallery,
            "updated",
            side_effect=lambda _, folder: (
                "2026-11-20" if folder.endswith("paper") else "2026-11-19"
            ),
        ):
            cls.output = gallery.build(cls.fixture.root)
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(cls.output))
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(
            executable_path=os.environ["GLOAM_STUDIO_BROWSER"], args=["--no-sandbox"]
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.fixture.doCleanups()

    def setUp(self):
        from playwright.sync_api import expect

        self.expect = expect
        self.context = self.browser.new_context(
            viewport={"width": 1366, "height": 900}, accept_downloads=True
        )
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.addCleanup(self.context.close)

    def tearDown(self):
        self.assertEqual([], self.errors)

    def test_search_sort_reset_and_reload(self):
        p = self.page
        p.goto(self.url)
        self.expect(p.locator("#theme-count")).to_have_text("2 themes")
        p.get_by_role("combobox", name="Sort by").select_option("updated")
        self.expect(p.locator(".theme").first.locator("h2")).to_have_text("Paper & ink")
        p.get_by_role("combobox", name="Sort by").select_option("creator")
        self.expect(p.locator(".theme").first.locator("h2")).to_have_text("Ocean")
        search = p.get_by_role("searchbox", name="Find a theme")
        search.fill("pokedex")
        self.expect(p.locator("#theme-count")).to_have_text("1 theme")
        search.fill("zora")
        search.press("Enter")
        self.expect(p.locator("#theme-count")).to_have_text("1 theme")
        p.reload()
        self.expect(search).to_have_value("zora")
        self.expect(p.locator(".theme:visible")).to_have_count(1)
        search.fill("not-a-theme")
        self.expect(p.locator("#empty")).to_be_visible()
        p.get_by_role("button", name="Clear", exact=True).click()
        self.expect(p.locator(".theme:visible")).to_have_count(2)
        self.expect(search).to_be_focused()

    def test_first_click_after_typing_search_opens_the_theme(self):
        p = self.page
        p.goto(self.url)
        p.get_by_role("searchbox", name="Find a theme").fill("paper")
        self.expect(p.locator(".theme:visible")).to_have_count(1)
        p.get_by_role("link", name="View Paper & ink", exact=True).click()
        self.expect(p.locator(".main-preview img")).to_be_visible()
        self.expect(p.get_by_role("heading", level=1)).to_have_text("Paper & ink")

    def test_preview_can_always_close_and_back_keeps_the_search(self):
        p = self.page
        p.goto(self.url + "?q=paper&sort=updated")
        p.get_by_role("link", name="View Paper & ink", exact=True).click()
        zoom = p.locator(".main-preview a")
        zoom.click()
        dialog = p.get_by_role("dialog", name="Theme preview")
        self.expect(dialog).to_be_visible()
        self.assertGreater(dialog.locator("img").bounding_box()["width"], 256)
        p.keyboard.press("Escape")
        self.expect(dialog).not_to_be_visible()
        self.expect(zoom).to_be_focused()
        zoom.click()
        dialog.get_by_role("button", name="Close preview").click()
        self.expect(dialog).not_to_be_visible()
        zoom.click()
        p.mouse.click(2, 2)
        self.expect(dialog).not_to_be_visible()
        p.get_by_role("link", name="← All themes", exact=True).click()
        self.expect(p.get_by_role("searchbox")).to_have_value("paper")
        self.expect(p.get_by_role("combobox")).to_have_value("updated")
        self.expect(p.locator(".theme:visible")).to_have_count(1)

    def test_zip_download_has_the_theme_and_all_notices(self):
        p = self.page
        p.goto(self.url + "themes/paper/")
        with p.expect_download() as result:
            p.get_by_role("link", name="Download ZIP", exact=False).click()
        download = result.value
        target = self.fixture.root / download.suggested_filename
        download.save_as(target)
        with zipfile.ZipFile(target) as archive:
            self.assertIn("paper/theme.ini", archive.namelist())
            self.assertIn("paper/CREDITS.md", archive.namelist())
            self.assertIn("paper/fonts/OFL.txt", archive.namelist())
            self.assertIn("paper/LICENSES/GPL-3.0.txt", archive.namelist())
            self.assertIn(
                "/themes/paper/theme.ini", archive.read("INSTALL.txt").decode()
            )

    def test_mobile_layout_has_no_horizontal_overflow_or_blocked_preview(self):
        p = self.page
        for width in (320, 390, 768):
            with self.subTest(width=width):
                p.set_viewport_size({"width": width, "height": 812})
                for path in ("", "themes/paper/"):
                    p.goto(self.url + path)
                    if not path:
                        p.locator(".theme-title h2 a").first.evaluate(
                            "el => el.textContent = 'AnExceptionallyLongThemeNameWithoutSpaces'"
                        )
                    self.assertLessEqual(
                        p.evaluate("document.documentElement.scrollWidth"), width
                    )
                p.locator(".main-preview a").click()
                self.expect(p.get_by_role("dialog")).to_be_visible()
                p.get_by_role("button", name="Close preview").click()
                self.expect(p.get_by_role("dialog")).not_to_be_visible()
                p.get_by_role("link", name="← All themes", exact=True).click()
                self.expect(p.get_by_role("heading", level=1)).to_have_text(
                    "Community themes"
                )

    def test_static_pages_and_downloads_work_without_javascript(self):
        context = self.browser.new_context(
            java_script_enabled=False, accept_downloads=True
        )
        self.addCleanup(context.close)
        p = context.new_page()
        p.goto(self.url)
        self.expect(p.locator(".filters")).not_to_be_visible()
        self.expect(p.locator(".theme")).to_have_count(2)
        p.get_by_role("link", name="View Ocean", exact=True).click()
        self.expect(p.get_by_role("heading", level=1)).to_have_text("Ocean")
        with p.expect_download():
            p.get_by_role("link", name="Download ZIP", exact=False).click()
        p.get_by_role("link", name="← All themes", exact=True).click()
        self.expect(p.locator(".theme")).to_have_count(2)


if __name__ == "__main__":
    unittest.main()
