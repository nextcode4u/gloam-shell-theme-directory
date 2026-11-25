# Land of Ooo — credits

An unofficial Adventure Time-inspired theme by nextcode4u / Gloam project
(agent-assisted). No affiliation or endorsement is implied.

## Artwork and controls

The wallpaper and icon masters were made specifically for this pack with agent
assistance, retained under `source/art/pop-culture/` in the theme repository.
Their hashes are recorded in `config/pop-culture-art.json`.
No screenshots, extracted game graphics, television frames or franchise audio
are included. Franchise characters, names and other underlying rights remain
with their respective owners. CC0-1.0 applies only to project-held rights in the
new artwork, authored materials and UI cues, not those underlying rights:
https://creativecommons.org/publicdomain/zero/1.0/

`tools/pop_culture_assets.py` authors the cartoon controls, complete
material fields and bounded accent. `tools/build_pop_culture.py` prepares
native-size screens and icons with Gloam's checked converters. Source code and
configuration use GPL-3.0-or-later; see the repository LICENSE.

The icons are code-authored flat vector drawings in `source/art/pop-culture/land-of-ooo-icons.svg`. The adjacent PNG atlas is its raster export. Normal builds use the retained PNG; editable geometry stays in the source tree.

Architecture and linework were checked against a [show reference](https://adventuretime.fandom.com/wiki/Candy_Kingdom). The reference image is not included in the pack.

## Reference scope

Adventure Time Candy Kingdom study. The Enchiridion is a decorated book, BMO a rectangular console, LSP a lumpy cloud and Jake a stretching shortcut. Archives use a plain treasure chest; the picture icon shows Ice King's castle.

Named props and characters are identified in the icon key. Other pictograms are original interface symbols, not claims about equipment or menus within the story.

References checked:

- https://adventuretime.fandom.com/wiki/Candy_Kingdom
- https://adventuretime.fandom.com/wiki/Enchiridion

## Fonts

- Body: Nunito, 11px; line height 12.
- Heading: Fredoka, 14px; line height 16.

Full source notices are in `fonts/LICENSE.txt`; immutable source revisions and
hashes are in `config/theme-fonts.json`. Fonts retain their SIL OFL 1.1 terms.

## Audio and splash

Background music is an independent Kevin MacLeod recording, not the franchise
soundtrack. See MUSIC.md and MUSIC-LICENSE.txt for its CC-BY-4.0 attribution,
source and excerpt adaptations. Original short UI cues use CC0-1.0.

The splash uses the pack's own artwork and pinned fonts with bounded motion.
No extra sound plays during the splash. Reduced motion and skipping are supported.
