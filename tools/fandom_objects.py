# SPDX-License-Identifier: GPL-3.0-or-later
"""Reference-informed original object drawings for the fandom packs.

Coordinates use 128px authoring cells. These are object illustrations, not traced
screenshots; the retained SVGs are rasterized offline, never on the console.
"""
import math
from vector_art import shape as p, ellipse as e, rect as r, group as g, icon_cell

INK = "#24282e"


def tuner():
    # Wind Waker's Tingle Tuner is a horizontal Game Boy Advance.
    body = p(
        "M11 39Q64 22 117 39L124 81Q122 99 103 101H25Q6 98 4 81Z", "#88b847", INK, 2
    )
    body += p("M11 43L20 89H109L118 43Q64 30 11 43Z", "#b4d06a", "none", 0)
    body += r(37, 39, 56, 48, "#43595c", 5, INK) + r(43, 45, 44, 32, "#b8cf9a", 2)
    body += p("M49 66Q57 52 64 61L72 54L80 69Z", "#65895d", "none", 0)
    body += (
        p("M14 65H30M22 57V73", "none", INK, 5)
        + e(104, 59, 5, 5, "#496441", INK, 1)
        + e(111, 72, 5, 5, "#496441", INK, 1)
    )
    body += p("M48 94H57M68 94H77", "none", "#4b6f3d", 3)
    body += p("M102 84L108 84M101 88L108 88", "none", "#4b6f3d", 1)
    return body


def lion():
    # The boat's curling gold mane, white brows and red dragon prow are its silhouette.
    body = p("M11 88Q49 106 100 82L110 102Q71 127 25 110Z", "#bc3f29", INK, 2)
    body += p("M22 100Q63 114 103 96", "none", "#f1b451", 3)
    body += p(
        "M87 89L89 69L82 60L86 45L99 43L108 27L118 31L116 57L106 67L109 90Z",
        "#c94b2f",
        INK,
        2,
    )
    body += p(
        "M90 52Q77 40 85 24L97 37Q89 19 98 9L105 28Q107 8 120 8L117 31L123 45L112 46Z",
        "#e9c258",
        INK,
        1.7,
    )
    body += p("M88 46L107 43L116 49L108 54L96 52Z", "#fff2d0", INK, 1.5) + e(
        106, 49, 2, 3, INK
    )
    body += p("M108 60L117 58L115 65L108 66Z", "#f4d6b7", INK, 1) + p(
        "M87 75Q78 67 80 57", "none", "#e9c258", 5
    )
    body += p("M55 16V94", "none", "#604e37", 3) + p(
        "M59 20L60 76L18 76Z", "#fff0d4", INK, 1.5
    )
    body += p("M27 65Q44 67 48 54Q39 40 34 48Q29 61 43 61", "none", "#b74e36", 3)
    body += p("M12 114Q43 123 77 118", "none", "#54aebc", 3)
    return body


def baton():
    return (
        p("M38 113Q76 56 77 8L83 5Q93 49 52 121Z", "#f1eadb", INK, 2)
        + p("M40 109L52 117L47 126L33 118Z", "#c3a259", INK, 1.5)
        + p("M10 48Q27 33 46 45M5 64Q24 46 42 60", "none", "#55a9b9", 3)
    )


def sword():
    return (
        p("M62 4L76 24L69 78L53 79L49 24Z", "#cce6e8", INK, 2)
        + p("M62 12V75", "none", "#eef6ef", 3)
        + p(
            "M51 75L33 66L20 78L48 88L48 119H72V88L101 77L87 66L69 75Z",
            "#575392",
            INK,
            2,
        )
        + p("M52 90H67M52 98H67M52 106H67", "none", "#91a5bb", 2)
        + p("M58 66L62 59L66 66Z", "#e5cc65", "none", 0)
    )


def chest():
    body = p("M13 58Q15 17 61 15Q110 16 115 57V116H13Z", "#aa4c30", INK, 2)
    body += p("M15 60H113M35 23V115M92 22V115", "none", "#e7c464", 7) + r(
        53, 55, 23, 27, "#e7c464", 2, INK
    )
    body += (
        e(64, 66, 4, 4, INK)
        + p("M64 67V73", "none", INK, 3)
        + p("M20 88H47M82 89H107M20 102H47M82 102H107", "none", "#723e31", 2)
    )
    return body


def prince():
    body = p("M17 35L100 32Q123 33 123 53Q123 75 102 76L17 79Z", "#7ab647", INK, 2)
    body += e(18, 57, 16, 22, "#b4d95e", INK, 2) + e(104, 54, 18, 22, "#67a740", INK, 2)
    body += r(43, 36, 39, 40, "#eccc91", 6, INK) + p(
        "M49 51H53M69 51H73M58 65H67", "none", INK, 2.5
    )
    body += p("M62 34V17", "none", "#6f9f40", 3) + e(62, 13, 5, 5, "#d8404d", INK, 1)
    body += p("M48 80L73 79L79 108L42 109Z", "#8fc34d", INK, 2) + p(
        "M48 109V122M70 109V122", "none", "#a95190", 6
    )
    return body


