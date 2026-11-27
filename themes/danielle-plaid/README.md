# Danielle Plaid

Cream, blush and charcoal plaid, made to complement Danielle's console wrap.
Playful Chewy headings meet readable Atkinson Hyperlegible body text, sewn
selection skins and matching cream-and-rose icons. The screens continue the
same check pattern without using identical backgrounds.

![Gloam renderer preview](preview.png)

Requires **Gloam 1.3.0 or later**. Copy `danielle-plaid` into
`/_nds/dsi-frontend/themes/`, then choose it in START → Appearance → Theme.
Enable **Theme sounds** and choose **Startup splash → Theme**. After importing
music, choose **Background music → Theme**.

This public pack includes three quiet UI cues; background music is an optional
local import. In Theme Studio, open the theme and import a music loop. Only share
recordings you have permission to redistribute. The personal SD version can
keep an owner's existing music without putting that recording in this repository.

The one-second splash skips normally; Reduced motion freezes the small header
accent. Native game banners remain separate from the themed fallback icons.
All browser views and icon sizes remain available.

[Credits and licenses](CREDITS.md) · [Music import](MUSIC.md)

## Rebuild

With the repository's Python requirements installed:

```sh
python tools/build_danielle_plaid.py --download-fonts
```

Personal music import also needs **FFmpeg** on PATH. To make a personal version
outside the public theme folder:

```sh
python tools/build_danielle_plaid.py --personal-music /path/to/loop.wav --personal-output build/personal/danielle-plaid
```

This retains the complete loop, converting it to 9,600 Hz mono PCM16. It rejects
tracks that exceed Gloam's 1 MiB decoded music limit instead of trimming them.
Previews are renderer captures with authored example content. Host validation
covers layouts, preview/apply/cancel, audio and bounds; LCD testing is still needed.
