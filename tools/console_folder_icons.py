# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw original 32-pixel console emblems for the bundled theme collection."""
from configparser import ConfigParser
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

PACKS = (
    "aerial",
    "aero-glass",
    "aperture-chamber",
    "beyond-the-walls",
    "bikini-bottom",
    "bounty-terminal",
    "buuf",
    "celestial-brush",
    "channel-board",
    "classic-ds",
    "crystal-temple",
    "cube-indigo",
    "danielle-plaid",
    "death-city",
    "deep-sea-observatory",
    "deoxys-signal",
    "desktop-98",
    "digital-circus",
    "dragon-radar",
    "dreamcast-spiral",
    "egadd-lab",
    "evening-post",
    "fallen-human",
    "folio",
    "forest-journal",
    "four-nations",
    "grand-line-charts",
    "great-sea",
    "green-hill",
    "half-blood",
    "happy-hotel",
    "harbor-39",
    "heart-tide",
    "hidden-leaf",
    "homebrew-water",
    "ink-exchange",
    "koi",
    "land-of-ooo",
    "luna",
    "maple-moon",
    "mega-drive",
    "midnight-calling",
    "midnight-channel",
    "midnight-wave",
    "mockingjay",
    "moonlight-letters",
    "morrow",
    "nerv-interface",
    "night-shift",
    "overworld",
    "phosphor",
    "pokedex",
    "portal-terminal",
    "rainy-night-stop",
    "relay-bay",
    "royal-cosmos",
    "saturn-orbit",
    "slate",
    "stained-glass",
    "state-alchemist",
    "synthwave",
    "teto-cafe",
    "tidal",
    "time-vortex",
    "vesper",
    "y2k-bubble",
)
SLOTS = (
    "gba",
    "nds",
    "snes",
    "nes",
    "genesis",
    "gb",
    "gbc",
    "dsiware",
    "homebrew",
    "gg",
    "sms",
    "neogeo",
)


def palette(folder):
    config = ConfigParser(interpolation=None)
    config.read(folder / "theme.ini", encoding="utf-8-sig")
    colors = config["colors"]
    accent, surface, line = [
        ImageColor.getrgb(colors[key]) for key in ("accent", "surface", "line")
    ]

    def mix(a, b, weight):
        return tuple(round(u * (1 - weight) + v * weight) for u, v in zip(a, b))

    # Keep dark outlines and highlights legible on both light and dark surfaces.
    black, white = (8, 10, 20), (255, 255, 250)
    edge = mix(surface, black, 0.85)
    base = mix(mix(line, accent, 0.55), white, 0.26)
    return (
        edge,
        mix(base, edge, 0.42),
        base,
        mix(base, white, 0.73),
        white,
        mix(accent, edge, 0.74),
        accent,
    )