def king():
    body = p("M8 23L111 20Q125 21 125 47Q125 69 111 70L8 74Z", "#70529d", INK, 2)
    body += e(9, 49, 8, 25, "#9c6db1", INK, 2) + e(111, 45, 13, 25, "#553a81", INK, 2)
    # Large colored floral patches are intentionally readable at native size.
    for x, y, col in [
        (24, 35, "#e7aa4b"),
        (36, 57, "#dc668c"),
        (91, 36, "#e8af55"),
        (95, 57, "#9eaf50"),
    ]:
        body += e(x, y, 8, 5, col) + e(x, y, 4, 9, col) + e(x, y, 2.5, 2.5, "#f3dfac")
    body += p("M49 26L83 25L85 61L71 88L47 65Z", "#c6a17c", INK, 2)
    body += p("M50 40L60 35L64 40M70 39L80 35L82 40", "none", INK, 3)
    body += p("M65 42L61 55L70 54", "none", "#755b4c", 2) + p(
        "M48 63L61 57L68 60L77 56L85 63L72 68L63 66L53 68Z", INK
    )
    body += p("M56 72L70 82L78 72L74 94L64 98Z", "#ddd8b9", INK, 1)
    body += p("M46 26L48 14L56 19L64 7L72 17L80 12L83 25Z", "#e6c553", INK, 1.8)
    body += p("M43 91L59 86L70 99L81 88L101 112L26 120Z", "#598d99", INK, 2)
    return body


def katamari():
    body = e(64, 65, 37, 37, "#9ccc50", INK, 2)
    for i, col in enumerate(
        ["#e7bd51", "#d67fbb", "#78bdcb", "#e69a5c", "#b294c8", "#ddd98e"]
    ):
        a = i * math.tau / 6
        x = 64 + 43 * math.cos(a)
        y = 65 + 43 * math.sin(a)
        body += p(
            f"M{64+29*math.cos(a-.2):.2f} {65+29*math.sin(a-.2):.2f}L{x:.2f} {y-9:.2f}L{x:.2f} {y+9:.2f}L{64+29*math.cos(a+.2):.2f} {65+29*math.sin(a+.2):.2f}Z",
            col,
            INK,
            1,
        )
        body += e(x, y, 10, 10, col, INK, 1.6) + e(x - 2, y - 2, 4, 4, "#efe8b9")
    return (
        body
        + e(64, 65, 13, 13, "#f2d887", INK, 1.5)
        + p("M34 63L54 50L80 43M41 86L77 84L94 66", "none", "#659e48", 2)
    )


def cousin():
    # Ichigo's strawberry head, not a palette-swapped Prince.
    body = p("M24 39Q61 16 102 40L94 82Q63 103 29 82Z", "#c94f6b", INK, 2)
    body += p("M40 31L48 19L60 28L74 16L83 33L67 36L55 32Z", "#6ca25a", INK, 1.5)
    for x, y in [(34, 48), (91, 49), (37, 70), (89, 72)]:
        body += p(f"M{x} {y}l2 4", "none", "#f4d68c", 2)
    body += (
        r(48, 40, 30, 38, "#ebcf9f", 4, INK)
        + e(56, 53, 2, 2, INK)
        + e(70, 53, 2, 2, INK)
        + p("M58 66H68", "none", INK, 2)
    )
    body += p("M49 91H77L83 114H44Z", "#c96086", INK, 2)
    return body


def poltergust():
    body = p("M36 31Q61 18 87 30L93 109Q66 124 36 110Z", "#b73232", INK, 2)
    body += p("M43 32L48 108L60 111L58 27Z", "#d8493d", "none", 0) + r(
        46, 17, 30, 20, "#778f99", 4, INK
    )
    body += (
        e(65, 56, 20, 18, "#677987", INK, 2)
        + e(65, 56, 13, 12, "#a4b6af", INK, 1)
        + p("M51 55H78M65 44V68", "none", "#36464b", 3)
    )
    body += p("M88 73Q121 76 111 29Q104 14 99 29", "none", "#3a4347", 10) + p(
        "M89 73Q119 76 109 29", "none", "#778383", 3
    )
    body += (
        p("M94 16L101 8L116 20L109 29Z", "#b8c2b9", INK, 2)
        + e(44, 115, 7, 7, INK)
        + e(83, 116, 7, 7, INK)
    )
    body += r(51, 85, 29, 12, "#dab259", 2, INK)
    return body


def horror():
    body = r(29, 7, 70, 115, "#a7b3b6", 6, INK) + p(
        "M34 12H93V89H34Z", "#d4d9d3", "none", 0
    )
    body += r(36, 23, 56, 47, "#46435e", 2, INK) + r(42, 29, 43, 31, "#a7bd91", 1)
    body += p("M48 52V40L55 44L61 35L73 45V53Z", "#54755f", "none", 0)
    body += (
        p("M39 92H59M49 82V103", "none", "#40424a", 5)
        + e(79, 86, 5, 5, "#914169", INK, 1)
        + e(88, 95, 5, 5, "#914169", INK, 1)
    )
    body += p("M69 110L87 115M70 106L89 111", "none", "#6c787d", 1.5) + e(
        35, 17, 2, 2, "#a8494a"
    )
    return body


