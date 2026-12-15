#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the community gallery and reproducible per-theme ZIPs from the catalog."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://nextcode4u.github.io/gloam-shell-theme-directory/"
REPOSITORY = "https://github.com/nextcode4u/gloam-shell-theme-directory"
GLOAM = "https://nextcode4u.github.io/gloam-shell-ndx/"
ID = re.compile(r"[A-Za-z0-9_-]{1,63}\Z")
VERSION = re.compile(r"\d+\.\d+\.\d+\Z")
ASSET_SUFFIXES = {
    ".png",
    ".wav",
    ".md",
    ".txt",
    ".dsfont",
    ".gfx",
    ".gsp",
    ".ini",
    ".gtm",
    ".json",
}
PREVIEWS = ("preview.png", "home-preview.png", "settings-preview.png")


def escape(value):
    return html.escape(str(value), quote=True)


def inside(root, relative):
    """Reject links and traversal, including symlinked parent directories."""
    if (
        not isinstance(relative, str)
        or "\\" in relative
        or ":" in relative
        or "\0" in relative
    ):
        raise ValueError("Invalid catalog path")
    parts = relative.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError("Catalog paths must stay inside the repository")
    path = root
    for part in parts:
        path /= part
        if path.is_symlink():
            raise ValueError(f"Linked input: {relative}")
    if not path.is_file():
        raise ValueError(f"Missing file: {relative}")
    return path


def updated(root, folder):
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "log", "-1", "--format=%cs", "--", folder],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return ""
    date = result.stdout.strip()
    return (
        date
        if result.returncode == 0 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)
        else ""
    )


def catalog(root):
    data = json.loads(inside(root, "catalog.json").read_text(encoding="utf-8"))
    if data.get("format_version") != 1 or not isinstance(data.get("themes"), list):
        raise ValueError("Unsupported theme catalog")
    entries, ids = [], set()
    for original in data["themes"]:
        item = dict(original)
        name = item.get("id", "")
        if (
            not isinstance(name, str)
            or not ID.fullmatch(name)
            or name.casefold() in ids
        ):
            raise ValueError("Theme IDs must be unique, safe folder names")
        ids.add(name.casefold())
        folder = f"themes/{name}"
        if item.get("path") != folder or item.get("credits") != f"{folder}/CREDITS.md":
            raise ValueError(f"{name}: folder/credit path does not match its ID")
        if item.get("preview") != f"{folder}/preview.png":
            raise ValueError(f"{name}: expected preview.png inside its folder")
        for key in (
            "name",
            "author",
            "description",
            "configuration_license",
            "asset_license",
        ):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"{name}: missing {key}")
        version = item.get("minimum_gloam_version", "")
        if not isinstance(version, str) or not VERSION.fullmatch(version):
            raise ValueError(f"{name}: missing minimum Gloam version")
        inside(root, f"{folder}/theme.ini")
        inside(root, item["credits"])
        item["files"] = []
        item["previews"] = []
        for file in sorted((root / folder).rglob("*")):
            if file.is_symlink():
                raise ValueError(f"{name}: linked theme asset")
            if not file.is_file():
                continue
            relative = file.relative_to(root / folder)
            if any(part.startswith(".") for part in relative.parts):
                continue
            if (
                file.suffix.lower() not in ASSET_SUFFIXES
                or "prompt" in file.name.casefold()
            ):
                raise ValueError(f"{name}: unexpected theme file: {relative}")
            inside(root, file.relative_to(root).as_posix())
            if relative.as_posix() == "README.md":
                # ZIPs use the shared INSTALL.txt; repository README links stay on GitHub.
                continue
            if relative.as_posix() in PREVIEWS:
                with Image.open(file) as image:
                    if image.format != "PNG" or not (
                        1 <= image.width <= 4096 and 1 <= image.height <= 4096
                    ):
                        raise ValueError(f"{name}: invalid preview image")
                    image.verify()
                item["previews"].append(relative.as_posix())
            else:
                item["files"].append(file)
        if "preview.png" not in item["previews"]:
            raise ValueError(f"{name}: missing preview image")
        item["updated"] = updated(root, folder)
        entries.append(item)
    if not entries:
        raise ValueError("The theme catalog is empty")
    return sorted(entries, key=lambda item: item["name"].casefold())


