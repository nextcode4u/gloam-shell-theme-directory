#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Create installable ZIPs with runtime assets, credits and all font notices."""

from pathlib import Path
import hashlib
import json
import zipfile
from build_collection import ROOT, SPECS, PROFILES
from inspired_assets import SPECS as INSPIRED_SPECS
from pop_culture_assets import SPECS as POP_SPECS
from console_material_assets import SPECS as CONSOLE_SPECS
from lore_assets import SPECS as LORE_SPECS
from fandom_assets import SPECS as FANDOM_SPECS

ALL_THEMES = tuple(
    item["id"] for item in json.loads((ROOT / "catalog.json").read_text())["themes"]
)
INSPIRED_COLLECTION = tuple(INSPIRED_SPECS)

ART_COLLECTION = tuple(SPECS)
STARTER_COLLECTION = ("slate", "folio", "phosphor")


def package(path, ids):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for id in ids:
            p = ROOT / "themes" / id
            for file in sorted(p.rglob("*")):
                if (
                    file.is_file()
                    and not any(
                        part.startswith(".") for part in file.relative_to(p).parts
                    )
                    and file.name
                    not in (
                        "README.md",
                        "preview.png",
                        "settings-preview.png",
                        "home-preview.png",
                    )
                ):
                    assert not file.is_symlink()
                    z.write(
                        file,
                        Path("_nds/dsi-frontend/themes") / id / file.relative_to(p),
                    )
        z.write(ROOT / "LICENSE", "licenses/GPL-3.0.txt")
        z.write(ROOT / "LICENSES.md", "licenses/README.md")


def main():
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    for id in ALL_THEMES:
        package(out / f"{id}.zip", [id])
    package(out / "gloam-art-collection.zip", ART_COLLECTION)
    package(out / "gloam-starter-themes.zip", STARTER_COLLECTION)
    package(out / "gloam-fandom-themes.zip", tuple(FANDOM_SPECS))
    package(out / "gloam-desktop-device-themes.zip", INSPIRED_COLLECTION)
    package(out / "gloam-pop-culture-themes.zip", tuple(POP_SPECS))
    package(out / "gloam-console-material-themes.zip", tuple(CONSOLE_SPECS))
    package(out / "gloam-lore-themes.zip", tuple(LORE_SPECS))
    names = [f"{id}.zip" for id in ALL_THEMES] + [
        "gloam-art-collection.zip",
        "gloam-starter-themes.zip",
        "gloam-desktop-device-themes.zip",
        "gloam-pop-culture-themes.zip",
        "gloam-console-material-themes.zip",
        "gloam-lore-themes.zip",
        "gloam-fandom-themes.zip",
    ]
    (out / "SHA256SUMS").write_text(
        "".join(
            f"{hashlib.sha256((out/n).read_bytes()).hexdigest()}  {n}\n" for n in names
        )
    )
    print(f"Packaged {len(ALL_THEMES)} themes and seven collections in dist/")


if __name__ == "__main__":
    main()
