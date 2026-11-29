#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable original vector scenes and named-object icon masters.

CairoSVG is used only to export retained production PNGs. Runtime packs do
not parse SVG. Two generated panorama masters are retained independently.
"""
import argparse
import html
from lore_assets import ROOT, SPECS
from vector_art import group


def svg(body, w, h, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*4}" height="{h*4}" viewBox="0 0 {w} {h}"><title>{html.escape(title)}</title><desc>Original editable fan-art interpretation; underlying franchise rights remain reserved.</desc>{body}</svg>\n'


def icons(theme):
    if theme == "death-city":
        from death_city_art import icon_atlas

        return svg(icon_atlas(), 512, 512, "Death City: redrawn story objects")
    if theme == "bikini-bottom":
        from bikini_bottom_art import atlas

        body = atlas()
    else:
        from fandom_objects import atlas

        body = atlas(theme)
    return svg(
        body, 512, 512, SPECS[theme]["name"] + " reference-informed object icons"
    )


def scene(theme, lower=False):
    if theme == "death-city":
        from death_city_art import scene as draw
    elif theme == "bikini-bottom":
        from bikini_bottom_art import scene as draw
    else:
        from fandom_scenes import SCENES

        draw = SCENES[theme]
    return draw(lower)


def export(source, destination):
    # Cairo preserves SVG clipping, gradient coordinates and nested transforms.
    # The console reads only the retained PNG/prepared bundle, never these SVGs.
    import cairosvg

    cairosvg.svg2png(url=str(source), write_to=str(destination))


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
        if theme == "death-city":
            from death_city_art import moon

            source = folder / "death-city-moon.svg"
            source.write_text(
                svg(
                    moon("master"),
                    700,
                    700,
                    "Death City moon: reference-informed original drawing",
                )
            )
            export(source, source.with_suffix(".png"))
        print(theme, "vector artwork exported", flush=True)


if __name__ == "__main__":
    main()
