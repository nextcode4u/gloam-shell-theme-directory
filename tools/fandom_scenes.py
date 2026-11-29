# SPDX-License-Identifier: GPL-3.0-or-later
"""Original, scene-specific compositions informed by franchise references."""
import math
from vector_art import shape as p, ellipse as e, rect as r, group as g
from fandom_objects import (
    lion,
    king,
    prince,
    katamari,
    poltergust,
    horror,
    egadd,
    boo,
    amaterasu,
    reflector,
    cube,
    turret,
)


def cloud(x, y, s=1, color="#eaf3dc"):
    return g(
        p(
            "M0 20Q-5 9 10 7Q14 -5 28 6Q44 -2 47 12Q60 8 65 24L50 27H6Z",
            color,
            "none",
            0,
        ),
        x,
        y,
        s,
    )


def wave(x, y, size, color):
    return p(f"M{x} {y}q{size/4} {-size/4} {size/2} 0t{size/2} 0", "none", color, 1.1)


def outset():
    body = p(
        "M8 120L22 93L42 88L53 61L66 54L70 22L91 12L113 23L119 69L142 83L151 122Z",
        "#7e8a85",
        "#386966",
        1,
    )
    body += p(
        "M18 96L40 88L49 63L68 57L71 24L91 16L111 26L113 68L99 82L86 104L45 111Z",
        "#588d4f",
        "none",
        0,
    )
    body += p(
        "M76 31L78 65L68 82M102 38L106 68L92 78M45 94L45 105", "none", "#b7c0aa", 2
    )
    # Forest plateau and the rope bridge above the little coastal houses.
    for x, y in [(70, 23), (82, 18), (96, 22), (106, 27)]:
        body += p(f"M{x-6} {y+10}l-3 -8l9 -6l8 6l-3 9Z", "#2c6d4b", "#285a49", 0.8)
    body += p("M44 73Q66 83 86 73M44 79Q66 88 86 79", "none", "#a88b5b", 1.7)
    for x in range(46, 86, 5):
        body += p(f"M{x} 76v9", "none", "#6a6645", 0.8)
    for x, y in [(13, 113), (42, 105), (105, 110)]:
        body += (
            r(x, y, 21, 15, "#b7a16e", 1, "#5c6c4e", 0.8)
            + p(f"M{x-2} {y}l12 -10l13 9Z", "#9e7e3c", "#635f45", 0.8)
            + r(x + 9, y + 6, 5, 9, "#695e42")
        )
    body += p("M65 124V95M82 124V95M62 98H85M62 104H85", "none", "#9d7a4e", 2)
    body += p("M4 128Q78 113 153 128L148 133H9Z", "#e7ce86", "none", 0)
    return body


def great_sea(lower):
    tag = "sea-low" if lower else "sea-high"
    body = f'<defs><linearGradient id="{tag}" x2="0" y2="1"><stop stop-color="#78cbdc"/><stop offset="1" stop-color="#daf0d5"/></linearGradient></defs><rect width="256" height="192" fill="url(#{tag})"/>'
    body += cloud(2, 17, 0.65) + cloud(120, 10, 0.8) + cloud(201, 31, 0.65)
    body += r(0, 101, 256, 91, "#146cce") + p(
        "M0 103Q61 96 121 103T256 102V111H0Z", "#479fe1", "none", 0
    )
    if lower:
        body += g(outset(), 137, 45, 0.75)
        body += p("M0 192V146L94 129L123 192Z", "#a47b49", "#5a624e", 1.2)
        for i in range(5):
            body += p(f"M0 {151+i*10}L{98+i*5} {135+i*11}", "none", "#dbb785", 1.4)
        for x, y in [(12, 146), (89, 133)]:
            body += p(f"M{x} {y+31}V{y-9}", "none", "#705333", 5) + e(
                x, y - 9, 4, 2, "#c9a172"
            )
        body += g(lion(), 152, 100, 0.7)
    else:
        body += g(outset(), 112, 7, 0.89) + g(lion(), 170, 107, 0.53)
    for i in range(23):
        x = (i * 73) % 256
        y = 112 + (i * 29) % 76
        if lower and x < 115 and y > 139:
            continue
        body += wave(x, y, 12 + i % 5 * 3, "#99d0ef" if i % 3 else "#e7f1de")
    return body


