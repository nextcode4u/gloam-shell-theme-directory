# SPDX-License-Identifier: GPL-3.0-or-later
"""Original editable Soul Eater fan-art, designed before native-size reduction.

The moon follows the supplied visual reference's facial structure. No reference
bitmap is embedded. Gradients, inkwork and texture are baked during authoring.
"""
import math

INK = "#101014"
BONE = "#f8f0d6"
RED = "#a80e24"


def shape(d, fill, stroke=INK, width=4):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def ellipse(x, y, rx, ry, fill, stroke="none", width=2):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def group(body, x=0, y=0, scale=1):
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'


def moon(tag="moon"):
    outline = (
        "M416 18C242 -17 75 80 36 249C-17 416 60 581 213 645"
        "C371 711 554 632 627 492C657 434 670 371 664 303"
        "C651 377 619 431 568 459L547 444C524 467 489 469 466 452"
        "C456 443 455 429 449 419L422 428C392 445 352 449 339 430"
        "C327 411 340 388 362 381C425 362 493 305 562 215"
        "C484 288 418 322 351 320C275 316 250 272 263 202"
        "C275 122 327 49 416 18Z"
    )
    defs = f"""<defs>
<radialGradient id="{tag}-gold" cx="43%" cy="39%" r="70%"><stop offset="0" stop-color="#fff377"/><stop offset=".38" stop-color="#f6d83e"/><stop offset=".75" stop-color="#d0a725"/><stop offset="1" stop-color="#64532a"/></radialGradient>
<linearGradient id="{tag}-ivory" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#9a957f"/><stop offset=".25" stop-color="#fffdf0"/><stop offset=".8" stop-color="#fff8e5"/><stop offset="1" stop-color="#a6a08b"/></linearGradient>
<linearGradient id="{tag}-blood"><stop stop-color="#650417"/><stop offset=".55" stop-color="#c4192e"/><stop offset="1" stop-color="#740718"/></linearGradient>
<clipPath id="{tag}-cut"><path d="{outline}"/></clipPath>
</defs>"""
    body = defs + shape(outline, f"url(#{tag}-gold)", width=7)
    body += f'<g clip-path="url(#{tag}-cut)">'
    # Broad painted shadow planes and irregular craters, rather than a flat disk.
    body += (
        '<g opacity=".26">'
        + shape(
            "M416 18C234 63 162 234 200 401C247 557 394 643 555 578C411 715 186 685 77 497C-7 348 49 137 211 52Z",
            "#8e7c27",
            "none",
            0,
        )
        + "</g>"
    )
    body += (
        '<g opacity=".40">'
        + shape(
            "M400 22C236 91 203 234 253 365C282 424 340 470 397 479C253 498 159 339 190 204C221 94 310 30 400 22Z",
            "#e9ce34",
            "none",
            0,
        )
        + "</g>"
    )
    body += (
        '<g opacity=".44">'
        + shape(
            "M57 247C29 384 97 544 211 594C364 669 540 592 610 481C553 629 360 690 214 632C66 570 12 405 57 247Z",
            "#b19827",
            "none",
            0,
        )
        + "</g>"
    )
    patches = [
        (89, 268, 15, 30),
        (120, 192, 12, 23),
        (144, 451, 17, 29),
        (94, 360, 10, 27),
        (170, 536, 21, 15),
        (249, 604, 30, 13),
        (367, 591, 22, 17),
        (536, 463, 11, 20),
        (113, 302, 14, 8),
        (184, 216, 17, 24),
        (278, 100, 14, 21),
        (151, 134, 13, 20),
    ]
    for i, (x, y, rx, ry) in enumerate(patches):
        body += (
            f'<g opacity="{.11 + (i%3)*.045}">'
            + ellipse(x, y, rx, ry, "#514c27")
            + "</g>"
        )
    # Irregular low-opacity brush flecks stay inside the silhouette.
    for i in range(74):
        x = 31 + (i * 83) % 620
        y = 42 + (i * 113) % 593
        body += (
            f'<g opacity=".09">'
            + shape(f"M{x} {y}q8 -6 12 1t-7 8q-9 1 -5 -9Z", "#3a4124", "none", 0)
            + "</g>"
        )
    body += "</g>"
    # Oversized black eye, with an uneven radiating socket ring.
    body += ellipse(220, 326, 67, 70, "#bfaa36")
    for i in range(15):
        a = i * math.tau / 15
        x, y = 220 + 70 * math.cos(a), 326 + 73 * math.sin(a)
        dx, dy = math.cos(a) * 17, math.sin(a) * 17
        body += shape(
            f"M{x:.1f} {y:.1f}q{-dy*.35:.1f} {dx*.35:.1f} {-dx:.1f} {-dy:.1f}",
            "none",
            "#877b2c",
            4,
        )
    body += ellipse(220, 326, 55, 57, "#10120c", "#e6d44e", 4)
    body += ellipse(220, 326, 18, 19, "#ffffef") + ellipse(221, 326, 5, 6, INK)
    body += shape(
        "M155 264Q165 283 181 279M206 246Q204 267 218 267M248 253Q242 276 256 278",
        "none",
        "#938132",
        7,
    )
    # The nose projects over the upper lip, with a rounded highlight and a point.
    body += shape(
        "M363 382Q334 378 328 404Q322 434 353 440Q375 443 395 433L449 416Q450 408 443 411L402 422Q376 423 372 401Z",
        "#e5c63a",
        "none",
        0,
    )
    body += shape(
        "M347 390Q332 401 340 418Q353 434 377 419L369 397Z", "#f7e46d", "none", 0
    )
    body += shape("M343 384Q321 398 329 421Q334 439 355 440", "none", INK, 4)
    # One broad grin with curved upper/lower tooth boundaries and large teeth.
    mouth = "M89 352C128 433 303 510 447 450L484 474C456 565 381 633 283 628C168 607 100 498 83 414Q77 376 89 352Z"
    body += shape(mouth, f"url(#{tag}-ivory)", INK, 7)
    body += shape("M99 411C168 493 348 562 471 495", "none", INK, 6)

    def cubic(points, t):
        return tuple(
            sum(
                ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t**3)[i]
                * point[axis]
                for i, point in enumerate(points)
            )
            for axis in (0, 1)
        )

    upper = ((89, 352), (128, 433), (303, 510), (447, 450))
    middle = ((99, 411), (168, 493), (348, 562), (471, 495))
    lower_left = ((83, 414), (100, 498), (168, 607), (283, 628))
    lower_right = ((283, 628), (381, 633), (456, 565), (484, 474))
    for t in (0.13, 0.28, 0.43, 0.58, 0.73, 0.88):
        a, b = cubic(upper, t), cubic(middle, t)
        body += shape(
            f"M{a[0]:.2f} {a[1]:.2f}Q{a[0]-5:.2f} {(a[1]+b[1])/2:.2f} {b[0]:.2f} {b[1]:.2f}",
            "none",
            INK,
            5,
        )
    for t in (0.17, 0.35, 0.53, 0.71, 0.87):
        a = cubic(middle, t)
        b = (
            cubic(lower_left, t / 0.6)
            if t < 0.6
            else cubic(lower_right, (t - 0.6) / 0.4)
        )
        body += shape(
            f"M{a[0]:.2f} {a[1]:.2f}Q{b[0]-8:.2f} {(a[1]+b[1])/2:.2f} {b[0]:.2f} {b[1]:.2f}",
            "none",
            INK,
            5,
        )
    body += shape(
        "M92 379Q91 414 108 439L137 451L136 468L109 481Q120 520 114 561Q112 587 100 584Q86 582 94 558L97 527Q83 499 83 461Q76 443 81 423Z",
        f"url(#{tag}-blood)",
        INK,
        4,
    )
    body += shape(
        "M237 548Q252 564 279 551Q300 543 292 567L279 592L292 631Q295 647 284 647Q274 646 278 633L263 598L253 579Z",
        f"url(#{tag}-blood)",
        INK,
        3,
    )
    body += shape(
        "M185 596L199 603L202 658Q202 683 191 683Q179 682 188 660Z",
        f"url(#{tag}-blood)",
        INK,
        3,
    )
    body += shape("M99 473Q103 506 103 543M251 553L268 558", "none", "#e46964", 3)
    body += shape(
        "M54 296Q42 308 47 327M143 605Q153 602 161 613Q169 627 158 627Z",
        "#4e4926",
        INK,
        3,
    )
    return body


