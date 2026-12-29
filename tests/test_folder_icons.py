"""Exercise custom folder artwork through Studio and the runtime ZIP."""

import io
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from theme_project import ThemeProject
from theme_preview import folder_art, render
from theme_validate import check, folder_sprites


def png(size=32, color="blue"):
    data = io.BytesIO()
    Image.new("RGBA", (size, size), color).save(data, "PNG")
    return data.getvalue()


class FolderIconTests(unittest.TestCase):
    def test_console_artwork_matches_pack_palettes(self):
        from console_folder_icons import PACKS, SLOTS, build_folders
        import shutil

        root = Path(__file__).resolve().parents[1] / "themes"
        for pack in PACKS:
            with self.subTest(pack=pack), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                shutil.copy(root / pack / "theme.ini", folder)
                build_folders(pack, folder)
                for slot in SLOTS:
                    file = Path("icons/folders") / (slot + ".png")
                    with Image.open(folder / file) as generated, Image.open(
                        root / pack / file
                    ) as published:
                        self.assertEqual(published.size, (32, 32))
                        self.assertEqual(
                            generated.tobytes(), published.convert("RGBA").tobytes()
                        )

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = ThemeProject(Path(temp.name))
        self.p.update(metadata=dict(author="Author", license="Own assets"))
        self.p.write_asset(
            "symbols/folders/nds.png",
            png(),
            binding=dict(section="icons", key="directory", value="symbols"),
        )

    def test_assignment_preview_export_and_install(self):
        p = self.p
        p.write_asset("symbols/folders/Space-Traders.PNG", png(color="green"))
        p.write_asset("symbols/folder.png", png(color="red"))
        preview = folder_art(p)
        self.assertEqual(preview("Nintendo DS", 32).getpixel((0, 0)), (0, 0, 255, 255))
        self.assertEqual(
            preview("space_traders", 16).getpixel((0, 0)), (0, 128, 0, 255)
        )
        self.assertEqual(preview("Other", 32).getpixel((0, 0)), (255, 0, 0, 255))
        for style in ("classic", "grid", "shelf"):
            render(p, view=style, selected=2)
        with zipfile.ZipFile(p.export()) as z:
            for name in ("nds.png", "Space-Traders.PNG"):
                self.assertIn(
                    "_nds/dsi-frontend/themes/my-theme/symbols/folders/" + name,
                    z.namelist(),
                )
        card = p.root / "sd"
        card.mkdir()
        (card / "BOOT.NDS").write_bytes(b"test")
        self.assertEqual(
            (p.install(card) / "symbols/folders/nds.png").read_bytes(), png()
        )

    def test_duplicates_and_invalid_dimensions(self):
        p = self.p
        p.write_asset("symbols/folders/Bad.png", png(33))
        self.assertFalse(check(p.theme, p.data["config"])["valid"])
        p.write_asset("symbols/folders/n-d-s.png", png())
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            folder_sprites(p.theme, "symbols")

    def test_folder_only_pack(self):
        with zipfile.ZipFile(self.p.export()) as z:
            self.assertTrue(any(f.endswith("folders/nds.png") for f in z.namelist()))

    def test_folder_set_undo_alias_priority_and_export(self):
        p = self.p
        p.add_folder_icons(
            [("Nintendo DS.png", png(color="green")), ("任天堂.PNG", png())]
        )
        self.assertEqual(
            folder_art(p)("nintendo-ds", 32).getpixel((0, 0)), (0, 128, 0, 255)
        )
        p.undo()
        self.assertEqual(list(folder_sprites(p.theme, "symbols")), ["nds"])
        self.assertEqual(
            folder_art(p)("Nintendo DS", 32).getpixel((0, 0)), (0, 0, 255, 255)
        )
        p.undo(redo=True)
        with zipfile.ZipFile(p.export()) as z:
            self.assertTrue(
                any(f.endswith("/symbols/folders/任天堂.PNG") for f in z.namelist())
            )

    def test_batch_rejects_all_before_writing(self):
        p = self.p
        for name, data in [
            ("n-D.s.png", png()),
            ("bad.png", png(33)),
            ("x.png", b"no"),
            ("../bad.png", png()),
            ("a" * 64 + ".png", png()),
            ("folder.png", png()),
            ("bad.png", bytes(65537)),
        ]:
            with self.assertRaises(ValueError):
                p.add_folder_icons([("folder.png", png()), (name, data)])
            self.assertEqual(list(folder_sprites(p.theme, "symbols")), ["nds"])
        p.add_folder_icons([(str(i) + ".png", png()) for i in range(47)])
        with self.assertRaisesRegex(ValueError, "48"):
            p.add_folder_icons([("last.png", png())])
        self.assertEqual(len(folder_sprites(p.theme, "symbols")), 48)

    def test_live_renderer(self):
        for style in ("list", "index", "classic", "extended", "shelf", "grid"):
            for density in (
                ["3x2", "4x3", "6x4", "8x5", "10x6"] if style == "grid" else [""]
            ):
                info = {}
                pixels = render(
                    self.p,
                    view=style,
                    density=density,
                    folder="Nintendo DS",
                    selected=0,
                    targets=info,
                )
                self.assertEqual(info["title"], "Nintendo DS")
                self.assertEqual(
                    info["columns"], int(density.split("x")[0]) if density else 1
                )
                self.assertTrue(any(cell[0] == 0 for cell in info["cells"]))
                if style in ("classic", "extended", "grid", "shelf"):
                    self.assertIn(
                        (0, 0, 255), set(pixels.crop((0, 204, 256, 396)).getdata())
                    )
                self.assertIn((0, 0, 255), set(pixels.crop((0, 0, 256, 192)).getdata()))
                for i, x, y, r, b in info["cells"]:
                    self.assertTrue(
                        0 <= x < r <= 256 and 0 <= y < b <= 192 and i <= info["limit"]
                    )
