# SPDX-License-Identifier: GPL-3.0-or-later
"""Original SpongeBob fan-art based on Conch Street and prop references.

Scenes follow the neighborhood's house order and the series' painted-backdrop
language. Editable original geometry is exported offline; no TV frame is embedded.
"""
import math
from vector_art import shape as p, ellipse as e, rect as r, group as g, icon_cell

INK = "#273a4b"


def pineapple(tag="pineapple"):
    body = f"""<defs><linearGradient id="{tag}-skin" x2="1" y2="0"><stop stop-color="#c87825"/><stop offset=".4" stop-color="#efab48"/><stop offset=".75" stop-color="#e9b855"/><stop offset="1" stop-color="#b8762d"/></linearGradient><clipPath id="{tag}-fruit"><path d="M27 43Q63 30 98 45L108 115Q70 130 20 115Z"/></clipPath></defs>"""
    body += p(
        "M44 43L18 17L47 27L44 2L62 25L77 0L78 27L104 13L94 41L117 29L101 51Z",
        "#68a554",
        INK,
        2.5,
    )
    body += p("M51 39L42 18L61 33L75 13L71 42L93 25L84 46Z", "#8cbb5b", "none", 0)
    body += p(
        "M27 43Q63 30 98 45L108 115Q70 130 20 115Z", f"url(#{tag}-skin)", INK, 2.2
    )
    body += f'<g clip-path="url(#{tag}-fruit)" opacity=".6">'
    for x in range(-60, 161, 18):
        body += p(f"M{x} 32L{x+80} 135M{x+80} 32L{x} 135", "none", "#ac763b", 1.5)
    body += "</g>"
    body += e(41, 67, 10, 12, "#91c8c9", INK, 2) + e(41, 67, 6, 8, "#5d9db6")
    body += e(83, 88, 9, 11, "#99ced1", INK, 2) + e(83, 88, 5, 7, "#5084a4")
    body += p("M48 121V98Q49 84 61 85Q74 85 75 100V123Z", "#5298ae", INK, 2.3)
    body += p("M53 121V99Q53 90 61 91Q69 91 70 100V123", "none", "#b4d1d0", 1.5)
    body += e(67, 108, 2, 2, "#dab964")
    for x, y in [(56, 97), (54, 112), (66, 95), (69, 115)]:
        body += e(x, y, 0.9, 0.9, "#244c67")
    body += p("M21 116Q64 129 108 117", "none", "#946a39", 2)
    return body


def moai():
    body = p("M35 20Q62 8 90 22L98 126H25Z", "#778d96", INK, 2.5)
    body += p("M36 20L43 126H25Z", "#5f7683", "none", 0) + p(
        "M36 20Q63 12 88 23L84 29L41 29Z", "#93a7ad", "none", 0
    )
    body += p(
        "M25 42L33 39L31 84L20 88ZM91 40L101 45L105 86L95 82Z", "#6b838f", INK, 1.5
    )
    body += p("M40 40L59 38L59 66L45 66ZM70 39L88 42L84 66L68 65Z", "#506a7d", INK, 2)
    body += e(50, 53, 8, 9, "#a4c7cd", INK, 1) + e(77, 53, 8, 9, "#a4c7cd", INK, 1)
    body += p("M59 42L70 41L76 82Q63 88 51 80Z", "#8fa2a7", INK, 2)
    body += p("M43 126V104Q44 87 61 88Q80 90 81 106V126Z", "#6c5143", INK, 2)
    for x in [49, 57, 65, 73]:
        body += p(f"M{x} 97V125", "none", "#ad8a64", 1.2)
    body += e(74, 112, 2, 2, "#d6b15d")
    body += p("M30 93L35 96M86 76L89 80M31 111L34 115", "none", "#4a687a", 1)
    return body


def patrick_rock():
    return (
        p("M5 103Q6 51 60 47Q117 52 121 105Q66 119 5 103Z", "#8b6a65", INK, 2)
        + p(
            "M14 96Q23 57 65 55Q88 56 104 70Q68 56 47 77Q31 99 14 96Z",
            "#aa8378",
            "none",
            0,
        )
        + p("M47 53L45 42H55L56 51", "#84745c", INK, 1.5)
        + p("M2 105Q60 120 124 106", "none", "#574d53", 2)
    )


def jellyfish():
    body = p(
        "M19 75Q14 22 60 17Q109 12 112 68Q108 77 99 75L88 81L72 75L60 84L47 78L33 84L20 78Z",
        "#eea7c9",
        INK,
        2,
    )
    body += p("M25 51Q36 22 62 25Q80 22 97 38Q72 27 53 47Z", "#f7bfdd", "none", 0)
    for x, y, rx, ry in [
        (40, 44, 7, 8),
        (72, 38, 6, 7),
        (87, 59, 9, 6),
        (54, 64, 5, 5),
    ]:
        body += e(x, y, rx, ry, "#c87ab5")
    for x, y, end in [(29, 80, 112), (49, 82, 125), (75, 79, 115), (97, 76, 119)]:
        body += p(f"M{x} {y}Q{x-13} {y+20} {x+2} {end}", "none", "#a85b9a", 3)
    return body