def instructions(item):
    return (
        f"Install {item['name']}\n\n"
        f"Requires Gloam {item['minimum_gloam_version']} or later.\n"
        f"1. Extract this ZIP on your computer.\n"
        f"2. Copy the whole {item['id']} folder into /_nds/dsi-frontend/themes/ on your SD.\n"
        f"   The result should be /_nds/dsi-frontend/themes/{item['id']}/theme.ini\n"
        f"   Keep a copy of any customized theme with the same folder name before replacing it.\n"
        f"3. In Gloam: START > Appearance > Theme. Select {item['name']}, press X to preview,\n"
        f"   then A when ready. B goes back.\n\n"
        f"For matching music: Background music > Theme.\n"
        f"For its startup splash: Startup splash > Theme.\n\n"
        f"Credits and licenses are included inside {item['id']}/.\n"
        f"Gloam and SD Setup: {GLOAM}\n"
        f"Theme source: {REPOSITORY}/tree/main/themes/{item['id']}\n"
    )


def write_zip(root, output, item):
    """Store source assets and notices with fixed timestamps and permissions."""
    files = {
        f"{item['id']}/{file.relative_to(root / item['path']).as_posix()}": file.read_bytes()
        for file in item["files"]
    }
    notices = {
        f"{item['id']}/LICENSES/GPL-3.0.txt": inside(root, "LICENSE").read_bytes(),
        f"{item['id']}/LICENSES/collection-notices.md": inside(
            root, "LICENSES.md"
        ).read_bytes(),
        "INSTALL.txt": instructions(item).encode("utf-8"),
    }
    if {name.casefold() for name in files} & {name.casefold() for name in notices}:
        raise ValueError("Theme conflicts with packaged notices")
    files.update(notices)
    if len({name.casefold() for name in files}) != len(files):
        raise ValueError("ZIP paths must also be unique on case-insensitive systems")
    temporary = output / f"{item['id']}.zip"
    with zipfile.ZipFile(
        temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content, compresslevel=9)
    digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
    item["archive"] = f"gloam-{item['id']}-{digest[:12]}.zip"
    item["sha256"] = digest
    item["size"] = temporary.stat().st_size
    temporary.rename(output / item["archive"])


def size_label(size):
    return (
        f"{size / 1048576:.1f} MB"
        if size >= 1048576
        else f"{max(1, round(size / 1024))} KB"
    )


def document(title, content, prefix="", *, description="", canonical=""):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Gloam themes</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{SITE_URL}{canonical}"><meta name="color-scheme" content="dark">
<link rel="icon" href="{prefix}assets/gloam.png"><link rel="stylesheet" href="{prefix}assets/gallery.css">
<script defer src="{prefix}assets/gallery.js"></script></head>
<body data-root="{prefix}"><a class="skip" href="#content">Skip to content</a>
<header class="site-header"><a class="brand" href="{prefix or "./"}" data-gallery-return><img src="{prefix}assets/gloam.png" width="36" height="36" alt="">GLOAM <span>Community themes</span></a>
<nav aria-label="Main"><a href="{GLOAM}">Gloam &amp; SD Setup ↗</a><a href="{REPOSITORY}#make-your-own">Make a theme ↗</a></nav></header>
<main id="content">{content}</main>
<footer class="site-footer"><span>Made for Nintendo DSi. Theme previews use example content.</span><a href="{REPOSITORY}/blob/main/CONTRIBUTING.md">Contribute a theme ↗</a></footer>
<dialog id="preview-dialog" aria-label="Theme preview"><form method="dialog"><button class="button" autofocus>Close preview <span aria-hidden="true">×</span></button></form><img alt=""></dialog>
</body></html>'''


def card(item):
    id = item["id"]
    date = (
        f'<time datetime="{item["updated"]}">{item["updated"]}</time>'
        if item["updated"]
        else ""
    )
    return f'''<article class="theme" data-name="{escape(item["name"])}" data-author="{escape(item["author"])}" data-description="{escape(item["description"])}" data-updated="{item["updated"]}">
