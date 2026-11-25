# Asset sources

The existing theme illustrations and independent `art/*-icons.png` masters were
created for this collection with agent assistance. Each illustrated theme has
a separate `art/*-bottom.png` companion: shared setting and materials, different
composition. These masters are converted to fixed 256×192 runtime images;
reading surfaces and controls remain separate. Classic DS and Desktop 98 use
code-authored screen-specific UI surfaces instead of decorative companions. The original material study
`materials/collection.png` supplies full-image glass, lacquer, velvet, paper and
leather surfaces. Morrow retains its separately authored aged parchment.
Project-held rights in these original assets are offered under CC0-1.0, as
recorded in each pack's credits. No generation prompts or drafts are distributed.

Font source pins and full notices remain separate: `config/theme-fonts.json`,
`fonts/DEJAVU-LICENSE.txt` and each runtime pack's `fonts/LICENSE.txt` describe them.
The authoritative Gloam converters prepare bounded runtime sprites and fonts.

`art/pop-culture/` holds the ten fan-theme panorama masters and independent
four-by-four icon atlases. Each panorama is split into coordinated top and bottom
compositions by `tools/build_pop_culture.py`; runtime art is 256×192 per screen.
Reviewed hashes are in `config/pop-culture-art.json`. These are new unofficial
illustrations. Project-held CC0 rights do not cover underlying franchise rights;
see each pack's credits. Prompts and discarded artwork remain outside the tree.

Land of Ooo keeps its flat, editable icon geometry in
`art/pop-culture/land-of-ooo-icons.svg`, with a PNG atlas for native preparation.
Its named objects include BMO, the Enchiridion and Lumpy Space Princess;
the wallpaper is a separate reference-guided illustration of the Candy Kingdom.

Named-object `*-lore.svg` overlays have matching PNG exports. They replace selected
atlas cells; remaining cells retain functional interface symbols. The editable
geometry is authored by `tools/lore_icon_art.py`. Runtime packs contain only the
prepared native icons, not SVG sources.

## BUUF exception

`buuf/icons/` contains unchanged BUUF originals by mattahan, from the pinned
oxayotl icon-theme revision recorded in `buuf/UPSTREAM.json`. Its complete
CC-BY-NC-SA-2.5 notice is `buuf/LICENSE.md`. Upstream credits fana-m and Hybrid
Son Of Oxayotl as well. These icons are **not CC0**.

`art/buuf.png` and `art/buuf-bottom.png` are new agent-assisted Gloam supporting
illustrations, not mattahan artwork; they and the adapted BUUF skins are offered under
CC-BY-NC-SA-2.5 in this pack. Font/audio/code licenses remain separate.

`art/console-materials/` holds the console and sculpted-material collection's
paired-screen panorama masters and transparent 4×4 icon atlases. Native assets
are prepared by `tools/build_console_materials.py`; reviewed source hashes are
in `config/console-material-art.json`. These are original agent-assisted
illustrations. Project-held rights use CC0-1.0; referenced hardware/interface
designs retain their underlying rights. No official system assets are extracted.