def spatula():
    return (
        p(
            "M47 124L52 60L29 58L25 11Q63 4 101 13L93 61L71 62L69 124Z",
            "#b5c3c5",
            INK,
            2.3,
        )
        + p("M30 14L34 53L91 55L96 16Z", "#d7e1dd", "none", 0)
        + p("M43 21L44 46M61 20L62 47M79 21L79 48", "none", "#42536b", 4)
        + p("M48 98L69 99L68 125H46Z", "#38485b", INK, 2)
    )


def conch():
    body = p(
        "M12 90Q6 43 52 31Q101 13 118 53Q123 83 90 98Q58 118 12 90Z", "#a891b8", INK, 2
    )
    body += p(
        "M19 84Q28 45 65 45Q104 42 101 71Q96 90 71 88Q50 83 63 67Q72 59 79 69Q78 78 71 75",
        "none",
        "#6c547f",
        4,
    )
    body += p(
        "M14 90L35 79L28 101L48 86L44 108L63 93L65 109L84 95", "none", "#c7b5cf", 3
    )
    body += p("M31 42Q43 28 69 29", "none", "#ded2df", 3)
    return body


def gary():
    body = p("M8 106Q38 88 65 87Q97 86 120 108L114 118H12Z", "#77b9bd", INK, 2)
    body += e(69, 74, 38, 34, "#e59bb8", INK, 2) + p(
        "M68 47Q39 55 49 80Q61 102 84 86Q98 72 82 62Q70 57 64 70Q62 78 73 80",
        "none",
        "#b74e61",
        3,
    )
    for x, y in [(50, 49), (86, 52), (101, 75), (86, 97)]:
        body += e(x, y, 3.8, 4.4, "#626a9f")
    body += p("M12 116Q57 108 113 118", "none", "#b4cb69", 2)
    body += (
        p("M26 103L21 56M37 101L42 48", "none", "#6eaaad", 5)
        + e(20, 50, 11, 14, "#e6d78b", INK, 1.5)
        + e(43, 44, 11, 14, "#e6d78b", INK, 1.5)
        + e(22, 50, 4, 7, "#ad4b47")
        + e(45, 44, 4, 7, "#ad4b47")
    )
    return body


def net():
    body = p("M38 125L65 66", "none", "#6f5b39", 6) + e(
        78, 39, 29, 34, "#d5e7dc", INK, 2
    )
    body += p(
        "M59 17L94 65M50 35L85 70M68 9L103 52M97 15L58 64M108 30L69 72",
        "none",
        "#88b4bd",
        1.2,
    )
    return body


def krabby_patty():
    body = e(64, 94, 52, 19, "#be803a", INK, 2) + e(64, 61, 51, 35, "#d7a557", INK, 2)
    body += p("M14 66Q64 80 115 64L109 82Q67 101 19 84Z", "#663d35", INK, 2)
    body += p(
        "M20 76L37 68L50 81L65 72L82 83L101 73L112 82L98 93L78 86L61 97L44 87L28 93Z",
        "#8eaf58",
        INK,
        1,
    )
    body += p("M20 71L62 80L104 71L97 85L66 87L53 94L46 83L25 81Z", "#e3c757", INK, 1)
    for x, y in [(33, 44), (51, 34), (76, 32), (92, 45), (65, 51)]:
        body += e(x, y, 3, 1.4, "#f3dfad")
    return body


def flower(x, y, size, color):
    points = []
    for i in range(81):
        angle = i * math.tau / 80
        radius = size * (0.72 + 0.28 * math.cos(5 * angle))
        points.append((x + math.sin(angle) * radius, y + math.cos(angle) * radius))
    return p(
        "M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in points) + "Z", "none", color, 1.6
    ) + e(x, y, size * 0.15, size * 0.15, "none", color, 1.3)