def cosmos(lower):
    tag = "cosmos-low" if lower else "cosmos-high"
    body = f'<defs><radialGradient id="{tag}"><stop stop-color="#766cb0"/><stop offset="1" stop-color="#292957"/></radialGradient></defs><rect width="256" height="192" fill="url(#{tag})"/>'
    for i in range(46):
        x = (i * 71 + 19) % 256
        y = (i * 43 + 17) % 192
        col = ["#f3d58a", "#cda8ca", "#a5d9d0"][i % 3]
        body += e(x, y, 0.5 + i % 3 * 0.35, 0.5 + i % 3 * 0.35, col)
        if i % 9 == 0:
            body += p(f"M{x-3} {y}h6M{x} {y-3}v6", "none", col, 0.7)
    if lower:
        body += e(119, 239, 180, 112, "#78ad67", "#a9cb81", 2) + p(
            "M-20 177Q105 126 276 186", "none", "#dbc57b", 10
        )
        for x, y, col in [
            (21, 156, "#bd7a87"),
            (99, 144, "#9ebcca"),
            (185, 157, "#c5ad74"),
        ]:
            body += (
                r(x, y, 17, 21, col, 0, "#494664", 0.7)
                + p(f"M{x-2} {y}l10 -8l11 8Z", "#676485", "none", 0)
                + r(x + 7, y + 11, 4, 10, "#52665a")
            )
        body += g(katamari(), 173, 83, 0.72) + g(prince(), 134, 128, 0.44)
    else:
        body += g(king(), 139, 22, 0.85)
        body += (
            e(45, 200, 87, 67, "#81b879")
            + e(45, 200, 66, 50, "#a1c983")
            + g(prince(), 7, 120, 0.48)
        )
        body += p("M123 122Q160 112 183 130", "none", "#c993bb", 2)
    return body


def portrificationizer():
    body = p("M30 14L93 13L106 30L96 48H29L19 31Z", "#8f9a95", "#242d32", 2)
    body += e(63, 18, 33, 8, "#b0b3a1", "#424c4c", 1.5)
    body += p(
        "M30 48L97 47L111 67L103 113L76 123L31 116L17 96L18 66Z",
        "#7c8785",
        "#283238",
        2,
    )
    body += p("M30 53L42 66L38 106L26 96L25 70Z", "#a5afa3", "none", 0)
    body += (
        e(71, 84, 26, 29, "#495950", "#283238", 2)
        + e(71, 84, 19, 21, "#698943", "#bec8a1", 2)
        + e(67, 80, 11, 14, "#8ea655")
    )
    body += p("M92 56Q120 33 107 16M32 51Q6 35 18 15", "none", "#a3aaa0", 8)
    body += p("M93 56Q118 36 107 19M30 48Q10 34 19 18", "none", "#d4d3b7", 2)
    body += e(29, 80, 5, 7, "#cf845b", "#4b5f5e", 1) + e(
        107, 84, 4, 6, "#c5ad69", "#4b5f5e", 1
    )
    body += p("M31 118V126M94 117V125", "none", "#303b3b", 7)
    return body


def laboratory(lower):
    body = r(0, 0, 256, 192, "#252a3b")
    body += p("M0 0H256V143H0Z", "#363631", "none", 0) + r(0, 145, 256, 47, "#65543c")
    for x in [15, 242]:
        body += p(f"M{x} 0V113q0 16 14 16", "none", "#1c2431", 9) + p(
            f"M{x-1} 0V111", "none", "#737c7e", 3
        )
    body += (
        r(28, 40, 85, 77, "#747c78", 6, "#1c2430", 2)
        + r(34, 46, 67, 57, "#242b3a", 8, "#9bab91", 1.5)
        + r(40, 52, 55, 43, "#659488", 6)
    )
    body += p("M44 76H55L59 64L64 87L70 70L74 76H90", "none", "#bfe6a4", 1.5)
    body += (
        e(106, 57, 3, 3, "#c95f50")
        + e(106, 70, 3, 3, "#cab76c")
        + r(54, 116, 28, 5, "#697878")
    )
    body += g(portrificationizer(), 122, 26, 0.86)
    body += p("M13 139H241M25 140V192M232 140V192", "none", "#967d62", 5)
    body += (
        r(117, 108, 43, 20, "#535a63", 2, "#9b9f91", 1)
        + e(127, 118, 5, 5, "#a9c3ad")
        + p("M140 114H154M140 120H154", "none", "#a9c3ad", 1)
    )
    if lower:
        body += g(poltergust(), 163, 64, 0.85) + g(horror(), 36, 120, 0.5)
        body += p("M0 176H256", "none", "#8b7e72", 1)
    else:
        body += g(boo(), 175, 30, 0.51) + g(egadd(), 149, 103, 0.58)
        body += p("M122 77Q143 65 162 76", "none", "#93b5ac", 1.5)
    return body


def brush_cloud(x, y, s=1):
    return g(
        p(
            "M0 18Q6 6 20 14Q29 -2 43 10Q60 3 66 20Q51 35 38 22Q46 14 52 21M0 18Q17 31 29 20",
            "none",
            "#abb0a0",
            1.6,
        ),
        x,
        y,
        s,
    )


