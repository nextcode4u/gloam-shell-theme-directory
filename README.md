# Gloam Shell Theme Directory

Community themes for [Gloam Shell NDX](https://nextcode4u.github.io/gloam-shell-ndx/),
a Nintendo DSi SD card launcher.

**[Browse themes, previews and downloads →](https://nextcode4u.github.io/gloam-shell-theme-directory/)**

## Install a theme

Use the latest [Gloam release](https://github.com/nextcode4u/gloam-shell-ndx/releases/latest).

The easiest way is through **SD Setup → Themes**: choose a theme, preview it and
install it to your SD card.

To install manually:

1. Download a theme ZIP from the gallery and extract it.
2. Copy the complete theme folder into `/_nds/dsi-frontend/themes/` on your SD card.
3. In Gloam, open **START → Appearance → Theme**. Press **X** to preview or **A** to apply.

For theme startup animations, set **Startup splash → Theme**.

## Make your own

**Theme Studio** lets you edit artwork, colors, layouts, icons, fonts, sounds and
startup splashes. Run this in PowerShell on Windows:

```powershell
irm https://raw.githubusercontent.com/nextcode4u/gloam-shell-theme-directory/main/theme.ps1 | iex
```

Choose a working folder to start a theme or continue an existing project.
The editor opens in your browser and runs locally. It offers dependency setup
if needed.

[Theme Studio guide](docs/THEME_STUDIO.md) · [Splash Builder guide](docs/STARTUP_SPLASHES.md)

## Share your theme

Community submissions are welcome. Follow the [contribution guide](CONTRIBUTING.md)
and open a pull request with your theme, previews and credits.

For build scripts and technical details, see [authoring and validation](docs/AUTHORING.md).

## Credits and licenses

Each theme includes its own credits and license notices. Authors retain credit
for their work; this repository does not relicense community contributions.
See [licenses](LICENSES.md) for details.

## Developer note

This project was developed with assistance from AI language models. Some source
code and documentation were generated or refined using AI, with the resulting
work reviewed and integrated by the project author where appropriate.
