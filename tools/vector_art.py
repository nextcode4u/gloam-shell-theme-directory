# SPDX-License-Identifier: GPL-3.0-or-later
"""Small SVG authoring primitives. No renderer or optional dependency at import."""


def shape(d, fill, stroke="#101014", width=4):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def ellipse(x, y, rx, ry, fill, stroke="none", width=2):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def rect(x, y, width, height, fill, radius=0, stroke="none", line=2):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{line}"/>'


def group(body, x=0, y=0, scale=1):
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'


def icon_cell(drawing, index):
    """Leave export overscan around strokes, including a character's hair tuft.

    Native cropping removes this margin. Keeping it in the master prevents an
    adjacent row/column from inheriting another object's antialiased pixels.
    """
    return group(group(drawing, 8, 8, 0.875), index % 4 * 128, index // 4 * 128)