def egadd():
    # Bald head, little white tuft, huge spiral spectacles and prominent ears.
    body = p("M33 106L43 89H80L97 111L83 123H38Z", "#e6e2d3", INK, 2)
    body += (
        e(26, 70, 12, 16, "#e5c29a", INK, 2)
        + e(101, 70, 12, 16, "#e5c29a", INK, 2)
        + e(64, 59, 39, 44, "#e9c69d", INK, 2)
    )
    body += p("M59 18Q45 6 65 5Q56 -1 73 1Q90 4 78 19Z", "#f1ebd7", INK, 1.5)
    body += (
        e(44, 64, 21, 22, "#edf1dc", INK, 3)
        + e(84, 64, 21, 22, "#edf1dc", INK, 3)
        + p("M64 62H65", "none", INK, 4)
    )
    body += p(
        "M39 55Q53 51 52 64Q48 76 36 68Q29 61 40 59Q47 60 43 65M78 56Q93 52 93 64Q87 77 76 67Q70 61 80 59Q89 61 83 66",
        "none",
        "#8c9f91",
        1.7,
    )
    body += (
        e(64, 83, 11, 8, "#deb18c", INK, 1.5)
        + p("M48 96Q64 106 79 95", "none", INK, 2)
        + p("M60 105V123", "none", "#727e7a", 2)
    )
    return body


def boo():
    body = p(
        "M14 72Q6 29 44 17Q87 5 107 38Q120 57 111 87L123 99L100 105L80 120L51 114L30 119L30 98Q15 101 8 91Z",
        "#eee9d9",
        INK,
        2,
    )
    body += p("M25 66Q5 59 5 81L25 84M104 62Q126 51 122 75L108 85", "#eee9d9", INK, 2)
    body += p("M41 45L51 54M83 45L72 54", "none", INK, 4) + p(
        "M36 65Q63 79 92 63Q88 103 61 106Q37 100 36 65Z", "#783c58", INK, 2
    )
    body += p("M40 69L46 83L53 74L61 86L69 75L78 84L88 67Z", "#f5e9ca", INK, 1)
    body += p("M62 87Q86 82 94 100Q85 117 65 106Z", "#cc738f", INK, 1.5)
    return body


def teddie():
    body = (
        e(64, 64, 48, 48, "#397dc0", INK, 2)
        + e(23, 28, 14, 15, "#3474b5", INK, 2)
        + e(106, 27, 14, 15, "#3474b5", INK, 2)
    )
    body += e(23, 28, 7, 8, "#dca764") + e(106, 27, 7, 8, "#dca764")
    body += p(
        "M21 50Q63 35 108 50L111 78Q91 112 64 109Q32 107 17 77Z", "#f4e8cb", INK, 2
    )
    body += (
        p("M25 51Q61 44 104 50", "none", "#efc56c", 4)
        + e(44, 66, 7, 10, INK)
        + e(83, 65, 7, 10, INK)
        + e(42, 63, 2, 3, "#f4e8cb")
        + e(81, 62, 2, 3, "#f4e8cb")
    )
    body += e(64, 79, 7, 5, INK) + p("M45 88Q65 100 85 87", "none", INK, 2.5)
    body += p("M34 106Q65 117 98 104L100 119L34 125Z", "#cc3f3e", INK, 1.7) + r(
        60, 110, 8, 15, "#d7a54c", 1, INK
    )
    return body


def television():
    body = p("M12 28Q63 15 113 29L116 102Q62 116 10 101Z", "#c9a23d", INK, 2)
    body += p("M16 32H92V96H15Z", "#e3c358", "none", 0) + r(
        21, 36, 68, 56, "#343e3b", 10, INK
    )
    body += r(27, 42, 56, 43, "#8ca9a0", 8) + p(
        "M30 48Q54 40 75 47", "none", "#d8ddbd", 2
    )
    body += (
        e(102, 49, 7, 7, "#c6c3a3", INK, 1)
        + e(102, 74, 5, 5, "#55554b", INK, 1)
        + p("M97 89H108M97 93H108", "none", INK, 1)
    )
    body += p("M50 24L32 9M69 22L89 6M28 105L22 119M93 106L101 119", "none", INK, 4)
    return body


def glasses():
    body = p(
        "M8 54Q25 39 52 50L59 71Q34 91 15 74ZM68 50Q96 37 121 50L114 76Q86 92 68 71Z",
        "#f2ce49",
        INK,
        3,
    )
    body += p(
        "M17 54L45 53L48 67Q32 78 21 69ZM76 53L110 53L107 70Q88 79 77 66Z",
        "#70b0b6",
        INK,
        1.5,
    )
    body += p("M53 56Q63 48 69 55", "none", INK, 4) + p(
        "M22 56L29 55M80 56L88 55", "none", "#d9ece4", 2
    )
    return body