def death_mask():
    body = shape(
        "M19 47Q18 18 44 15Q64 2 86 15Q113 18 110 48L105 82L90 111L80 88L64 121L49 90L35 112L24 80Z",
        BONE,
        INK,
        4,
    )
    body += shape(
        "M34 42Q42 27 53 39L52 61Q40 69 33 56ZM75 39Q84 26 96 40L97 55Q88 68 76 61ZM62 64Q69 60 74 68L71 81L60 81L57 70Z",
        INK,
        INK,
        1,
    )
    body += shape("M28 78L37 89M97 77L89 89", "none", "#bcb6a3", 3)
    return body


def scythe():
    body = shape("M61 123L57 32", "none", INK, 8)
    body += shape(
        "M56 35C78 9 112 16 124 48C104 29 83 33 74 58C91 40 111 50 120 63C108 37 87 46 79 66L69 56Z",
        BONE,
        INK,
        3,
    )
    body += shape("M48 28H78V47H48Z", "#c32c37", INK, 2)
    body += ellipse(63, 37, 10, 6, BONE, INK, 1.5) + ellipse(
        63, 37, 3, 5, "#e39c32", INK, 1
    )
    body += shape("M58 56L64 56M59 72L66 72M60 90L67 90", "none", "#c7c2b4", 2)
    return body