<a class="theme-art" href="themes/{id}/" aria-label="View {escape(item["name"])}"><img src="previews/{id}/preview.png" alt="{escape(item["name"])} on both DSi screens" width="256" height="396" loading="lazy" decoding="async"></a>
<div class="theme-title"><h2><a href="themes/{id}/">{escape(item["name"])}</a></h2><a class="zip-link" href="downloads/{item["archive"]}" download aria-label="Download {escape(item["name"])} ZIP">ZIP ↓</a></div>
<p class="author">{escape(item["author"])}</p><p class="description">{escape(item["description"])}</p>
<div class="theme-meta"><span>Gloam {escape(item["minimum_gloam_version"])}+</span>{date}</div></article>'''


def index_page(items):
    content = f'''<section class="intro"><div><h1>Community themes</h1><p>A different look for your DSi. Preview a theme, then make it yours.</p></div>
<div class="intro-links"><a class="button primary" href="{GLOAM}INSTALL/#sd-setup-for-windows">Install with SD Setup ↗</a><a href="#install">Installing a ZIP ↓</a></div></section>
<section aria-label="Theme collection"><form class="filters" hidden role="search"><label class="search">Find a theme<input type="search" name="q" placeholder="Search names, creators or styles" autocomplete="off"></label>
<label>Sort by<select name="sort"><option value="name">Name A–Z</option><option value="updated">Recently updated</option><option value="creator">Creator</option></select></label><button class="button" type="reset">Clear</button></form>
<p id="theme-count" class="count" role="status">{len(items)} themes</p><div class="theme-grid">{"".join(card(item) for item in items)}</div><p id="empty" hidden>No matching themes. Try another name or clear the search.</p></section>
<section class="install-summary" id="install"><div><p class="eyebrow">FROM A ZIP</p><h2>Copy. Preview. Apply.</h2><p>The SD Setup tool can do this for you, or install a ZIP yourself.</p></div><ol><li>Download and extract a theme ZIP.</li><li>Copy its theme folder into <code>/_nds/dsi-frontend/themes/</code> on your SD.</li><li>Open <strong>START → Appearance → Theme</strong>. Select it, press <strong>X</strong> to preview, then <strong>A</strong> to apply.</li></ol></section>'''
    return document(
        "Community themes",
        content,
        description="Browse Gloam themes for Nintendo DSi. See previews and download individual theme ZIPs.",
    )


def theme_page(item):
    id = item["id"]
    date = (
        f'<div><dt>Updated</dt><dd><time datetime="{item["updated"]}">{item["updated"]}</time></dd></div>'
        if item["updated"]
        else ""
    )
    views = {"home-preview.png": "Home", "settings-preview.png": "Settings"}
    additional = "".join(
        f'''<figure><a data-zoom href="../../previews/{id}/{file}"><img src="../../previews/{id}/{file}" alt="{escape(item["name"])}: {label}" width="256" height="396" loading="lazy"></a><figcaption>{label} · click to enlarge</figcaption></figure>'''
        for file, label in views.items()
        if file in item["previews"]
    )
    content = f'''<a class="back" href="../../" data-gallery-return>← All themes</a>