def tarot():
    # Star XVII: the game's violet card, yellow star/face and smaller stars.
    # This replaces the invented blue gemstone previously used as a tarot card.
    body = r(27, 5, 75, 117, "#aaa5c5", 1, INK) + r(
        32, 10, 65, 107, "#3f285f", 0, "#ded9cf", 2
    )
    body += p("M38 14L91 14L80 31L44 29Z", "#71629e", "none", 0) + e(
        64, 64, 24, 28, "#b7a956", INK, 1
    )
    points = []
    for i in range(10):
        angle = i * math.pi / 5
        radius = 31 if i % 2 == 0 else 14
        points.append((64 + math.sin(angle) * radius, 64 - math.cos(angle) * radius))
    body += p(
        "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + "Z", "#e7cb83", INK, 2
    )
    body += p(
        "M55 59L60 61M68 61L73 59M62 62L60 71L66 71M60 78H68", "none", "#6f5a4b", 1.5
    )
    for x, y in [(43, 29), (64, 21), (85, 30), (38, 89), (91, 87)]:
        body += p(
            f"M{x} {y-4}l1 3h4l-3 2l1 4l-3 -2l-3 2l1 -4l-3 -2h4Z", "#b8ab51", "none", 0
        )
    body += p(
        "M41 108L48 98M41 98L48 108M52 98L56 108L60 98M66 98V108M73 98V108",
        "none",
        "#e4e0d9",
        1.7,
    )
    return body


def amaterasu():
    # The Divine Retribution reflector and shoulder curls identify a white wolf,
    # rather than using a generic fox-mask silhouette for every Amaterasu icon.
    body = g(reflector(), 47, -3, 0.59)
    body += p(
        "M61 35Q78 38 87 60L104 83L95 93L74 75L66 70Q59 80 49 88L36 79Q43 54 61 35Z",
        "#eee9d6",
        INK,
        2,
    )
    body += p(
        "M74 60L76 94L65 114L53 115L61 98L60 72M53 76L43 109L27 121L16 117L31 101L35 81",
        "#eee9d6",
        INK,
        2,
    )
    body += p(
        "M87 62Q117 43 110 26Q105 17 100 25Q112 11 120 24Q127 53 95 77",
        "#eee9d6",
        INK,
        2,
    )
    body += p("M65 47Q85 46 83 62Q81 74 69 67Q64 61 73 58", "none", "#a2a48c", 2)
    body += p(
        "M47 69L41 54L54 61L64 58L69 71L61 93L43 103L29 97L31 84Z", "#f4efdf", INK, 2
    )
    body += p(
        "M39 76L48 73L47 80L39 85M56 72L63 73L59 83M49 64L53 69L50 75",
        "none",
        "#bb473e",
        3,
    )
    body += p("M40 83L46 81M55 79L59 77", "none", INK, 2) + p(
        "M29 94L39 94L36 100L28 98Z", INK
    )
    body += p("M35 108L43 106M61 103L67 104", "none", "#bb473e", 3)
    return body


def reflector():
    body = p(
        "M24 56Q13 35 31 21L25 8L48 25L61 4L72 22L94 13L90 34Q117 34 120 56L108 63L121 83L100 82L101 108L79 98L61 123L53 102L26 111L32 85L9 76Z",
        "#d87531",
        INK,
        2,
    )
    body += p(
        "M27 59L37 28L56 41L63 22L76 40L98 30L93 56L108 74L89 77L86 97L69 88L55 109L46 88L24 95L36 75L18 69Z",
        "#e6ae40",
        "none",
        0,
    )
    body += e(64, 65, 35, 33, "#728955", INK, 2) + e(
        64, 65, 26, 25, "#9caa67", INK, 1.5
    )
    body += p(
        "M48 55Q72 42 80 61Q83 79 66 83Q49 85 47 70Q47 59 62 60Q75 63 67 72Q60 77 57 69",
        "none",
        "#3f604b",
        3,
    )
    return body


def brush():
    return (
        p("M89 7L104 16L59 88L44 79Z", "#a56d43", INK, 2)
        + p("M93 14L54 77", "none", "#d0ac72", 3)
        + p("M44 77L61 87L54 98Q36 106 18 121Q27 101 28 91Z", "#393b34", INK, 2)
        + p("M44 78L60 86M41 84L56 93", "none", "#ded9bc", 3)
    )


def issun():
    body = e(63, 56, 42, 39, "#a7b963", INK, 2) + p(
        "M21 54Q37 11 86 29Q103 33 108 52Z", "#c7cd88", INK, 1.5
    )
    body += p("M35 47Q54 31 87 42M38 53Q60 40 92 49", "none", "#74874c", 1.5)
    body += p("M38 71L57 61L82 69L78 92L59 102L40 92Z", "#d7be86", INK, 2) + p(
        "M51 72L61 75M70 73L77 76", "none", INK, 2
    )
    body += p("M45 97L33 119M77 95L89 116", "none", "#64764b", 4) + p(
        "M80 98L108 68", "none", INK, 3
    )
    return body


