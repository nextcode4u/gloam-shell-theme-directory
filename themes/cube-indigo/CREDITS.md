# Cube Indigo — credits

Theme by nextcode4u / Gloam project (agent-assisted).
Unofficial interpretation of Nintendo GameCube hardware and cube menus; no affiliation or endorsement is implied.

Reference: https://en-americas-support.nintendo.com/app/answers/detail/a_id/16961/

## Artwork and controls

The wallpaper and icon illustrations were made for this pack. Retained masters
live under `source/art/console-materials/`; hashes are recorded in
`config/console-material-art.json`. No official screenshots, extracted icons,
wallpapers, system sounds or console startup recordings are included.

Project-held rights in the new illustrations, material fields and short UI cues
use CC0-1.0: https://creativecommons.org/publicdomain/zero/1.0/
This covers only project-held rights. Referenced names, hardware designs and
other underlying rights remain with their respective owners.

`tools/console_material_assets.py` authors the controls and bounded header accent.
`tools/build_console_materials.py` prepares fixed-size runtime images and fonts;
there are no live background shaders, videos or theme scripts.
Tools and configuration use GPL-3.0-or-later; see the repository LICENSE.

## Fonts

- Body: BarlowSemiCondensed-Bold, 11px; line height 12.
- Heading: ArchivoBlack-Regular, 14px; line height 16.

Full notices are in `fonts/LICENSE.txt`; source pins are in
`config/theme-fonts.json`. Fonts retain their SIL OFL 1.1 terms.

## Music and splash

Music is a separate Kevin MacLeod recording under CC-BY-4.0, not a console's
soundtrack. Track credit, source and adaptation notes are in MUSIC.md;
MUSIC-LICENSE.txt contains the full license.

The short splash uses the pack's artwork and pinned typography. It has no
additional audio and supports skipping and Reduced motion.