def konohana():
    body = p(
        "M91 166Q105 110 93 71L75 49L43 40L36 28L73 34L59 14L73 16L95 40L108 57L119 33L138 25L146 9L159 5L151 35L125 52L118 85L129 141L143 166Z",
        "#756f56",
        "#373f37",
        2,
    )
    body += p("M106 158Q113 107 104 74M111 66L126 44M93 48L70 31", "none", "#c5ba89", 2)
    for x, y, rx, ry in [
        (33, 24, 24, 16),
        (57, 20, 29, 19),
        (86, 23, 24, 17),
        (114, 18, 27, 17),
        (145, 20, 33, 20),
        (159, 43, 27, 18),
        (62, 46, 26, 18),
        (108, 43, 32, 20),
    ]:
        body += e(x, y, rx, ry, "#d9a8a7", "#6d7860", 0.9) + p(
            f"M{x-rx/2} {y}q{rx/2} {-ry/2} {rx} 0", "none", "#ecd0bc", 1
        )
    body += p(
        "M102 153Q114 121 96 99Q76 72 88 48Q100 25 121 31"
        "Q143 35 141 56Q138 78 117 79Q100 77 106 60"
        "Q112 47 125 53Q136 62 123 68L119 59Q113 58 113 65"
        "Q115 72 126 67Q139 59 130 44Q120 31 105 40"
        "Q87 51 94 72Q98 87 112 101Q127 121 120 154Z",
        "#a17c50",
        "#384139",
        2,
    )
    body += p(
        "M105 144Q116 118 101 96Q85 71 96 50Q105 34 122 39", "none", "#d2b879", 1.7
    )
    body += p("M85 85Q106 101 128 86", "none", "#b29763", 3)
    for x in [91, 105, 119]:
        body += p(f"M{x} 91l-3 9l5 3l-3 8", "none", "#f0e9cf", 2)
    return body


def sumi_landscape(lower):
    body = r(0, 0, 256, 192, "#ebe5cd")
    body += p(
        "M0 101L42 44L71 82L104 32L157 94L193 63L256 110V157H0Z", "#bdc4ac", "none", 0
    )
    body += p("M10 101L43 53L52 79L63 83M82 81L105 42L123 78", "none", "#e5e4ca", 2)
    body += p("M0 145Q61 105 111 132T256 128V192H0Z", "#91a67b", "none", 0)
    body += p("M0 184Q53 133 120 164T256 156", "none", "#648f88", 10) + p(
        "M0 181Q53 130 120 161T256 153", "none", "#cddacc", 3
    )
    body += brush_cloud(2, 16, 0.75) + brush_cloud(145, 21, 0.8)
    if lower:
        body += g(konohana(), 153, 12, 0.7) + p(
            "M0 180Q85 157 140 189", "none", "#66735c", 2
        )
        body += g(reflector(), 9, 130, 0.4)
    else:
        body += g(konohana(), 122, 6, 0.85) + g(amaterasu(), 177, 120, 0.45)
    for i in range(23):
        x = (i * 79 + 11) % 256
        y = (i * 47 + 37) % 178
        body += p(f"M{x} {y}q4 -4 6 0q-3 4 -6 0Z", "#dbaaa5", "none", 0)
    return body


def chamber(lower):
    tag = "chamber-low" if lower else "chamber-high"
    body = f'<defs><linearGradient id="{tag}" x2="0" y2="1"><stop stop-color="#bac9c7"/><stop offset="1" stop-color="#e1e1d1"/></linearGradient></defs><rect width="256" height="192" fill="url(#{tag})"/>'
    body += p(
        "M0 0L33 19V127L0 153ZM256 0L222 19V127L256 153Z", "#9daeb0", "none", 0
    ) + p("M0 153L33 127H222L256 153V192H0Z", "#6e848b", "none", 0)
    for x in [33, 80, 127, 175, 222]:
        body += p(f"M{x} 19V127", "none", "#6d848b", 0.7)
    for y in [19, 54, 90, 127]:
        body += p(f"M33 {y}H222", "none", "#7d9193", 0.7)
    for x in [0, 62, 128, 194, 256]:
        body += p(f"M{x} 192L{33+x*.74:.1f} 127", "none", "#a7b6b0", 0.7)
    body += p("M0 163H256M0 182H256", "none", "#a7b6b0", 0.7)
    body += r(44, 29, 16, 6, "#eef2dc", 1) + r(182, 29, 23, 6, "#eef2dc", 1)
    body += p("M108 19V54H175V90H222", "none", "#b8b94e", 2)
    for x, y in [(108, 40), (140, 54), (175, 70), (202, 90)]:
        body += e(x, y, 1.5, 1.5, "#e3d76b")
    if lower:
        body += p("M35 55L74 57L67 78L38 72Z", "#253f51", "none", 0) + p(
            "M35 55L38 72", "none", "#bed2d2", 1
        )
        body += g(turret(), 177, 91, 0.62) + g(cube(), 22, 126, 0.43)
    else:
        body += e(226, 75, 17, 43, "#293f51", "#4ca5ce", 3) + e(
            29, 76, 14, 38, "#573f32", "#d59350", 3
        )
        body += g(cube(), 160, 118, 0.47)
        body += e(98, 150, 19, 5, "#413f42") + e(
            98, 147, 16, 4, "#b25443", "#e5c7aa", 1
        )
    return body


SCENES = {
    "great-sea": great_sea,
    "royal-cosmos": cosmos,
    "egadd-lab": laboratory,
    "celestial-brush": sumi_landscape,
    "aperture-chamber": chamber,
}