def cube():
    body = p("M16 28L61 9L111 29V96L65 119L16 97Z", "#aebbc0", INK, 2)
    body += p("M16 28L65 48L111 29M65 48V119", "none", "#667b89", 2)
    body += p("M23 36L56 50V100L24 88ZM73 51L104 37V89L73 104Z", "#d7d9d7", INK, 1.5)
    body += e(41, 69, 15, 20, "#929fa5", INK, 1) + e(88, 70, 13, 19, "#929fa5", INK, 1)
    body += p(
        "M32 64Q37 53 42 65Q48 57 52 66Q55 74 42 85Q29 74 32 64ZM80 65Q85 55 88 65Q96 58 99 66Q101 73 87 84Q77 75 80 65Z",
        "#c783a2",
        INK,
        0.8,
    )
    for d in [
        "M16 28L27 23L36 33L25 41Z",
        "M96 23L111 29L110 43L99 36Z",
        "M17 84L29 91L28 103L16 97Z",
        "M98 91L111 83V96L98 103Z",
        "M55 105L65 110L76 105V113L65 119L55 114Z",
    ]:
        body += p(d, "#dce0dc", INK, 1)
    return body


def portal_gun():
    body = p("M39 45Q65 24 103 32L121 54L104 77L56 85L35 66Z", "#d8ded9", INK, 2)
    body += p("M41 46Q65 36 90 37L83 69L55 77L35 62Z", "#373c42", INK, 2)
    body += p("M89 35Q111 34 116 49L103 62L87 61Z", "#f3f0e4", INK, 1.5)
    body += e(38, 58, 13, 18, "#1a222b", INK, 2) + e(38, 58, 7, 11, "#5fa8cb", INK, 1)
    body += p(
        "M35 43L23 30L11 30M29 58L8 57L4 67M38 73L23 91L13 94", "none", "#272d33", 5
    )
    body += p("M75 77L66 108L83 111L98 73Z", "#30373e", INK, 2)
    body += p("M62 40Q69 12 95 20L99 34", "none", "#262b33", 3) + p(
        "M84 42L105 42", "none", "#69b4d8", 3
    )
    return body


def wheatley():
    body = p(
        "M24 37L12 29L9 66L25 71M102 35L116 26L120 67L102 72", "none", "#71868f", 6
    )
    body += e(64, 65, 44, 46, "#d8ded7", INK, 2)
    body += p(
        "M27 43L39 49M89 48L102 43M24 84L38 80M90 80L104 84", "none", "#697c86", 5
    )
    body += (
        e(64, 65, 29, 30, "#293d4b", INK, 2)
        + e(64, 65, 22, 23, "#598ba9", INK, 1)
        + e(64, 65, 13, 15, "#85b9d0", INK, 1)
        + e(64, 65, 7, 9, "#263d50")
    )
    body += e(58, 56, 5, 4, "#d5e9e3") + p("M47 23H80M46 107H80", "none", "#84979f", 3)
    return body


def turret():
    body = p("M42 14Q62 2 84 15L99 58L87 90H38L28 58Z", "#e8e7dc", INK, 2)
    body += (
        p("M61 10V88", "none", "#606a71", 3)
        + e(63, 50, 15, 19, "#26333d", INK, 1)
        + e(63, 50, 5, 7, "#bf493e")
    )
    body += p(
        "M38 67L15 83L9 116M88 67L110 84L121 116M63 90L63 122", "none", "#434a50", 4
    )
    body += p("M38 32L22 45L22 65L36 62M87 31L103 45V65L89 62", "#c9d0cd", INK, 1.5)
    return body


def portal_pair():
    body = e(39, 64, 24, 51, "#263b4a", "#4daed3", 5) + e(
        88, 64, 24, 51, "#65422d", "#dc9146", 5
    )
    body += p("M24 36Q31 15 43 17M75 104Q83 117 94 104", "none", "#c3e5df", 2)
    return body


def alphonse():
    body = p(
        "M26 39L42 27L54 12L75 11L84 30L105 41L98 101L79 118L43 117L23 96Z",
        "#849ca8",
        INK,
        2,
    )
    body += p("M55 12L64 2L72 11L69 30L58 31Z", "#b1bec3", INK, 1.5) + p(
        "M70 6Q95 -4 113 11", "none", "#d8d2bc", 2
    )
    body += p("M28 40L56 49L84 44L102 41L96 64L77 73L49 71L27 60Z", "#435463", INK, 2)
    body += p("M35 49L52 53L49 58L36 56ZM79 52L93 47L92 55L81 59Z", "#ca5e55", INK, 1)
    body += p("M49 69L76 71L86 91L77 111L48 110L38 92Z", "#b7c3c5", INK, 2)
    body += p("M53 79L52 96M64 80V99M74 80L75 96", "none", "#4c6270", 3) + p(
        "M27 66L36 77L31 97M97 66L89 80L92 99", "none", "#b9c3c1", 3
    )
    return body


def automail():
    body = p(
        "M34 121L39 76L29 62L22 39Q24 32 31 36L46 56L44 15Q48 7 54 16L59 51L62 7Q68 3 72 12L72 51L81 16Q88 13 90 22L84 59L97 35Q106 31 107 42L95 76L82 92L82 122Z",
        "#b1bec2",
        INK,
        2,
    )
    body += p("M43 76L62 69L83 77L76 94H46Z", "#778f9b", INK, 1.5) + p(
        "M47 93L76 95L79 118H40Z", "#d3d9d4", INK, 1.5
    )
    body += p(
        "M45 35L55 33M46 44L57 43M62 30H72M62 41H72M78 37L88 39M76 47L85 49M93 53L101 56",
        "none",
        "#516775",
        2,
    )
    body += (
        e(46, 79, 4, 4, "#e1e3d8", INK, 1)
        + e(78, 79, 4, 4, "#e1e3d8", INK, 1)
        + p("M57 95L60 118", "none", "#5c7481", 2)
    )
    return body


