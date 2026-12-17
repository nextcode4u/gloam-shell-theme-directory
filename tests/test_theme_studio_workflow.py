# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-panel behavior that affects the output a creator can publish."""

import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from PIL import Image
from test_theme_studio_user_journeys import editor, draw
from theme_builder import Studio
from theme_media import generate_set, atlas_import, png
from theme_project import ThemeProject, atomic_write
from theme_preview import native


class AuthoringTests(unittest.TestCase):
    def test_native_uses_theme_view_and_icon_size_on_the_synthetic_card(self):
        def capture(args, **kwargs):
            settings = Path(args[1], "_nds/dsi-frontend/state.ini").read_text()
            self.assertIn("browser_style=3\n", settings)
            self.assertIn("icon_size=2\n", settings)
            for screen in ("top", "bottom"):
                Image.new("RGB", (256, 192)).save(args[2] + "-" + screen + ".ppm")
            return mock.Mock(returncode=0)

        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            project.data["config"]["layout"].update(view="grid", icon_size="medium")
            with mock.patch("theme_preview.subprocess.run", side_effect=capture):
                native(project, __file__)

    def test_saving_unchanged_details_does_not_consume_undo(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            project.update(id="night-tide")
            project.update(id="night-tide")
            project.update()
            self.assertEqual(len(project.undo_stack), 1)

    def test_batch_write_error_restores_png_layers_metadata_and_history(self):
        with tempfile.TemporaryDirectory() as folder:
            studio = Studio(folder)
            project = studio.project
            image = png(Image.new("RGBA", (32, 32), "navy"))
            first = "icons/file.png"
            second = "icons/folder.png"
            project.write_asset(first, image, artboard=b"original layers")
            project.write_asset(second, image, artboard=b"more layers")
            project.write_asset("icons/game.png", image)
            project.undo()
            history = (list(project.undo_stack), list(project.redo_stack))
            before = project.file.read_bytes()

            def fail_second(path, data):
                if path == project.theme / second:
                    raise OSError("second slot failed")
                atomic_write(path, data)

            atlas = png(Image.new("RGB", (64, 32), "orange"))
            actions = [
                lambda: generate_set(project, "icons", {"replace": True}),
                lambda: atlas_import(project, atlas, "icons", 2, 1),
                lambda: studio.action(
                    "copy", {"source": "icons/source.png", "targets": [first, second]}
                ),
            ]
            (project.theme / "icons/source.png").write_bytes(atlas)
            for action in actions:
                with mock.patch("theme_project.atomic_write", side_effect=fail_second):
                    with self.assertRaisesRegex(OSError, "second slot"):
                        action()
                self.assertEqual((project.theme / first).read_bytes(), image)
                self.assertEqual(
                    project.artboard_path(first).read_bytes(), b"original layers"
                )
                self.assertEqual(
                    project.artboard_path(second).read_bytes(), b"more layers"
                )
                self.assertEqual(history, (project.undo_stack, project.redo_stack))
                self.assertEqual(before, project.file.read_bytes())
                self.assertEqual(project.data, ThemeProject(folder).data)

    def test_layer_save_failure_keeps_previous_flattened_image(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            path = "icons/folder.png"
            project.write_asset(path, b"blue", artboard=b"layers")

            def fail_board(target, data):
                if target == project.artboard_path(path):
                    raise OSError("artboard failed")
                atomic_write(target, data)

            with mock.patch("theme_project.atomic_write", side_effect=fail_board):
                with self.assertRaisesRegex(OSError, "artboard failed"):
                    project.write_asset(path, b"orange", artboard=b"new layers")
            self.assertEqual((project.theme / path).read_bytes(), b"blue")
            self.assertEqual(project.artboard_path(path).read_bytes(), b"layers")

    def test_filling_a_complete_set_does_not_add_an_empty_undo(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            self.assertEqual(generate_set(project, "icons", {}), 29)
            self.assertEqual(generate_set(project, "icons", {}), 0)
            self.assertEqual(len(project.undo_stack), 1)

    def test_failed_save_restores_both_files_and_history(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            project.update(id="first")
            project.undo()
            before = project.file.read_bytes()
            ini = project.theme / "theme.ini"
            old_ini = ini.read_bytes()

            def fail_metadata(path, data):
                if path == project.file:
                    raise OSError("disk full")
                atomic_write(path, data)

            with mock.patch("theme_project.atomic_write", side_effect=fail_metadata):
                with self.assertRaisesRegex(OSError, "disk full"):
                    project.update(
                        raw=old_ini.decode().replace("Untitled theme", "Other")
                    )
            self.assertEqual(old_ini, ini.read_bytes())
            self.assertEqual(before, project.file.read_bytes())
            self.assertEqual(project.data, ThemeProject(folder).data)
            project.undo(True)
            self.assertEqual(project.data["id"], "first")

    def test_oversized_utf8_metadata_does_not_break_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            with self.assertRaisesRegex(ValueError, "256 KiB"):
                project.update(
                    metadata={"credits": "🌙" * 32768, "description": "🌙" * 32768}
                )
            self.assertEqual(project.data, ThemeProject(folder).data)
            self.assertFalse(project.undo_stack)

    def test_missing_author_cannot_write_a_prepared_bundle(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            project.update(metadata={"author": "  ", "license": "Private"})
            self.assertEqual(project.state()["missing_details"], ["Author"])
            with mock.patch.object(project, "prepare") as prepare:
                with self.assertRaises(ValueError):
                    project.export()
                prepare.assert_not_called()

    def test_splash_window_must_stay_with_its_project(self):
        with tempfile.TemporaryDirectory() as folder:
            studio = Studio(folder)
            other = Path(folder) / "other"
            studio.splash_process = mock.Mock()
            studio.splash_process.poll.return_value = None
            with self.assertRaisesRegex(ValueError, "splash designer"):
                studio.action("workspace", {"path": str(other), "create": True})
            self.assertFalse(other.exists())
            studio.splash_process.poll.return_value = 0
            studio.action("workspace", {"path": str(other), "create": True})
            self.assertEqual(studio.project.root, other.resolve())

    def test_late_destination_is_kept(self):
        with tempfile.TemporaryDirectory() as folder:
            project = ThemeProject(folder)
            project.update(metadata={"author": "Tester", "license": "Private"})
            card = Path(folder) / "card"
            card.mkdir()
            target = card / "_nds/dsi-frontend/themes/my-theme"
            export = project.export

            def competing_export():
                archive = export()
                target.mkdir(parents=True)
                (target / "personal.txt").write_text("keep")
                return archive

            with mock.patch.object(project, "export", side_effect=competing_export):
                with self.assertRaisesRegex(ValueError, "appeared"):
                    project.install(card)
            self.assertEqual((target / "personal.txt").read_text(), "keep")
            self.assertEqual(list(target.parent.iterdir()), [target])


@unittest.skipUnless(
    os.environ.get("GLOAM_STUDIO_BROWSER") and importlib.util.find_spec("playwright"),
    "Requires Chromium and Playwright",
)
class StudioBrowserTests(unittest.TestCase):
    def test_check_validates_the_draft_and_explains_export_requirements(self):
        with editor() as (page, root, expect):
            page.locator("[data-section=manifest]").click()
            raw = page.locator("textarea.raw")
            raw.fill(raw.input_value().replace("Untitled theme", "New name"))
            page.locator("#validate").click()
            expect(page.locator("#project-name")).to_have_text("New name")
            expect(page.locator("#inspector-content")).to_contain_text("Author")
            page.get_by_role("button", name="Complete project details").click()
            expect(page.get_by_label("Author", exact=True)).to_be_focused()
            self.assertFalse((root / "exports/my-theme.zip").exists())

    def test_discarded_pixels_cannot_return_through_the_canvas_or_undo(self):
        with editor() as (page, root, expect):
            page.locator("[data-section=icons]").click()
            page.locator('.slot[title="icons/folder.png"]').click()
            expect(page.locator("#paint")).to_be_visible()
            original = page.locator("#paint").evaluate("c => c.toDataURL()")
            draw(page)
            page.locator("[data-stage=preview]").click()
            page.get_by_role("button", name="Discard changes").click()
            page.locator("[data-stage=canvas]").click()
            expect(page.locator("#paint-undo")).to_be_disabled()
            expect(page.locator("#layer-list .layer")).to_have_count(1)
            self.assertEqual(
                page.locator("#paint").evaluate("c => c.toDataURL()"), original
            )
            self.assertFalse((root / "theme/icons/folder.png").exists())

    def test_preview_reset_and_reload_clear_overrides_without_editing_theme(self):
        with editor() as (page, root, expect):
            before = (root / "theme-project.json").read_bytes()
            for action in ("#reset-preview", "#reload-project"):
                page.locator("#preview-view").select_option("grid")
                page.locator("#preview-density").select_option("10x6")
                page.locator("#selected").fill("59")
                page.locator("#guides").check()
                page.locator(action).click(timeout=2500)
                expect(page.locator("#preview-view")).to_have_value("")
                expect(page.locator("#preview-density")).to_have_value("")
                expect(page.locator("#guides")).not_to_be_checked()
                expect(page.locator("#selected")).to_have_value("1")
            self.assertEqual((root / "theme-project.json").read_bytes(), before)

    def test_bad_folder_id_cannot_export_under_the_previous_name(self):
        with editor() as (page, root, expect):
            page.get_by_label("Author", exact=True).fill("Example")
            page.get_by_label("Asset terms", exact=True).fill("Private")
            page.get_by_role("button", name="Save project details").click()
            expect(page.locator("#save-state")).to_have_text("Saved locally")
            folder = page.get_by_label("Folder ID", exact=True)
            folder.fill("Night Tide")
            page.locator("#export").click()
            expect(page.locator("#activity")).to_contain_text("Invalid Folder ID")
            expect(folder).to_have_value("Night Tide")
            self.assertFalse((root / "exports/my-theme.zip").exists())
            folder.press("Escape")
            expect(folder).to_have_value("my-theme")
            folder.fill("Night_Tide-1")
            with page.expect_download() as download:
                page.locator("#export").click()
            self.assertEqual(download.value.suggested_filename, "Night_Tide-1.zip")

    def test_compact_navigation_and_preview_instructions(self):
        with editor() as (page, root, expect):
            for width in (1024, 768, 390, 320):
                page.set_viewport_size({"width": width, "height": 720})
                page.locator("[data-section=layout]").click()
                expect(page.locator("#save-state")).to_be_visible()
                if width <= 850:
                    expect(page.locator("#jump-stage")).to_be_in_viewport()
                    page.locator("#jump-stage").click()
                    expect(page.locator("#preview")).to_be_in_viewport()
                expect(page.locator("#preview-pan-hint")).to_contain_text("Drag to pan")
                self.assertTrue(
                    page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                    width,
                )

    def test_check_saves_uncommitted_drawing_and_links_to_required_fields(self):
        with editor() as (page, root, expect):
            page.locator("[data-section=icons]").click()
            page.locator('.slot[title="icons/folder.png"]').click()
            draw(page)
            page.locator("#validate").click()
            expect(page.locator("#section-title")).to_have_text("Check & export")
            self.assertTrue((root / "theme/icons/folder.png").is_file())
            expect(page.locator("#artboard-name")).not_to_contain_text("unsaved")
            page.get_by_role("button", name="Complete project details").click()
            page.get_by_label("Author", exact=True).fill("Example")
            page.locator("#export").click()
            expect(page.locator("#activity")).to_contain_text("Asset terms")
            page.get_by_role("button", name="Complete project details").click()
            expect(page.get_by_label("Asset terms", exact=True)).to_be_focused()
