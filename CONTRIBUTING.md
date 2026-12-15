# Contributing a theme

1. Give your theme a unique folder ID: ASCII letters, numbers, hyphens or underscores,
   up to 63 characters. Put it in `themes/<id>/` with a versioned `theme.ini`. Use format 2 for translucent components,
   independent screen opacity, proportional/heading fonts or the new compositions.
2. Keep all referenced assets inside that folder. Include only runtime assets,
   documentation and editable source where useful; no executables, ROMs, BIOS,
   user settings, generated archives, prompt logs or private testing files.
3. Add a README with author, description, required Gloam version/build, installation
   instructions and previews. Label wallpaper-only or renderer previews clearly.
4. Add CREDITS.md with license terms, source links and attribution for your own and
   third-party assets. Include required license texts. Only submit assets you own
   or have explicit permission to redistribute; retain original authors’ credit.
5. Add the entry to catalog.json. Separate configuration and asset licenses when
   they differ; do not claim CC0 for third-party fonts or music.
6. Test the theme in Gloam: preview/apply/cancel, both screens, long names, settings,
   all browser views, small/medium/large icons, grid zoom, touch targets and Reduced motion. Check
   contrast, clipping, memory limits and audio. Report what you actually tested;
   emulator-only submissions are welcome if labeled honestly.
7. Open a pull request. Explain any limitations and whether an existing theme ID
   is being updated. Screenshots must not expose personal paths or user data.

Use the upstream [theme guide](https://github.com/nextcode4u/gloam-shell-ndx/blob/main/docs/guides/THEME_PACKAGES.md)
for supported keys, image/audio formats and bounds. Keep community theme artwork
original or properly licensed; do not copy another frontend’s theme library.

Keep unimplemented theming proposals in chat. Repository guides should describe
supported features, current limitations and contributor instructions.

The community gallery is generated from `catalog.json` and each theme’s previews.
Run `python tools/build_gallery.py` to build `build/gallery/` with individual ZIPs,
credits and shared install instructions. Serve it with
`python -m http.server 8000 --directory build/gallery`. Archives stay out of Git.
GitHub Pages uses the **GitHub Actions** source; its gallery workflow deploys main.