def watch():
    body = (
        e(64, 72, 41, 44, "#a7b9c4", INK, 2)
        + e(64, 72, 34, 36, "#d4dace", INK, 1.5)
        + e(64, 72, 29, 31, "#eeead7", INK, 1)
    )
    body += r(54, 17, 20, 12, "#a7b9c4", 3, INK) + e(
        64, 12, 12, 9, "none", "#a7b9c4", 4
    )
    for i in range(12):
        a = i * math.tau / 12
        body += p(
            f"M{64+25*math.sin(a):.2f} {72+27*math.cos(a):.2f}l{3*math.sin(a):.2f} {3*math.cos(a):.2f}",
            "none",
            INK,
            1,
        )
    body += p("M64 51V73L80 80", "none", INK, 2.5) + p(
        "M32 109Q24 124 9 116", "none", "#a7b9c4", 3
    )
    return body


def flamel():
    body = p("M55 15H73V38H96V55H73V105H55V55H32V38H55Z", "#a84240", INK, 1.5)
    body += p(
        "M31 81Q101 89 87 64Q77 51 42 67Q20 76 43 95Q76 109 89 91", "none", "#bd5b4e", 7
    )
    body += p(
        "M23 14L42 19L55 31L40 31ZM105 14L86 19L73 31L88 31Z", "#d0ad61", INK, 1.5
    ) + p("M53 8L59 1L64 7L69 1L75 8L71 15H57Z", "#d0ad61", INK, 1.5)
    return body


def seal(color="#b64d45"):
    body = e(64, 64, 50, 50, "none", color, 3) + e(64, 64, 43, 43, "none", color, 1.5)
    body += p("M64 14L107 89H21ZM64 114L21 39H107Z", "none", color, 2)
    body += e(64, 64, 19, 19, "none", color, 2)
    return body


def arrow():
    return (
        p("M12 68L99 18L106 27L21 77Z", "#c1a16e", INK, 2)
        + p("M92 24L112 4L117 30Z", "#c8d7cf", INK, 1.5)
        + p("M14 67L6 49L25 57L29 77L16 93Z", "#a95044", INK, 1.5)
    )


def gem(fill):
    return p("M47 8H81L107 40L79 118H49L22 40Z", fill, INK, 2) + p(
        "M47 8L39 40L49 118M81 8L90 40L79 118M22 40H107M39 40L65 18L90 40L64 101Z",
        "none",
        "#e9eed3",
        2,
    )


def sea_chart():
    body = p(
        "M24 17Q61 8 108 23L101 111Q63 103 22 116L27 30L13 31Q8 13 24 17Z",
        "#e2d0a2",
        INK,
        2,
    )
    body += p("M26 31L97 29M27 99L95 96", "none", "#ad936a", 1.5)
    body += p(
        "M42 44L57 38L65 51L55 60L37 56ZM75 68L90 65L94 81L78 86Z", "#7d9c7a", INK, 1
    )
    body += p("M46 83Q70 97 81 80M44 76L50 85L39 89", "none", "#a95340", 2)
    body += p("M82 39V53M75 46H89", "none", "#5d7370", 1.5)
    return body


def picto_box():
    body = p("M18 37L104 26L119 46V105L29 117L12 98V47Z", "#a97845", INK, 2)
    body += p("M29 49L116 38M29 49V116L14 100", "none", "#ebc17d", 3)
    body += (
        r(33, 22, 36, 17, "#704e3a", 3, INK)
        + e(69, 76, 27, 27, "#4c4c40", INK, 2)
        + e(69, 76, 19, 19, "#8ca6a0", INK, 2)
        + e(69, 76, 10, 11, "#3c5c66", INK, 1)
    )
    body += r(93, 47, 15, 12, "#ded9ac", 2, INK) + p("M18 58V84", "none", "#5c4936", 3)
    return body


def bottle():
    body = p(
        "M49 12H75V39Q99 51 96 101Q94 121 64 122Q31 121 30 101Q25 54 49 39Z",
        "#8fb3a1",
        INK,
        2,
    )
    body += r(46, 6, 32, 14, "#a37f54", 2, INK) + p(
        "M41 60Q60 48 84 59L87 104Q62 116 38 103Z", "#c0d3b3", "none", 0
    )
    body += p("M52 50L76 54L72 104L49 100Z", "#e7d6a8", INK, 1.5) + p(
        "M57 62L69 65M55 74L68 77M54 86L65 89", "none", "#8b7957", 1.5
    )
    return body


def royal_present():
    body = p("M13 38L65 19L115 38V104L64 124L13 103Z", "#d67da5", INK, 2)
    body += p("M13 38L64 58L115 38M64 58V124", "none", "#864e84", 2) + p(
        "M36 29L87 49V113L75 118V53L25 34Z", "#e6ce7d", INK, 1
    )
    body += p("M89 29L39 49V113L50 118V53L101 34Z", "#e6ce7d", INK, 1)
    body += p("M64 24Q33 30 39 8Q53 1 64 24Q77 0 91 11Q94 31 64 24Z", "#e5cc75", INK, 2)
    return body