def blair_hat():
    return (
        shape("M6 99Q61 121 123 96L92 82Q83 32 57 5Q55 37 36 78Z", "#623677", INK, 4)
        + shape("M36 77Q63 88 92 79L96 91Q63 101 31 89Z", "#be7637", INK, 2)
        + ellipse(64, 87, 8, 6, "#e9bc4c", INK, 2)
    )


def soul():
    body = shape(
        "M22 60L10 35L30 39L27 13L45 24L54 3L69 23L91 9L94 30L119 26L106 50L111 75L97 101L65 117L34 101Z",
        "#e8e6d9",
        INK,
        3,
    )
    body += shape("M27 43L108 40L109 60L30 64Z", "#2c2b34", INK, 2)
    body += shape("M35 67Q61 61 99 66L94 95Q65 114 39 94Z", "#d8af91", INK, 2)
    body += shape("M40 70L56 74L49 83ZM77 74L94 69L86 83Z", "#bc2d39", INK, 1)
    body += shape("M43 92Q67 103 91 89L83 102L51 105Z", BONE, INK, 2)
    body += shape("M51 94L57 102L63 96L70 104L77 94L82 100", "none", INK, 2)
    return body


def soul_orb():
    return (
        shape(
            "M63 7Q69 29 91 33Q110 45 108 73Q104 109 66 119Q25 109 20 76Q17 46 43 36Q62 27 63 7Z",
            "#69c9d2",
            INK,
            3,
        )
        + ellipse(48, 69, 6, 11, INK)
        + ellipse(80, 69, 6, 11, INK)
        + shape("M49 93Q64 104 80 92", "none", INK, 3)
    )


