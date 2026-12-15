# SPDX-License-Identifier: GPL-3.0-or-later
"""Static theme pages, safe catalog inputs, ZIP contents and local navigation."""

import hashlib
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_gallery as gallery


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src"):
                self.targets.append(value)


class GalleryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "site").mkdir()
        (self.root / "tools/theme_studio").mkdir(parents=True)
        for name in ("gallery.css", "gallery.js"):
            shutil.copyfile(gallery.ROOT / "site" / name, self.root / "site" / name)
        Image.new("RGBA", (32, 32), "#ccbbff").save(
            self.root / "tools/theme_studio/gloam-icon.png"
        )
        (self.root / "LICENSE").write_text("Project license")
        (self.root / "LICENSES.md").write_text("Collection attribution")
        self.data = {
            "format_version": 1,
            "themes": [
                self.theme("paper", "Paper & ink"),
                self.theme("ocean", "Ocean"),
            ],
        }
        self.save_catalog()

    def theme(self, name, title):
        folder = self.root / "themes" / name
        folder.mkdir(parents=True)
        (folder / "README.md").write_text("Repository guide: ![preview](preview.png)")
        (folder / "theme.ini").write_text("[theme]\nformat=2\n")
        (folder / "CREDITS.md").write_text("Original creator and CC-BY license")
        (folder / "MUSIC-LICENSE.txt").write_text("Music attribution")
        (folder / "fonts").mkdir()
        (folder / "fonts/OFL.txt").write_text("Font license")
        (folder / "icons").mkdir()
        Image.new("RGBA", (32, 32), "#ccaaff").save(folder / "icons/folder.png")
        for image in ("preview.png", "settings-preview.png"):
            Image.new("RGB", (256, 396), "#443355").save(folder / image)
        return {
            "id": name,
            "name": title,
            "path": f"themes/{name}",
            "preview": f"themes/{name}/preview.png",
            "credits": f"themes/{name}/CREDITS.md",
            "author": "A creator",
            "description": "An original theme.",
            "minimum_gloam_version": "1.2.0",
            "configuration_license": "GPL-3.0-or-later",
            "asset_license": "CC-BY-4.0",
        }

    def save_catalog(self):
        (self.root / "catalog.json").write_text(json.dumps(self.data))

    def test_dates_are_optional_without_git(self):
        with patch.object(gallery.subprocess, "run", side_effect=FileNotFoundError):
            self.assertEqual("", gallery.updated(self.root, "themes/paper"))

    def test_all_local_links_resolve_and_every_theme_has_a_detail_page(self):
        output = gallery.build(self.root)
        self.assertEqual(len(list((output / "themes").glob("*/index.html"))), 2)
        for page in output.rglob("*.html"):
            parser = Links()
            parser.feed(page.read_text(encoding="utf-8"))
            self.assertIn(gallery.REPOSITORY + "#make-your-own", parser.targets)
            self.assertIn(gallery.GLOAM + "INSTALL/#sd-setup-for-windows", parser.targets)
            for target in parser.targets:
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                path = (page.parent / unquote(parts.path)).resolve()
                self.assertTrue(path.is_relative_to(output), target)
                self.assertTrue(path.exists(), f"{page}: {target}")
        detail = (output / "themes/paper/index.html").read_text(encoding="utf-8")
        self.assertIn("Paper &amp; ink", detail)
        self.assertIn("/_nds/dsi-frontend/themes/paper/theme.ini", detail)
        self.assertIn("Settings · click to enlarge", detail)
        self.assertIn("Gloam 1.2.0+", detail)

    def test_archive_has_its_exact_folder_source_assets_and_notices(self):
        output = gallery.build(self.root)
        for archive in (output / "downloads").glob("*.zip"):
            with zipfile.ZipFile(archive) as z:
                theme = "paper" if "-paper-" in archive.name else "ocean"
                self.assertIn(f"{theme}/theme.ini", z.namelist())
                self.assertIn(f"{theme}/icons/folder.png", z.namelist())
                self.assertIn(f"{theme}/CREDITS.md", z.namelist())
                self.assertIn(f"{theme}/fonts/OFL.txt", z.namelist())
                self.assertIn(f"{theme}/MUSIC-LICENSE.txt", z.namelist())
                self.assertIn(f"{theme}/LICENSES/GPL-3.0.txt", z.namelist())
                self.assertIn(f"{theme}/LICENSES/collection-notices.md", z.namelist())
                self.assertNotIn(f"{theme}/preview.png", z.namelist())
                self.assertNotIn(f"{theme}/README.md", z.namelist())
                self.assertIn(
                    f"/themes/{theme}/theme.ini", z.read("INSTALL.txt").decode()
                )
                self.assertTrue(
                    all(
                        name == "INSTALL.txt" or name.startswith(theme + "/")
                        for name in z.namelist()
                    )
                )
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            self.assertIn(digest[:12], archive.name)
            self.assertIn(
                f"{digest}  {archive.name}",
                (output / "downloads/SHA256SUMS").read_text(encoding="utf-8"),
            )

    def test_zip_bytes_are_reproducible_and_stale_outputs_are_removed(self):
        output = gallery.build(self.root)
        first = {p.name: p.read_bytes() for p in (output / "downloads").glob("*")}
        (output / "stale.html").write_text("old")
        output = gallery.build(self.root)
        self.assertFalse((output / "stale.html").exists())
        self.assertEqual(
            first, {p.name: p.read_bytes() for p in (output / "downloads").glob("*")}
        )

    def test_bad_catalog_keeps_previous_site_and_rejects_script_metadata(self):
        output = gallery.build(self.root)
        previous = (output / "index.html").read_bytes()
        self.data["themes"][0]["id"] = "../escape"
        self.save_catalog()
        with self.assertRaises(ValueError):
            gallery.build(self.root)
        self.assertEqual(previous, (output / "index.html").read_bytes())
        self.data["themes"][0]["id"] = "paper"
        self.data["themes"][0]["name"] = '"><script>alert(1)</script>'
        self.save_catalog()
        page = (gallery.build(self.root) / "themes/paper/index.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;", page)

    def test_duplicate_ids_missing_credits_and_foreign_preview_paths_fail(self):
        for key, value in [
            ("id", "OCEAN"),
            ("credits", "LICENSE"),
            ("preview", "themes/ocean/preview.png"),
        ]:
            with self.subTest(key=key):
                original = self.data["themes"][0][key]
                self.data["themes"][0][key] = value
                self.save_catalog()
                with self.assertRaises(ValueError):
                    gallery.build(self.root)
                self.data["themes"][0][key] = original

    def test_executables_prompts_and_symlinked_assets_are_rejected(self):
        for name in ("secret.nds", "art-prompt.txt"):
            file = self.root / "themes/paper" / name
            file.write_text("not part of the theme")
            with self.assertRaises(ValueError):
                gallery.build(self.root)
            file.unlink()
        link = self.root / "themes/paper/linked.txt"
        try:
            link.symlink_to(self.root / "LICENSE")
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError):
            gallery.build(self.root)


if __name__ == "__main__":
    unittest.main()