def stereo():
    body = (
        r(8, 44, 112, 66, "#72b1ba", 5, INK)
        + p("M32 43V25H96V43", "none", INK, 4)
        + r(39, 56, 49, 31, "#d8d6aa", 2, INK)
    )
    body += (
        e(25, 78, 13, 20, "#5f758c", INK, 1)
        + e(103, 78, 13, 20, "#5f758c", INK, 1)
        + e(25, 78, 6, 10, "#b6c9bc")
        + e(103, 78, 6, 10, "#b6c9bc")
    )
    body += p("M45 66H82M47 78H55M69 78H79", "none", "#677789", 2) + p(
        "M46 96H51M60 96H65M74 96H79", "none", "#e8d18a", 3
    )
    return body


def portrait():
    body = p("M12 13L116 10L119 115L9 118Z", "#be9a4e", INK, 2) + r(
        19, 21, 91, 87, "#544b66", 4, "#e4c77b", 3
    )
    body += g(boo(), 30, 28, 0.58) + p(
        "M14 16L24 28M113 14L104 28M14 115L25 102M113 114L103 101", "none", "#e3c77f", 3
    )
    return body


def ghost_key():
    body = (
        e(65, 31, 24, 23, "#b69a53", INK, 2)
        + e(65, 30, 12, 11, "#393d4b", INK, 1)
        + p("M58 51H72V119H52V106H60V91H52V78H60Z", "#c3a663", INK, 2)
    )
    body += p("M62 57V108", "none", "#e0c887", 2)
    return body


def dossier():
    body = p("M12 20H53L64 31L117 27V112L11 118Z", "#ab8858", INK, 2) + p(
        "M20 40L109 35L107 105L20 113Z", "#e1d4ae", INK, 1
    )
    body += p("M28 53H67M29 60H71M29 69H64M26 96H94", "none", "#6c6450", 2)
    body += (
        r(76, 47, 27, 35, "#a6b7af", 0, INK, 1)
        + e(88, 57, 6, 7, "#555f64")
        + p("M79 78Q89 61 100 77Z", "#555f64", "none", 0)
    )
    body += p("M55 43V20Q63 12 68 21V48", "none", "#b8b9a8", 2)
    return body


def headphones():
    body = p("M24 73V53Q24 6 64 9Q105 7 105 54V74", "none", INK, 12) + p(
        "M24 53Q25 13 64 14Q102 13 103 53", "none", "#db994a", 5
    )
    body += (
        r(11, 57, 26, 50, "#d79441", 7, INK)
        + r(91, 57, 26, 50, "#d79441", 7, INK)
        + r(22, 61, 12, 42, "#373b40", 4)
        + r(94, 61, 12, 42, "#373b40", 4)
    )
    body += p("M107 107Q98 125 78 117", "none", INK, 2)
    return body


def school_bag():
    body = (
        p("M14 43L112 38L121 106L17 116Z", "#41474d", INK, 2)
        + p("M44 40L46 21L79 18L86 40", "none", INK, 6)
        + p("M18 48L66 72L115 44V66L67 90L19 69Z", "#535a62", INK, 2)
    )
    body += r(59, 73, 16, 18, "#b6b79f", 2, INK) + p(
        "M22 99L52 97M86 94L111 92", "none", "#838c8d", 2
    )
    return body


def scroll():
    body = p("M29 14L102 22L97 110L24 101Z", "#dcd3b2", INK, 2) + p(
        "M22 6L111 15L109 30L21 21ZM17 95L105 106L103 121L16 110Z", "#975e43", INK, 2
    )
    body += p(
        "M39 35L49 38L43 49L56 51M72 42L85 40L77 53L83 61M35 62L49 65L39 81M66 73L80 69L83 90L65 88",
        "none",
        "#575b45",
        3,
    )
    body += p("M28 23L33 94", "none", "#c2b68e", 1)
    return body


def inkstone():
    body = p("M18 43L95 23L115 44L99 109L24 123L8 104Z", "#686b5c", INK, 2) + p(
        "M18 43L33 58L113 44M33 58L24 123", "none", "#9b9c83", 2
    )
    body += e(69, 76, 25, 20, "#313a36", INK, 1) + p(
        "M47 75Q60 63 78 70", "none", "#859083", 2
    )
    body += p("M29 36L47 7L76 16L60 46Z", "#b08450", INK, 2) + p(
        "M45 18L64 24", "none", "#d9c391", 3
    )
    return body


def radio():
    body = p(
        "M16 53Q9 17 64 17Q119 17 113 53L121 99Q62 122 8 99Z", "#d9ded5", INK, 2
    ) + p("M36 23Q64 10 92 23V39H36Z", "#53666d", INK, 2)
    body += r(32, 53, 65, 26, "#677b81", 7, INK) + p(
        "M39 59H90M39 65H90M39 71H90", "none", "#a1b9b8", 2
    )
    body += (
        e(28, 92, 6, 6, "#395361", INK, 1)
        + e(100, 91, 6, 6, "#9fae9f", INK, 1)
        + r(45, 88, 38, 9, "#c3b682", 2, INK)
    )
    return body