def pumpkin():
    return (
        shape("M57 9L77 12L70 32L57 29Z", "#5e6951", INK, 2)
        + shape(
            "M20 48Q29 23 64 32Q101 20 113 53Q126 97 84 114Q65 121 44 112Q2 100 20 48Z",
            "#d57536",
            INK,
            3,
        )
        + shape(
            "M43 43Q29 76 45 106M68 37Q80 76 65 116M89 43Q107 76 87 108",
            "none",
            "#a5482d",
            2,
        )
        + shape(
            "M32 66L51 55L50 74ZM78 55L99 66L79 74ZM54 83L67 73L77 86ZM32 86L46 95L57 89L68 101L80 90L96 85L89 103L67 110L43 103Z",
            INK,
            INK,
            1,
        )
    )


def coffin():
    return (
        shape("M38 8H89L111 36L93 117H34L16 35Z", "#292335", INK, 3)
        + shape("M42 16H84L101 37L87 109H40L25 37Z", "#493b51", "#b1a28b", 2)
        + shape("M64 32V86M45 50H83", "none", "#d3bf91", 7)
        + ellipse(87, 71, 3, 5, "#9d2938")
    )


def book():
    return (
        shape("M21 12L102 19L109 114L28 119L16 105Z", "#6d2636", INK, 3)
        + shape("M29 19L94 25L99 106L34 111Z", "#302534", "#be9e75", 2)
        + group(death_mask(), 43, 40, 0.35)
        + shape("M22 17L30 111M34 31L93 36", "none", "#ccad7c", 3)
    )


def camera():
    return (
        shape("M15 34H110V109H15Z", "#37313f", INK, 3)
        + shape("M28 23H58V35H28Z", "#897d78", INK, 2)
        + ellipse(67, 72, 31, 29, "#c4b9a3", INK, 3)
        + ellipse(67, 72, 23, 22, "#4c4b60", INK, 2)
        + ellipse(64, 69, 12, 13, "#c2d4cd")
        + ellipse(83, 84, 5, 5, "#ba3d42")
        + shape("M92 43H104", "none", "#e2cf98", 3)
    )


def music():
    body = shape("M20 106V29H113V106Z", "#211e2a", INK, 3) + shape(
        "M26 35H106V95H26Z", BONE, INK, 1
    )
    for x in [36, 49, 62, 75, 88]:
        body += shape(f"M{x} 36V94", "none", "#9b9588", 1)
    for x in [33, 46, 72, 85, 98]:
        body += shape(f"M{x} 36V69h7V36Z", INK, INK, 1)
    body += shape("M18 103H115V116H18Z", "#982837", INK, 2)
    return body