<section class="theme-detail"><figure class="main-preview"><a data-zoom href="../../previews/{id}/preview.png"><img src="../../previews/{id}/preview.png" alt="{escape(item["name"])} browser on both DSi screens" width="256" height="396" fetchpriority="high"></a><figcaption>Browser · click to enlarge</figcaption></figure>
<div class="theme-info"><p class="eyebrow">COMMUNITY THEME</p><h1>{escape(item["name"])}</h1><p class="byline">By {escape(item["author"])}</p><p class="detail-description">{escape(item["description"])}</p>
<div class="download"><a class="button primary" href="../../downloads/{item["archive"]}" download>Download ZIP <span>↓</span></a><span>{size_label(item["size"])} · Gloam {escape(item["minimum_gloam_version"])}+</span></div>
<p>Prefer guided setup? <a href="{GLOAM}INSTALL/#sd-setup-for-windows">Use the SD Setup tool ↗</a></p>
<dl class="facts">{date}<div><dt>Configuration</dt><dd>{escape(item["configuration_license"])}</dd></div><div><dt>Artwork &amp; audio</dt><dd>{escape(item["asset_license"])}</dd></div></dl>
<a href="{REPOSITORY}/blob/main/{item["credits"]}">Credits &amp; licenses ↗</a> · <a href="{REPOSITORY}/tree/main/{item["path"]}">Theme source ↗</a>
<details class="checksum"><summary>Verify download</summary><p>SHA-256</p><code>{item["sha256"]}</code></details></div></section>
<section class="detail-install"><p class="eyebrow">INSTALL {escape(item["name"].upper())}</p><h2>On your SD, in three steps</h2><ol><li>Download the ZIP and extract it on your computer.</li><li>Copy the whole <code>{id}</code> folder into <code>/_nds/dsi-frontend/themes/</code> on your SD.<p class="path-example">You should have <code>/_nds/dsi-frontend/themes/{id}/theme.ini</code>.</p></li><li>In Gloam, open <strong>START → Appearance → Theme</strong>. Select <strong>{escape(item["name"])}</strong>, press <strong>X</strong> to preview, then <strong>A</strong> when ready. <strong>B</strong> goes back.</li></ol><p>Keep a copy of any customized theme with the same folder name before replacing it.</p><p>For matching audio and its intro, set <strong>Background music → Theme</strong> and <strong>Startup splash → Theme</strong>.</p></section>
{f'<section class="more-previews"><h2>More previews</h2><div>{additional}</div></section>' if additional else ""}
<a class="back bottom-back" href="../../" data-gallery-return>← Back to the collection</a>'''
    return document(
        item["name"],
        content,
        "../../",
        description=item["description"],
        canonical=f"themes/{id}/",
    )


def build(root=ROOT):
    root = Path(root).resolve()
    items = catalog(root)
    for name in (
        "site/gallery.css",
        "site/gallery.js",
        "tools/theme_studio/gloam-icon.png",
        "LICENSE",
        "LICENSES.md",
    ):
        inside(root, name)
    output = root / "build/gallery"
    if (root / "build").is_symlink() or output.is_symlink():
        raise ValueError("Gallery output must not be linked")
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=".gallery-", dir=output.parent
    ) as temporary:
        stage = Path(temporary) / "site"
        (stage / "assets").mkdir(parents=True)
        (stage / "downloads").mkdir()
        for name in ("gallery.css", "gallery.js"):
            shutil.copyfile(root / "site" / name, stage / "assets" / name)
        shutil.copyfile(
            root / "tools/theme_studio/gloam-icon.png", stage / "assets/gloam.png"
        )
        for item in items:
            write_zip(root, stage / "downloads", item)
            preview_dir = stage / "previews" / item["id"]
            preview_dir.mkdir(parents=True)
            for name in item["previews"]:
                shutil.copyfile(root / item["path"] / name, preview_dir / name)
            page = stage / "themes" / item["id"]
            page.mkdir(parents=True)
            (page / "index.html").write_text(theme_page(item), encoding="utf-8")
        (stage / "index.html").write_text(index_page(items), encoding="utf-8")
        (stage / ".nojekyll").touch()
        (stage / "downloads/SHA256SUMS").write_text(
            "".join(f"{item['sha256']}  {item['archive']}\n" for item in items),
            encoding="utf-8",
        )
        if output.exists():
            shutil.rmtree(output)
        stage.rename(output)
    print(f"Built gallery with {len(items)} theme pages and ZIPs in {output}")
    return output


if __name__ == "__main__":
    build()
