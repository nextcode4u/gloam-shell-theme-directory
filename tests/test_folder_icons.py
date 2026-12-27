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