def icon_atlas():
    # Every cell is an authored story object or a purpose-made functional symbol.
    cells = [
        moon("atlas-moon"),
        scythe(),
        soul(),
        music(),
        camera(),
        book(),
        book(),
        group(death_mask(), 12, 10, 0.82),
        coffin(),
        blair_hat(),
        pumpkin(),
        soul_orb(),
        death_mask(),
        camera(),
        soul_orb(),
        moon("atlas-home"),
    ]
    body = ""
    for i, item in enumerate(cells):
        art = group(item, 3, 1, 0.18) if i in (0, 15) else group(item, 5, 4, 0.92)
        if i == 6:
            art = (
                shape("M25 10H88L110 34V118H25Z", BONE, INK, 3)
                + shape("M39 49H95M39 66H95M39 83H82", "none", "#6e5965", 4)
                + group(death_mask(), 49, 84, 0.24)
            )
        elif i == 7:
            art = (
                shape("M8 12H118V117H8Z", "#5c4957", INK, 3)
                + shape("M17 22H108V107H17Z", "#221d32", "#d1b570", 2)
                + group(moon("atlas-photo"), 30, 29, 0.11)
            )
        elif i == 4:
            art = (
                shape("M14 39H89V105H14Z", "#392e3d", INK, 3)
                + shape("M89 53L118 39V105L89 88Z", "#a14149", INK, 3)
                + ellipse(34, 25, 17, 17, BONE, INK, 3)
                + ellipse(73, 25, 17, 17, BONE, INK, 3)
            )
        body += group(art, i % 4 * 128, i // 4 * 128)
    return body


def tower(x, base, width, height, tint, red=False):
    top = base - height
    body = shape(
        f"M{x} {base}L{x+2} {top}L{x+width} {top-5}L{x+width-2} {base}Z",
        tint,
        "#121522",
        0.9,
    )
    body += shape(
        f"M{x-4} {top+1}L{x+width*.42} {top-21}L{x+width+5} {top-5}Z",
        "#843b50" if red else "#20243c",
        "#151522",
        1,
    )
    body += shape(
        f"M{x+2} {top+5}L{x+width*.35} {top+1}L{x+width*.3} {base}L{x} {base}Z",
        "#23263b",
        "none",
        0,
    )
    for floor, y in enumerate(range(round(top + 11), round(base - 7), 13)):
        for col in range(2 if width > 19 else 1):
            a = x + 5 + col * 8
            body += shape(
                f"M{a} {y}l5 -1v8l-5 1Z",
                "#d5a45d" if (floor + col) % 3 else "#6e7188",
                "#191b2a",
                0.6,
            )
    return body


def stone_skull(x, y, scale):
    """A rounded stone facade: recessed eyes and an arched doorway, not a mask."""
    body = shape("M11 47Q6 12 34 7Q63 -1 79 25L83 83H7Z", "#77828e", "#202638", 2)
    body += shape("M17 45Q13 17 35 12Q22 34 27 59L22 83H8Z", "#4d586b", "none", 0)
    body += shape("M34 10Q64 3 74 28Q47 14 34 10Z", "#9da5a6", "none", 0)
    body += ellipse(29, 31, 11, 8, "#232c3b", "#a0aaae", 1.2)
    body += ellipse(57, 28, 10, 9, "#232c3b", "#a0aaae", 1.2)
    body += shape("M36 43L46 39L53 47L47 55L36 54Z", "#30394a", "none", 0)
    body += shape(
        "M27 83L31 64Q34 49 43 52Q55 55 58 69L61 83Z", "#1c2231", "#a5a6a6", 1.5
    )
    body += shape("M18 56L23 52M64 57L72 61M17 74L20 78", "none", "#b2acac", 1.2)
    return group(body, x, y, scale)


def academy(x, y, scale):
    # The academy rises in terraces with monumental skull facades. Red roofs
    # punctuate the cold stone; the summit has skeletal arms and little flames.
    body = shape(
        "M0 128V100L11 94V77L24 70V58L36 51V40L48 33V24L64 16H84L96 29V41L108 51V67L121 75V96L137 102V128Z",
        "#303a51",
        "#151b2c",
        2,
    )
    tiers = [
        (6, 106, 126, 20),
        (18, 87, 104, 22),
        (30, 66, 81, 24),
        (43, 46, 59, 24),
        (55, 29, 34, 22),
        (65, 13, 21, 19),
    ]
    for i, (a, b, w, h) in enumerate(tiers):
        body += shape(
            f"M{a} {b}l{w} -5v{h}l{-w} 5Z",
            ["#566279", "#45536b", "#677084"][i % 3],
            "#192237",
            1.3,
        )
        body += shape(f"M{a} {b}l5 -3v{h}l-5 3Z", "#8a90a0", "none", 0)
        body += shape(f"M{a} {b+h-3}l{w} -5", "none", "#202a40", 1.5)
        for j in range(max(1, w // 12)):
            xx = a + 7 + j * 12
            body += shape(f"M{xx} {b+3}l4 -1v7l-4 1Z", "#1a2436", "#9aa0a9", 0.65)
    for a, b, w, h in [
        (0, 124, 15, 45),
        (21, 108, 12, 42),
        (39, 91, 11, 40),
        (94, 90, 12, 42),
        (112, 112, 14, 48),
        (127, 127, 13, 42),
    ]:
        body += tower(a, b, w, h, "#59677f", True)
    body += (
        stone_skull(1, 84, 0.47)
        + stone_skull(60, 68, 0.76)
        + stone_skull(109, 97, 0.44)
    )
    body += shape("M69 129H111M72 134H107M75 139H104", "none", "#a2a0a5", 1.3)
    body += shape("M65 25L50 17L45 5M87 23L102 12L106 1", "none", "#929aa4", 3)
    body += shape(
        "M46 5L40 0M46 5L43 -3M106 1L113 -4M106 1L108 -6", "none", "#c1b9b1", 1.5
    )
    body += shape("M40 0Q32 -7 39 -17Q39 -9 44 -7Q49 -3 44 1Z", "#ec9c45", "none", 0)
    body += shape(
        "M108 -4Q101 -11 109 -20Q108 -12 114 -10Q118 -7 113 -3Z", "#ec9c45", "none", 0
    )
    for a in (68, 74, 81):
        body += shape(f"M{a} 13l2 -11 2 10Z", "#788598", "#192237", 0.6)
    return group(body, x, y, scale)


def scene(lower=False):
    # Inky, torn cloud bands frame the moon without covering its face.
    body = (
        '<defs><linearGradient id="sky-'
        + str(int(lower))
        + '" x2="0" y2="1"><stop stop-color="#19152f"/><stop offset=".62" stop-color="#383152"/><stop offset="1" stop-color="#61516c"/></linearGradient></defs>'
    )
    body += f'<rect width="256" height="192" fill="url(#sky-{int(lower)})"/>'
    clouds = [
        ("M-10 9Q39 24 79 10L70 18L90 16L80 22Q33 32 -10 14Z", "#171929"),
        ("M-12 51Q38 70 112 54L105 60L127 57L118 64Q41 78 -12 61Z", "#202036"),
        ("M173 0Q211 18 269 7V16L241 12L247 18Q211 17 173 0Z", "#202033"),
        ("M76 92Q131 82 172 90L166 95L188 96L179 101Q127 91 76 96Z", "#28243b"),
    ]
    for contour, fill in clouds:
        body += shape(contour, fill, "none", 0)
    # Distant roof ridges, kept irregular rather than a row of identical boxes.
    body += shape(
        "M0 128L16 110L28 119L41 100L57 116L76 95L92 113L111 99L130 115L149 97L166 112L181 91L199 108L215 99L234 112L256 90V192H0Z",
        "#38364f",
        "none",
        0,
    )
    if not lower:
        body += group(moon("sky-moon"), 150, 23, 0.138)
        body += academy(11, 67, 0.75)
        for x, b, w, h, c, r in [
            (-3, 191, 26, 68, "#777086", True),
            (224, 193, 30, 57, "#5b526d", True),
            (5, 199, 19, 41, "#a18b95", False),
            (204, 196, 24, 46, "#938594", False),
        ]:
            body += tower(x, b, w, h, c, r)
        body += shape("M0 182Q84 155 156 178T256 168V192H0Z", "#2c2a3f", "none", 0)
    else:
        body += shape("M0 192L100 115L212 122L256 192Z", "#8a7785", "#423c55", 1)
        for y in (134, 150, 168, 187):
            body += shape(
                f"M{max(0,100-(y-115)*1.5):.1f} {y}H256", "none", "#afa0a4", 1
            )
        for x in (-20, 35, 99, 171, 245):
            body += shape(f"M{x} 192L148 118", "none", "#584c65", 1)
        body += academy(92, 44, 1.16)
        body += tower(-13, 202, 38, 130, "#8c8190", True) + tower(
            15, 202, 25, 83, "#635c75", False
        )
        # Black iron fence and warm windows anchor the foreground.
        for x in range(0, 256, 16):
            body += shape(f"M{x} 176V188", "none", "#282336", 2)
            body += shape(f"M{x-3} 177L{x} 171L{x+3} 177Z", "#282336", "none", 0)
        body += shape("M0 183H256", "none", "#282336", 2)
    return body