def security_camera():
    body = p("M33 9L37 33L53 44", "none", "#748c94", 8) + p(
        "M20 43L78 24L113 42L100 82L39 105L13 81Z", "#d7dfd7", INK, 2
    )
    body += (
        p("M39 62L99 43L100 82L39 105Z", "#516571", INK, 2)
        + e(68, 75, 14, 18, "#2d3d4c", INK, 1)
        + e(68, 75, 6, 8, "#a65146")
    )
    body += p("M21 50L45 42M20 57L37 51", "none", "#91a5a7", 2)
    return body


def clipboard():
    body = (
        p("M23 13H105V120H23Z", "#6d838b", INK, 2)
        + r(29, 20, 70, 93, "#e3e5d5", 1, INK)
        + r(48, 6, 35, 20, "#99adae", 3, INK)
    )
    body += p("M40 46H86M40 55H73M40 94H89M40 103H81", "none", "#7a9293", 2) + g(
        portal_pair(), 50, 63, 0.25
    )
    return body


def research():
    body = p("M17 14L101 10L112 107L28 120Z", "#bda67c", INK, 2) + p(
        "M28 21L95 19L103 98L35 107Z", "#e1d6b7", INK, 1
    )
    body += g(seal("#866746"), 40, 35, 0.4) + p(
        "M38 29L85 26M40 83L92 78M41 90L83 86", "none", "#756951", 1.5
    )
    body += p("M20 52L106 43L109 61L23 70Z", "#8d554b", INK, 2)
    return body


def wrench():
    body = p(
        "M34 8L49 28L67 29L83 8Q101 31 79 50L73 54L80 112L55 119L50 59Q19 52 25 29Z",
        "#a9b9bf",
        INK,
        2,
    )
    body += p("M57 63L64 105", "none", "#e0e0d1", 3) + e(
        67, 108, 5, 5, "#536c79", INK, 1
    )
    return body


def military_record():
    body = (
        p("M17 10H100V119H17Z", "#c6ba9c", INK, 2)
        + r(25, 21, 67, 40, "#6a8a97", 1, INK)
        + g(alphonse(), 43, 22, 0.3)
    )
    body += p("M29 76H85M29 86H85M29 96H67M29 106H77", "none", "#69654f", 2)
    body += e(83, 104, 11, 11, "#a64a41", INK, 1) + p(
        "M80 97L87 107M87 97L80 107", "none", "#d3b58a", 1.5
    )
    return body


def objects(theme):
    """Sixteen deliberately selected illustrations, in the native role order."""
    if theme == "great-sea":
        return [
            chest(),
            sword(),
            tuner(),
            baton(),
            picto_box(),
            sea_chart(),
            sea_chart(),
            picto_box(),
            bottle(),
            tuner(),
            chest(),
            arrow(),
            baton(),
            picto_box(),
            bottle(),
            lion(),
        ]
    if theme == "royal-cosmos":
        return [
            katamari(),
            prince(),
            cousin(),
            stereo(),
            royal_present(),
            royal_present(),
            royal_present(),
            cousin(),
            katamari(),
            king(),
            royal_present(),
            prince(),
            king(),
            cousin(),
            stereo(),
            prince(),
        ]
    if theme == "egadd-lab":
        return [
            poltergust(),
            boo(),
            horror(),
            boo(),
            horror(),
            portrait(),
            portrait(),
            portrait(),
            ghost_key(),
            poltergust(),
            portrait(),
            ghost_key(),
            egadd(),
            horror(),
            boo(),
            egadd(),
        ]
    if theme == "midnight-channel":
        return [
            dossier(),
            tarot(),
            glasses(),
            headphones(),
            television(),
            school_bag(),
            dossier(),
            television(),
            tarot(),
            glasses(),
            school_bag(),
            tarot(),
            teddie(),
            glasses(),
            dossier(),
            television(),
        ]
    if theme == "celestial-brush":
        return [
            scroll(),
            amaterasu(),
            issun(),
            brush(),
            reflector(),
            scroll(),
            scroll(),
            reflector(),
            gem("#a5b482"),
            inkstone(),
            scroll(),
            brush(),
            reflector(),
            amaterasu(),
            issun(),
            amaterasu(),
        ]
    if theme == "aperture-chamber":
        return [
            cube(),
            portal_gun(),
            wheatley(),
            radio(),
            turret(),
            clipboard(),
            clipboard(),
            security_camera(),
            cube(),
            portal_gun(),
            cube(),
            portal_pair(),
            wheatley(),
            security_camera(),
            wheatley(),
            portal_pair(),
        ]
    if theme == "state-alchemist":
        return [
            watch(),
            automail(),
            alphonse(),
            flamel(),
            seal(),
            research(),
            military_record(),
            military_record(),
            gem("#a7473f"),
            wrench(),
            research(),
            flamel(),
            seal(),
            watch(),
            military_record(),
            flamel(),
        ]
    raise ValueError(theme)


def atlas(theme):
    return "".join(icon_cell(drawing, i) for i, drawing in enumerate(objects(theme)))