def scene(lower=False):
    tag = "fields" if lower else "street"
    body = f'<defs><linearGradient id="{tag}-water" x2="0" y2="1"><stop stop-color="#58b6cf"/><stop offset=".6" stop-color="#8ed7d2"/><stop offset="1" stop-color="#e2e0b6"/></linearGradient><linearGradient id="{tag}-sand" x2="0" y2="1"><stop stop-color="#ead7a2"/><stop offset="1" stop-color="#f4e4bb"/></linearGradient></defs><rect width="256" height="192" fill="url(#{tag}-water)"/>'
    for x, y, size, col in [
        (26, 26, 20, "#71a9c4"),
        (128, 39, 26, "#7fbbca"),
        (229, 20, 17, "#83c7c7"),
        (208, 88, 15, "#aac3b6"),
    ]:
        body += flower(x, y, size, col)
    if not lower:
        body += p(
            "M0 123Q61 110 136 125Q199 111 256 127V192H0Z",
            f"url(#{tag}-sand)",
            "none",
            0,
        )
        body += (
            g(patrick_rock(), 5, 109, 0.48)
            + g(moai(), 84, 57, 0.72)
            + g(pineapple("street-pineapple"), 169, 55, 0.77)
        )
        body += p("M0 171Q87 156 256 173V188Q132 174 0 185Z", "#6b7278", "#485867", 1)
        body += p("M61 166L60 160M64 154L64 149M64 143L64 138", "none", "#9a9f9b", 3)
        for x, y, w, h in [
            (101, 151, 11, 3),
            (103, 156, 13, 3),
            (104, 161, 17, 3),
            (213, 156, 10, 4),
            (214, 162, 12, 4),
            (216, 168, 14, 4),
        ]:
            body += e(x, y, w / 2, h / 2, "#aaa18a", "#6d7474", 0.6)
    else:
        body += p(
            "M0 110Q32 84 72 111T152 113Q207 88 256 103V192H0Z", "#bdd37c", "none", 0
        )
        body += p("M0 139Q71 118 128 149Q191 127 256 138V192H0Z", "#cfdc8d", "none", 0)
        body += p(
            "M0 163Q89 145 149 173Q211 152 256 161V192H0Z",
            f"url(#{tag}-sand)",
            "none",
            0,
        )
        body += (
            g(jellyfish(), 180, 38, 0.39)
            + g(jellyfish(), 34, 84, 0.27)
            + g(net(), 190, 128, 0.48)
        )
        for x, y, s, col in [
            (10, 149, 1, "#bd8baf"),
            (140, 161, 0.8, "#ca8a9a"),
            (248, 140, 0.9, "#8b9dc3"),
        ]:
            body += p(
                f"M{x} 192V{y}M{x} {y+19}l{-10*s} {-14*s}M{x} {y+10}l{12*s} {-16*s}",
                "none",
                col,
                6 * s,
            )
    # Sparse irregular flecks are painted once; no repeating texture tile.
    for i in range(61):
        x = (i * 67 + 13) % 256
        y = 132 + (i * 29) % 58
        if not lower or y > 164:
            body += e(x, y, 0.3 + (i % 3) * 0.2, 0.25, "#aeaa7c")
    return body


def camera():
    body = p(
        "M15 43L44 40L51 25L78 25L85 39L113 45L116 104Q67 121 12 104Z",
        "#a3b5b9",
        INK,
        2,
    )
    body += (
        e(65, 77, 27, 28, "#597c8e", INK, 2)
        + e(65, 77, 18, 19, "#8cc3c9", INK, 1.5)
        + e(65, 77, 10, 12, "#396882", INK, 1)
    )
    body += e(59, 70, 5, 4, "#c6e1db") + r(88, 48, 16, 11, "#dae0be", 2, INK)
    for x, y in [(21, 57), (106, 69), (24, 98), (104, 98)]:
        body += e(x, y, 2, 2, "#6c8092", INK, 0.7)
    return body


def atlas():
    # Recognizable show objects, plus distinctly authored useful file symbols.
    label = r(23, 12, 82, 108, "#f8e8bc", 2, INK) + p(
        "M36 36H91M36 54H91M36 72H85M36 90H77", "none", "#7a6265", 3
    )
    book = (
        p("M14 17L61 24L112 17V111L65 122L14 111Z", "#a4b4b6", INK, 2)
        + p("M64 26V120", "none", INK, 2)
        + p("M24 41L52 46M76 43L101 37M24 61L52 66M76 63L101 57", "none", "#426479", 2)
    )
    anchor = (
        p(
            "M62 22V96Q29 109 13 78L35 88M63 96Q98 109 115 78L95 88",
            "none",
            "#687f8b",
            8,
        )
        + e(62, 15, 11, 11, "none", INK, 4)
        + p("M34 50H93", "none", "#687f8b", 7)
    )
    cells = [
        pineapple("icon-house"),
        spatula(),
        gary(),
        conch(),
        g(jellyfish(), 0, 0, 0.92),
        book,
        label,
        g(pineapple("icon-photo"), 11, 4, 0.88),
        krabby_patty(),
        anchor,
        net(),
        net(),
        moai(),
        camera(),
        jellyfish(),
        pineapple("icon-home"),
    ]
    return "".join(icon_cell(item, i) for i, item in enumerate(cells))