def emblem(pack, slot, colors=None):
    cube = pack == "cube-indigo"
    image = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(image)
    edge, shade, base, rim, white, dark, accent = (
        ("#150e35", "#543c91", "#9377d5", "#beaffc", "#fffceb", "#4e3886", "#ffc44a")
        if cube
        else (
            "#124771",
            "#70b4dd",
            "#dcf3ff",
            "#ffffff",
            "#ffffff",
            "#196792",
            "#00cefa",
        )
    )
    if colors:
        edge, shade, base, rim, white, dark, accent = colors
    cyan, red, green = "#55e5fb", "#fa5876", "#42d3a0"

    def shell(box, radius, fill=base):
        x, y, r, b = box
        d.rounded_rectangle((x, y + 2, r, b + 2), radius, edge)
        d.rounded_rectangle((x, y + 1, r, b + 1), radius, shade, edge)
        d.rounded_rectangle(box, radius, fill, edge)
        d.line((x + radius, y + 1, r - radius, y + 1), rim)
        d.line((x + radius, b - 1, r - radius, b - 1), shade)
        d.point((x + radius, y + 1), white)

    def pad(x, y):
        d.rectangle((x - 2, y - 1, x + 2, y + 1), edge)
        d.rectangle((x - 1, y - 2, x + 1, y + 2), edge)
        d.line((x - 2, y, x + 2, y), dark)
        d.line((x, y - 2, x, y + 2), dark)
        d.point((x, y - 1), rim)

    def key(x, y, color):
        d.ellipse((x - 1, y - 1, x + 1, y + 1), edge)
        d.point((x, y), color)

    def lcd(x, y, w, h, color):
        d.rounded_rectangle((x - 1, y - 1, x + w, y + h), 1, edge)
        d.rectangle((x, y, x + w - 1, y + h - 1), dark)
        d.rectangle((x, y, x + w - 1, y + h // 2), color)
        d.polygon(
            [
                (x, y + h - 1),
                (x + w // 3, y + h // 2),
                (x + w // 2, y + h - 2),
                (x + w - 1, y + 2),
                (x + w - 1, y + h - 1),
            ],
            shade,
        )
        d.point((x + 1, y + 1), white)
        d.line((x, y, x + min(w - 1, 3), y), rim)

    if slot in ("gba", "gg"):
        hand = slot == "gba"
        if hand:
            d.rounded_rectangle((7, 6, 24, 22), 5, base, edge)
            d.rounded_rectangle((3, 8, 28, 11), 2, rim, edge)
        shell(
            (1, 9 if hand else 6, 30, 22 if hand else 24),
            5 if hand else 3,
            base if hand else shade,
        )
        lcd(10, 11 if hand else 9, 12, 9 if hand else 12, cyan if hand else accent)
        pad(5, 15)
        key(25, 16, red)
        key(28, 14, accent)
        if not hand:
            d.point((6, 9), red)
            d.line((23, 9, 25, 9), cyan)
            d.line((26, 9, 27, 9), red)
        else:
            d.line((14, 21, 17, 21), white)
    elif slot in ("nds", "dsiware"):
        dsi = slot == "dsiware"
        shell((5, 2, 26, 13), 3, dark if dsi else base)
        lcd(10, 5, 12, 7, accent if dsi else cyan)
        for x in (7, 24):
            d.line((x, 7, x, 9), shade)
        if dsi:
            key(16, 3, cyan)
        shell((2, 14, 29, 27), 3, base)
        lcd(10, 17, 12, 8, cyan if dsi else green)
        pad(6, 20)
        for x, y, c in (
            (24, 20, green),
            (28, 20, red),
            (26, 18, accent),
            (26, 22, cyan),
        ):
            key(x, y, c)
        d.line((9, 14, 22, 14), rim)
        d.point((28, 25), green)
    elif slot in ("gb", "gbc"):
        color = slot == "gbc"
        shell((7, 2, 24, 27), 3, "#16cdb2" if color else (rim if cube else "#a1d5ec"))
        lcd(10, 6, 12, 9, cyan if color else "#b5d563")
        pad(11, 20)
        key(19, 21, red)
        key(22, 19, red)
        for x in (14, 17):
            d.line((x, 24, x + 1, 24), dark)
        for x in (20, 22):
            d.line((x, 24, x + 1, 25), shade)
        d.point((8, 9), red)
    elif slot in ("snes", "genesis", "neogeo"):
        if slot == "neogeo":
            shell((1, 9, 30, 23), 3, dark)
            d.line((7, 12, 7, 19), white, 2)
            d.ellipse((4, 5, 10, 12), red, edge)
            d.line((6, 7, 7, 7), white)
            d.ellipse((4, 17, 10, 20), shade, edge)
            for i, c in enumerate((red, accent, green, cyan)):
                x = 14 + 4 * i
                y = (17, 15, 14, 15)[i]
                d.ellipse((x - 1, y - 1, x + 2, y + 2), c, edge)
        else:
            sega = slot == "genesis"
            body = shade if sega else base
            for x in (1, 17):
                d.ellipse((x, 9, x + 13, 23), edge)
            shell((1, 8, 30, 22), 7, body)
            d.ellipse((3, 10, 13, 20), shade)
            d.ellipse((4, 11, 12, 19), base)
            pad(8, 15)
            if sega:
                d.polygon(
                    [(11, 21), (20, 21), (26, 24), (17, 23), (13, 23), (5, 25)], edge
                )
                d.line((14, 12, 17, 12), red)
                for i, c in enumerate((cyan, accent, red)):
                    key(20 + 4 * i, 17 - 2 * i, c)
            else:
                for i in (13, 16):
                    d.line((i, 17, i + 2, 15), edge)
                for x, y, c in (
                    (23, 11, cyan),
                    (23, 19, accent),
                    (19, 15, green),
                    (27, 15, red),
                ):
                    d.ellipse((x - 2, y - 2, x + 2, y + 2), c, edge)
    elif slot in ("nes", "sms"):
        shell((1, 8, 30, 22), 2)
        d.rectangle((3, 11, 28, 19), dark)
        d.rectangle((4, 12, 10, 18), shade if slot == "sms" else base)
        pad(7, 15)
        for x in (20, 25):
            if slot == "nes":
                d.ellipse((x, 14, x + 3, 17), red, edge)
            else:
                d.rounded_rectangle((x, 13, x + 3, 18), 1, cyan, edge)
        for y in (12, 14, 18):
            d.line((12, y, 17, y), shade)
        d.line((12, 16, 14, 16), white)
        d.point((17, 16), white)
    elif slot == "homebrew":
        d.polygon(
            [
                (12, 5),
                (12, 13),
                (4, 24),
                (6, 27),
                (26, 27),
                (28, 24),
                (20, 13),
                (20, 5),
            ],
            rim,
            edge,
        )
        d.rectangle((10, 4, 22, 7), base, edge)
        d.polygon(
            [(10, 18), (16, 19), (21, 17), (26, 24), (24, 25), (7, 25), (6, 24)], shade
        )
        d.polygon(
            [(10, 17), (16, 18), (21, 16), (25, 23), (7, 23)],
            cyan if cube else "#1283cf",
        )
        d.line((10, 20, 8, 23), white)
        for x, y in [(14, 15), (17, 20), (22, 9), (9, 10)]:
            d.ellipse((x - 1, y - 1, x + 1, y + 1), accent, edge)
    return image


def build_folders(theme, folder):
    if theme not in PACKS:
        return
    target = folder / "icons" / "folders"
    target.mkdir(exist_ok=True, parents=True)
    colors = None if theme in ("cube-indigo", "channel-board") else palette(folder)
    for slot in SLOTS:
        emblem(theme, slot, colors).save(target / (slot + ".png"), optimize=True)


if __name__ == "__main__":
    for pack in PACKS:
        build_folders(pack, Path(__file__).resolve().parents[1] / "themes" / pack)
