#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable original vector scenes and named-object icon masters.

ImageMagick is used only to export retained production PNGs. Runtime packs do
not parse SVG. Two generated panorama masters are retained independently.
"""
import argparse
import html
import math
import subprocess
from pathlib import Path
from lore_assets import ROOT, SPECS, palette


def path(d, fill, stroke=None, width=2):
    return (
        f'<path d="{d}" fill="{fill}"'
        + (
            f' stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"'
            if stroke
            else ""
        )
        + "/>"
    )


def rect(x, y, w, h, fill, radius=0, stroke=None):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"'
        + (f' stroke="{stroke}" stroke-width="2"' if stroke else "")
        + "/>"
    )


def circle(x, y, r, fill, stroke=None):
    return (
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"'
        + (f' stroke="{stroke}" stroke-width="2"' if stroke else "")
        + "/>"
    )


def star(x, y, r, fill):
    points = [
        (
            x + math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * 0.43),
            y - math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * 0.43),
        )
        for i in range(10)
    ]
    return (
        '<polygon points="'
        + " ".join(f"{a:.1f},{b:.1f}" for a, b in points)
        + f'" fill="{fill}"/>'
    )


def group(body, x=0, y=0, scale=1):
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'


def svg(body, w, h, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*4}" height="{h*4}" viewBox="0 0 {w} {h}"><title>{html.escape(title)}</title><desc>Original editable fan-art interpretation; underlying franchise rights remain reserved.</desc>{body}</svg>\n'


def prop(theme, kind):
    c = palette(theme)
    ink = c["text"]
    accent = c["accent"]
    cream = "#fff0cb"
    dark = "#242934"
    red = "#d9493d"
    blue = "#448dbc"
    gold = "#e8b953"
    if kind == "watch":
        return (
            circle(64, 65, 41, gold, dark)
            + circle(64, 65, 33, cream, dark)
            + rect(55, 10, 18, 13, gold, 3, dark)
            + path("M56 10Q43 -3 64 -3Q84 -3 72 10", "none", gold, 5)
            + path("M64 40V66L82 76", "none", dark, 4)
            + path("M40 90L88 90", "none", red, 3)
        )
    if kind == "alphonse":
        return (
            path(
                "M28 43L47 28L62 5L75 30L100 43L107 83L88 109L64 120L39 108L21 83Z",
                "#98b4bc",
                dark,
                3,
            )
            + path("M32 51L54 59L50 70L32 65ZM95 51L74 59L77 70L98 65Z", dark)
            + path("M42 85L64 78L87 85L78 99L50 99Z", "#d4e0da", dark)
            + path("M64 81V103", "none", dark, 2)
        )
    if kind == "automail":
        return path(
            "M37 116L46 62L36 43L43 23L53 34L57 10L67 8L71 34L86 16L94 22L86 47L94 58L82 74L83 116Z",
            "#b4c1c6",
            dark,
            3,
        ) + path("M49 72L78 76M46 89L79 92M50 49L73 53", "none", "#5c727d", 4)
    if kind == "wrench":
        return path(
            "M44 15L57 35L76 34L88 12Q110 32 91 54L78 60L70 114L48 114L49 60Q21 48 35 21Z",
            "#b7c8cc",
            dark,
            3,
        ) + circle(60, 103, 5, dark)
    if kind == "death-mask":
        return (
            path(
                "M20 40Q22 9 64 8Q107 9 110 40L104 85L88 109L80 93L65 118L50 93L36 108L23 85Z",
                cream,
                dark,
                3,
            )
            + circle(47, 50, 12, dark)
            + circle(81, 50, 12, dark)
            + path("M64 63L56 78H73Z", dark)
        )
    if kind == "moon":
        return (
            path(
                "M95 12Q52 -1 26 31Q-2 76 38 107Q70 129 103 102Q61 107 48 72Q32 34 95 12Z",
                "#edbd4d",
                dark,
                3,
            )
            + path("M20 65Q41 78 62 77Q58 98 38 94Z", cream, dark, 3)
            + path("M28 78V89M39 81V95M49 81V93", "none", dark, 2)
            + path("M25 45L41 39L43 51L28 53Z", dark)
        )
    if kind == "scythe":
        return (
            path("M61 117L61 24", "none", dark, 7)
            + path("M59 30Q91 -3 121 34Q92 12 72 49Z", cream, dark, 3)
            + path("M49 26H78V42H49Z", red, dark, 2)
            + circle(64, 34, 5, cream)
            + circle(64, 34, 2, dark)
        )
    if kind == "witch":
        return (
            path("M14 95Q63 117 116 94L89 82L61 4L40 81Z", "#785099", dark, 3)
            + path("M39 76L90 77L95 89L34 88Z", "#d7b36f", dark, 2)
            + circle(65, 82, 6, gold, dark)
        )
    if kind == "cube":
        return (
            path("M20 27L63 9L109 28V95L64 116L20 96Z", "#c2c9c9", dark, 3)
            + path("M20 27L64 46L109 28M64 46V116", "none", "#6d858b", 3)
            + path("M38 57Q47 42 55 58Q61 72 45 83Q27 70 38 57Z", "#e6a6bc")
            + path("M78 57Q88 42 97 56Q104 70 85 83Q68 70 78 57Z", "#e6a6bc")
        )
    if kind == "portal":
        return '<ellipse cx="43" cy="65" rx="23" ry="48" fill="#103b5c" stroke="#46bdf1" stroke-width="7"/><ellipse cx="87" cy="65" rx="23" ry="48" fill="#623715" stroke="#ed9446" stroke-width="7"/>'
    if kind == "core":
        return (
            circle(64, 66, 44, "#dce3de", dark)
            + path("M22 52H42M86 52H107M21 79H43M85 79H108", "none", "#879b9f", 5)
            + circle(64, 66, 25, dark)
            + circle(64, 66, 17, "#4ba5d1")
            + circle(64, 66, 7, "#bce9f2")
            + path("M46 23L39 5M82 23L89 5", "none", "#c6d0ce", 6)
        )
    if kind == "portal-gun":
        return (
            path("M22 55L45 33L96 38L109 56L84 83L39 84Z", "#e3e7de", dark, 3)
            + path("M27 55L10 46M25 70L7 79M79 40L84 24", "none", dark, 5)
            + path("M53 77L49 110H69L79 75Z", dark)
            + circle(92, 55, 8, "#4baee2")
        )
    if kind == "ghost":
        return (
            path(
                "M20 70Q14 16 64 12Q113 16 110 69L117 104L92 95L77 115L60 99L39 116L33 96L12 101Z",
                "#eff6d9",
                dark,
                3,
            )
            + circle(49, 52, 7, dark)
            + circle(79, 52, 7, dark)
            + path("M47 74Q64 94 82 73", "none", dark, 4)
        )
    if kind == "poltergust":
        return (
            rect(33, 30, 64, 79, red, 17, dark)
            + rect(42, 23, 46, 15, "#a4c9bb", 5, dark)
            + rect(41, 46, 47, 36, "#364748", 8)
            + path("M93 59Q125 47 110 22Q99 5 93 27", "none", "#51576a", 10)
            + circle(52, 111, 8, dark)
            + circle(83, 111, 8, dark)
            + rect(55, 86, 21, 12, gold, 3)
        )
    if kind == "gameboy":
        return (
            rect(28, 7, 73, 114, "#d7ded2", 8, dark)
            + rect(36, 22, 57, 50, "#5b7467", 3, dark)
            + rect(41, 27, 47, 38, "#9bb990", 2)
            + path("M40 91H61M50 81V103", "none", dark, 7)
            + circle(81, 87, 6, red)
            + circle(88, 101, 6, red)
        )
    if kind == "egadd":
        return (
            path("M23 51L29 20L46 30L48 3L62 27L88 12L91 48Z", cream, dark, 2)
            + circle(64, 72, 38, "#e8ccb1", dark)
            + circle(44, 64, 18, cream, dark)
            + circle(84, 64, 18, cream, dark)
            + path("M61 64H67", "none", dark, 3)
            + path("M48 91Q64 103 81 90", "none", dark, 3)
        )
    if kind == "katamari":
        out = circle(64, 64, 39, "#8dcc4c", dark)
        for i, col in enumerate(
            ["#f2c553", "#d974aa", "#51b6d4", "#e67b48", "#a28bd7", "#f4e3a4"]
        ):
            a = i * math.tau / 6
            x = 64 + 43 * math.cos(a)
            y = 64 + 43 * math.sin(a)
            out += circle(round(x), round(y), 11, col, dark)
        return out + circle(64, 64, 12, "#f4dca4", dark)
    if kind == "prince":
        return (
            rect(9, 28, 110, 50, "#83c24d", 18, dark)
            + circle(16, 53, 20, "#a7d861", dark)
            + circle(111, 53, 20, "#6fa941", dark)
            + rect(39, 30, 50, 48, "#f2d8a4", 9, dark)
            + path("M62 29V10", "none", dark, 3)
            + circle(62, 8, 6, red)
            + circle(53, 50, 3, dark)
            + circle(77, 50, 3, dark)
            + path("M57 66H72", "none", dark, 2)
            + path("M49 79V115H76V79Z", "#9bd15a", dark)
        )
    if kind == "king":
        return (
            rect(8, 21, 112, 81, "#73499a", 20, dark)
            + rect(30, 25, 68, 65, "#e2b079", 9, dark)
            + path("M32 44L50 38M77 38L96 44", "none", dark, 5)
            + path("M52 70L63 60L75 70L87 77L63 80L42 77Z", dark)
            + rect(13, 10, 102, 14, gold, 3, dark)
            + path("M17 10L19 0L41 10L63 -2L84 10L108 0L111 10Z", gold)
        )
    if kind == "teddie":
        return (
            circle(64, 67, 44, "#f1ead9", dark)
            + circle(28, 28, 15, "#4f9ecd", dark)
            + circle(100, 28, 15, "#4f9ecd", dark)
            + path("M21 52Q64 27 107 52L100 38Q65 8 27 39Z", "#4f9ecd")
            + circle(46, 61, 6, dark)
            + circle(82, 61, 6, dark)
            + circle(64, 75, 6, dark)
            + path("M42 88Q64 105 86 88", "none", dark, 3)
            + path("M42 111H87L64 124Z", red)
        )
    if kind == "tv":
        return (
            rect(10, 27, 108, 76, "#f1c648", 12, dark)
            + rect(19, 37, 78, 54, "#343d44", 9)
            + rect(25, 42, 66, 43, "#a9d2c9", 7)
            + circle(108, 54, 4, dark)
            + circle(108, 72, 4, dark)
            + path(
                "M43 24L27 8M82 24L96 8M25 104L19 115M100 104L106 115", "none", dark, 5
            )
        )
    if kind == "katana":
        return (
            path("M96 7Q64 46 44 81L52 87Q86 46 105 12Z", "#d9e7e9", dark, 2)
            + path("M29 82L55 97", "none", gold, 5)
            + path("M39 90L20 118", "none", dark, 9)
            + path("M37 94L30 97M32 101L25 104", "none", cream, 2)
        )
    if kind == "tingle-tuner":
        return (
            rect(22, 7, 85, 115, "#93bc6f", 14, dark)
            + rect(33, 22, 63, 53, "#637566", 5, dark)
            + rect(39, 28, 51, 40, "#d1dfac", 3)
            + path("M35 97H58M46 86V109", "none", dark, 7)
            + circle(86, 92, 7, red)
            + circle(94, 108, 5, red)
        )
    if kind == "sea-chest":
        return (
            path("M14 55Q15 13 64 13Q111 13 113 55V111H14Z", "#b54935", dark, 3)
            + path("M14 55H113M32 23V110M95 23V110", "none", gold, 6)
            + rect(54, 52, 20, 29, gold, 2, dark)
            + circle(64, 64, 4, dark)
            + path("M23 91H47M80 91H104", "none", "#7c352f", 3)
        )
    if kind == "sword":
        return (
            path("M60 7L76 26L66 79L51 80Z", "#d3edf1", dark, 2)
            + path(
                "M36 70L83 79L89 90L61 85L57 115L45 112L50 82L27 80Z",
                "#66549a",
                dark,
                3,
            )
            + path("M61 15L62 74", "none", "#80b7c9", 2)
        )
    if kind == "baton":
        return (
            path("M47 107Q79 53 76 9L84 10Q86 63 58 114Z", cream, dark, 3)
            + path("M46 103L58 112L52 122L40 115Z", gold, dark, 2)
            + path("M17 45Q40 29 54 47M10 61Q34 43 49 63", "none", "#71c5c8", 4)
        )
    if kind == "red-lion":
        return (
            path("M13 75Q53 109 100 72L111 102Q64 127 17 100Z", red, dark, 3)
            + path("M87 79L90 44L109 30L119 44L114 62L104 65L108 84Z", red, dark, 3)
            + path("M94 43L84 17L102 33L112 12L115 35Z", cream, dark, 2)
            + circle(109, 46, 3, dark)
            + path("M57 19V85", "none", dark, 4)
            + path("M61 20L61 68L21 68Z", cream, dark, 2)
        )
    if kind == "wolf":
        return (
            path(
                "M23 54L17 12L43 34L62 24L84 34L111 10L104 62L94 94L64 119L33 94Z",
                cream,
                dark,
                3,
            )
            + path(
                "M25 48L44 57L37 72M102 48L83 57L89 72M61 30L54 48L64 43L71 59",
                "none",
                red,
                6,
            )
            + path("M53 82L75 82L64 94Z", dark)
            + path("M45 99L64 106L83 99", "none", dark, 3)
        )
    if kind == "brush":
        return (
            path("M80 7L94 13L55 85L41 79Z", "#ad6b3b", dark, 3)
            + path("M39 79Q57 82 54 96Q42 105 25 119Q25 96 39 79Z", dark)
            + path("M45 74L62 83", "none", gold, 5)
        )
    if kind == "torii":
        return (
            path("M14 18Q64 31 115 18L110 30H18Z", red, dark, 3)
            + path("M29 34H42L37 117H26ZM86 34H99L103 117H91Z", red, dark, 2)
            + rect(19, 47, 91, 12, red, 0, dark)
            + rect(57, 30, 14, 24, red)
        )
    if kind == "pineapple":
        return (
            path("M43 37L25 14L54 25L64 1L77 24L105 10L90 37Z", "#6da550", dark, 3)
            + path("M28 39Q64 22 100 39L105 111Q64 125 23 111Z", "#e6a33c", dark, 3)
            + path(
                "M30 47L96 107M49 36L102 84M26 79L65 118M98 47L29 107M80 36L24 86",
                "none",
                "#bc7e35",
                2,
            )
            + rect(48, 76, 31, 42, "#478fa1", 12, dark)
            + circle(45, 58, 10, "#73c3d2", dark)
            + circle(84, 60, 10, "#73c3d2", dark)
        )
    if kind == "spatula":
        return path("M51 115V58H35L28 10H97L90 58H73V115Z", gold, dark, 3) + path(
            "M44 20V45M61 20V45M79 20V45", "none", dark, 4
        )
    if kind == "jellyfish":
        return (
            path(
                "M16 70Q15 11 65 13Q116 16 113 70L95 78L78 70L60 80L43 70L26 79Z",
                "#ed9cc5",
                dark,
                3,
            )
            + path(
                "M32 78Q22 104 39 115M57 79Q43 105 64 121M88 78Q102 100 86 115",
                "none",
                "#d573ae",
                6,
            )
            + circle(43, 43, 8, "#c578ae")
            + circle(81, 40, 7, "#c578ae")
        )
    return ""


THEME_PROPS = {
    "midnight-channel": ["tv", "katana", "teddie", "tv"],
    "great-sea": ["red-lion", "sword", "tingle-tuner", "baton"],
    "royal-cosmos": ["katamari", "prince", "king", "katamari"],
    "egadd-lab": ["poltergust", "gameboy", "egadd", "ghost"],
    "death-city": ["moon", "scythe", "witch", "death-mask"],
    "celestial-brush": ["wolf", "brush", "torii", "wolf"],
    "bikini-bottom": ["pineapple", "spatula", "jellyfish", "pineapple"],
    "aperture-chamber": ["cube", "portal-gun", "core", "portal"],
    "state-alchemist": ["watch", "automail", "alphonse", "wrench"],
}


def functional(theme, index):
    c = palette(theme)
    dark = "#28353d"
    paper = "#fff0cb"
    accent = c["accent"]
    fill = c["line"]
    if index == 0:
        return path("M12 34H47L58 44H115L108 109H15Z", fill, dark, 3) + path(
            "M18 40H51L59 49H109", "none", paper, 3
        )
    if index == 3:
        return (
            path("M23 74V59Q24 12 64 12Q106 12 106 60V74", "none", accent, 13)
            + rect(13, 59, 24, 43, fill, 8, dark)
            + rect(92, 59, 24, 43, fill, 8, dark)
        )
    if index == 4:
        return (
            rect(12, 35, 78, 69, fill, 8, dark)
            + path("M90 54L117 39V99L90 83Z", accent, dark, 2)
            + circle(34, 31, 20, paper, dark)
            + circle(71, 31, 20, paper, dark)
        )
    if index == 5:
        return path("M14 17L61 26L111 16V107L63 118L14 108Z", paper, dark, 3) + path(
            "M62 27V115M23 37L51 42M23 54L51 59M23 71L51 76M73 41L101 36M73 58L101 53",
            "none",
            fill,
            3,
        )
    if index == 6:
        return path("M24 10H82L106 36V118H24Z", paper, dark, 3) + path(
            "M82 10V36H106M38 56H91M38 74H91M38 92H79", "none", fill, 4
        )
    if index == 7:
        return (
            rect(10, 16, 108, 96, paper, 5, dark)
            + path("M20 98L48 57L69 81L84 58L109 98Z", fill)
            + circle(89, 42, 11, accent)
        )
    if index == 8:
        return (
            path("M20 13H96L112 29V115H20Z", fill, dark, 3)
            + rect(35, 17, 57, 37, paper, 1, dark)
            + rect(37, 75, 59, 38, paper, 2, dark)
            + rect(72, 20, 13, 25, accent, 1)
        )
    if index == 9:
        body = ""
        for i in range(10):
            body += group(rect(55, 8, 18, 24, accent, 2, dark), 64, 64, 1).replace(
                "translate(64 64) scale(1)", f"rotate({i*36} 64 64)"
            )
        return body + circle(64, 64, 35, fill, dark) + circle(64, 64, 15, paper, dark)
    if index == 10:
        return (
            path("M14 38L63 13L114 38V108H14Z", fill, dark, 3)
            + path("M14 38H114M64 38V108", "none", paper, 3)
            + rect(54, 52, 20, 20, accent, 2, dark)
        )
    if index == 11:
        return path("M17 63L70 12L113 63H83V115H49V63Z", accent, dark, 3)
    if index == 13:
        return (
            rect(10, 36, 108, 72, fill, 9, dark)
            + rect(26, 25, 33, 18, paper, 3, dark)
            + circle(68, 72, 26, paper, dark)
            + circle(68, 72, 17, accent, dark)
            + circle(68, 72, 8, dark)
            + rect(96, 44, 12, 9, paper, 2)
        )
    if index == 14:
        return (
            path("M13 20H115V90H55L28 117V90H13Z", paper, dark, 3)
            + circle(38, 55, 5, fill)
            + circle(64, 55, 5, fill)
            + circle(90, 55, 5, fill)
        )
    return star(64, 64, 52, accent)


def icons(theme):
    objects = THEME_PROPS[theme]
    # Four emblematic objects plus twelve genuinely functional symbols. Colors
    # and native silhouettes stay consistent with each pack's scene.
    overrides = {1: objects[1], 2: objects[2], 12: objects[3], 15: objects[0]}
    if theme == "state-alchemist":
        overrides.update({0: "watch", 9: "wrench"})
    if theme == "egadd-lab":
        overrides.update({0: "poltergust"})
    if theme == "aperture-chamber":
        overrides.update({0: "cube", 11: "portal"})
    if theme == "great-sea":
        overrides.update({0: "sea-chest", 3: "baton", 15: "red-lion"})
    if theme == "death-city":
        overrides.update({0: "moon", 9: "witch"})
    if theme == "celestial-brush":
        overrides.update({0: "torii", 9: "brush"})
    if theme == "bikini-bottom":
        overrides.update({0: "pineapple", 3: "jellyfish"})
    if theme == "royal-cosmos":
        overrides.update({0: "katamari"})
    if theme == "midnight-channel":
        overrides.update({0: "tv"})
    body = ""
    for index in range(16):
        drawing = (
            prop(theme, overrides[index])
            if index in overrides
            else functional(theme, index)
        )
        body += group(drawing, index % 4 * 128, index // 4 * 128)
    return svg(body, 512, 512, SPECS[theme]["name"] + " object icons")


def cloud(x, y, s=1, fill="#fff2dc"):
    return group(
        path("M0 20Q-4 7 10 7Q15 -5 29 6Q45 -3 49 11Q64 10 64 24H0Z", fill), x, y, s
    )


def waves(y, color, phase=0):
    return "".join(
        path(
            f"M{-20+phase} {y+i*14}Q20 {y-9+i*14} 60 {y+i*14}T140 {y+i*14}T220 {y+i*14}T300 {y+i*14}",
            "none",
            color,
            1.5,
        )
        for i in range(4)
    )


def scene(theme, lower=False):
    if theme == "great-sea":
        body = rect(0, 0, 256, 192, "#9bdbea") + rect(0, 94, 256, 98, "#2588a1")
        body += cloud(5, 13, 0.7) + cloud(129, 32, 0.9) + cloud(219, 8, 0.7)
        body += path(
            "M138 96L156 60L178 62L187 40L205 60L224 63L243 97Z", "#5d9a55"
        ) + path("M138 97Q187 80 246 98L238 109H152Z", "#e5cb87")
        body += waves(120, "#6bc8cf", -13 if lower else 0)
        if lower:
            body += (
                path("M0 192V137L125 127L159 192Z", "#ad7747", "#5c5039", 2)
                + "".join(
                    path(f"M0 {145+i*12}L143 {135+i*12}", "none", "#dfb77c", 2)
                    for i in range(4)
                )
                + group(prop(theme, "baton"), 192, 117, 0.5)
            )
        else:
            body += group(prop(theme, "red-lion"), 164, 94, 0.65) + path(
                "M0 167Q66 133 100 148Q130 172 87 182", "none", "#e5f2e5", 3
            )
        return body
    if theme == "royal-cosmos":
        body = rect(0, 0, 256, 192, "#52418a" if not lower else "#80c8db")
        for i in range(13):
            body += star(
                (i * 71 + 19) % 256,
                (i * 43 + 17) % 122,
                3 + i % 4,
                ["#f4d563", "#df98ba", "#b3e9db"][i % 3],
            )
        body += path("M-30 194Q100 93 285 173V215Z", "#80af52") + path(
            "M-20 194Q100 119 285 197V215Z", "#b7d767"
        )
        if not lower:
            body += group(prop(theme, "king"), 162, 12, 0.63) + group(
                prop(theme, "prince"), 40, 121, 0.47
            )
        else:
            for x, y, size, col in [
                (7, 129, 22, "#ec9c71"),
                (217, 133, 30, "#dc91ba"),
                (168, 154, 18, "#89a6e3"),
            ]:
                body += rect(x, y, size, size, col, 3) + rect(
                    x + size * 0.4, y, 3, size, "#f5db75"
                )
            body += group(prop(theme, "katamari"), 167, 93, 0.67)
        return body
    if theme == "egadd-lab":
        body = rect(0, 0, 256, 192, "#29273f") + rect(0, 143, 256, 49, "#4c4053")
        for x in [11, 212]:
            body += rect(x, 25, 34, 105, "#191f32", 15, "#7e7e91") + rect(
                x + 6, 46, 22, 55, "#6bb5b3", 11
            )
        body += path("M0 158H256M10 174H246", "none", "#7c6d6c", 3)
        if lower:
            body += group(prop(theme, "poltergust"), 175, 83, 0.75) + group(
                prop(theme, "gameboy"), 8, 115, 0.55
            )
        else:
            body += (
                group(prop(theme, "ghost"), 179, 36, 0.56)
                + path("M4 137H251", "none", "#b29a76", 7)
                + group(prop(theme, "egadd"), 5, 103, 0.55)
            )
        return body
    if theme == "death-city":
        body = rect(0, 0, 256, 192, "#594364") + path(
            "M0 136Q88 105 256 132V192H0Z", "#3d2f48"
        )
        body += group(prop(theme, "moon"), 169, 0, 0.61)
        for x, w, h in [
            (0, 35, 63),
            (27, 28, 89),
            (56, 35, 47),
            (167, 30, 53),
            (206, 37, 86),
            (237, 25, 62),
        ]:
            body += path(
                f"M{x} 185V{185-h}L{x+w/2} {170-h}L{x+w} {185-h}V185Z",
                "#252532",
                "#b48c77",
                1.5,
            )
            for y in range(195 - h, 176, 20):
                body += rect(x + 8, y, 6, 10, "#e6a256", 2)
        if lower:
            body += path("M52 192L75 139L165 134L207 192Z", "#8d6b65") + group(
                prop(theme, "death-mask"), 89, 103, 0.50
            )
        else:
            body += group(prop(theme, "death-mask"), 12, 89, 0.48)
        return body
    if theme == "celestial-brush":
        body = (
            rect(0, 0, 256, 192, "#f0e6ce")
            + path("M0 112L47 43L75 75L122 31L181 108L256 59V145H0Z", "#bcc2a1")
            + path("M0 132L44 101L91 129L160 80L213 111L256 93V159H0Z", "#7d956b")
            + path("M0 157Q77 121 138 159T270 149V192H0Z", "#b5c6a3")
        )
        body += path("M0 169Q61 136 138 169T256 161", "none", "#597d77", 6)
        body += path(
            "M239 192Q217 134 231 26M231 50Q188 43 174 18M228 90Q190 87 177 65",
            "none",
            "#514c3e",
            6,
        )
        for x, y in [(176, 17), (194, 41), (229, 31), (233, 66), (179, 63), (244, 87)]:
            for i in range(5):
                body += circle(
                    x + math.sin(i * math.tau / 5) * 5,
                    y + math.cos(i * math.tau / 5) * 5,
                    4,
                    "#d9a3a4",
                )
        if lower:
            body += group(prop(theme, "brush"), 5, 106, 0.59) + path(
                "M45 166Q132 143 195 182", "none", "#342f29", 4
            )
        else:
            body += group(prop(theme, "wolf"), 171, 104, 0.56) + group(
                prop(theme, "torii"), 6, 96, 0.50
            )
        return body
    if theme == "bikini-bottom":
        body = (
            rect(0, 0, 256, 192, "#80c9dc")
            + path("M0 137Q60 113 141 140T265 128V192H0Z", "#e7d895")
            + path("M0 168Q104 138 256 170V192H0Z", "#c3d99b")
        )
        for x, y, r, col in [
            (38, 26, 14, "#7b9dbd"),
            (153, 44, 19, "#74b8bf"),
            (231, 18, 14, "#a0b1cd"),
        ]:
            points = []
            for i in range(81):
                angle = i * math.tau / 80
                radius = r * (0.75 + 0.28 * math.cos(5 * angle))
                points.append(
                    (x + math.sin(angle) * radius, y + math.cos(angle) * radius)
                )
            contour = "M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in points) + "Z"
            body += path(contour, "none", col, 2) + circle(x, y, 3, "none", col)
        if lower:
            body += (
                group(prop(theme, "jellyfish"), 183, 54, 0.5)
                + path("M20 192V153M20 170L5 155M20 161L35 145", "none", "#d48a9c", 9)
                + path("M235 192V159M235 169L251 148", "none", "#9c89b3", 10)
            )
        else:
            body += group(prop(theme, "pineapple"), 172, 81, 0.70) + path(
                "M3 165Q1 106 37 108Q68 112 64 165Z", "#b98c91"
            )
        return body
    if theme == "aperture-chamber":
        body = (
            rect(0, 0, 256, 192, "#d2dad5")
            + path("M0 0H256V135L217 113H39L0 135Z", "#e8e9df")
            + path("M0 135L39 113H217L256 135V192H0Z", "#91a1a2")
        )
        body += "".join(
            path(f"M{x} 0V118", "none", "#a0afac", 1) for x in [35, 103, 171, 239]
        )
        body += path(
            "M0 48H256M0 96H256M0 169H256M55 192L84 114M201 192L173 114",
            "none",
            "#a8b7b2",
            1,
        )
        body += '<ellipse cx="228" cy="73" rx="17" ry="44" fill="#1f5363" stroke="#52c0e6" stroke-width="4"/><ellipse cx="23" cy="73" rx="17" ry="44" fill="#775034" stroke="#e19b52" stroke-width="4"/>'
        if lower:
            body += path(
                "M235 0Q203 32 224 74T212 143", "none", "#66866a", 4
            ) + "".join(
                path(f"M218 {y}Q189 {y-18} 190 {y+6}Q208 {y+20} 218 {y}Z", "#789975")
                for y in [28, 66, 107]
            )
        body += group(prop(theme, "cube"), 168 if lower else 6, 123, 0.53)
        return body
    raise ValueError("This theme retains a generated panorama: " + theme)


def export(source, destination):
    subprocess.run(
        [
            "convert",
            "-background",
            "none",
            str(source),
            "-strip",
            "PNG32:" + str(destination),
        ],
        check=True,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--theme", choices=tuple(SPECS), action="append")
    args = p.parse_args()
    folder = ROOT / "source/art/lore"
    folder.mkdir(parents=True, exist_ok=True)
    for theme in args.theme or SPECS:
        source = folder / f"{theme}-icons.svg"
        source.write_text(icons(theme))
        export(source, source.with_suffix(".png"))
        if theme not in ("midnight-channel", "state-alchemist"):
            source = folder / f"{theme}-panorama.svg"
            source.write_text(
                svg(
                    scene(theme) + group(scene(theme, True), 0, 192),
                    256,
                    384,
                    SPECS[theme]["name"] + " connected scenes",
                )
            )
            export(source, source.with_suffix(".png"))
        print(theme, "vector artwork exported", flush=True)


if __name__ == "__main__":
    main()
