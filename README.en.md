# Asterura · 星阵

Asterura is a **12-segment hexagonal typeface**: six hexagon edges plus six spokes from the vertices to the center. Every glyph is a subset of those 12 segments, and one geometric rule runs through the whole character set.

Designed by Mizura, 2026. Current release **v1.0.1**.

[中文](README.md) | **English**

![Asterura specimen](docs/images/specimen.png)

More previews: [weights](docs/images/weight-compare.png) · [optical sizes](docs/images/optical-compare.png)

## What's included

- 5 weights: Light 300 / Regular 400 / Medium 500 / Bold 700 / Black 900
- 3 optical sizes: Display / Text / Micro (each a separate 400-weight family)
- A–Z, a–z, 0–9, space, and 56 punctuation and symbol marks
- Global convex-hull kerning and case-aware word spacing
- 8-face `Asterura.ttc`, individual TTFs, and WOFF2 + CSS web fonts
- No accented characters or CJK

## Download and install

Download from [GitHub Releases](https://github.com/Ure-Ura/asterura-font/releases):

- `Asterura-v1.0.1.zip`: complete release package (fonts, TTC, web, docs, licenses)
- `Asterura.ttc`: all-in-one 8-face installer
- 8 individual TTFs: 5 weights + 3 optical sizes

Double-click `Asterura.ttc` to install all 8 faces at once. On Windows, Light / Medium / Black appear as `Asterura Light` / `Asterura Medium` / `Asterura Black`, while Regular and Bold remain under `Asterura`. Some apps (including Adobe Creative Cloud / Acrobat) cannot read TTC files directly; install the individual TTFs in `fonts/` instead. On macOS, install with Font Book; on Linux, copy the files to `~/.local/share/fonts` and run `fc-cache -f`.

The `web/` directory in the release package contains the WOFF2 fonts, `asterura.css`, and the `index.html` demo.

## Documentation

- [Data format](docs/data-format.md): segment numbering, CSV fields, coordinates, and editing workflow (Chinese)
- [Font spec](docs/font-spec.md): metrics, OpenType tables, variant parameters, and known limits (Chinese)
- [Build and release](docs/build-and-release.md): building from source, previews, and release process (Chinese)
- [Changelog](CHANGELOG.md)

## Build from source

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
python -I -X utf8 tools/build_release.py --screenshots
python -I -X utf8 tools/check_release.py
```

Edit the CSV sources rather than the TTFs; see [CONTRIBUTING.md](CONTRIBUTING.md) for contribution conventions.

## License

- Font outlines and design data: **SIL Open Font License 1.1**, Reserved Font Name **Asterura**. See [OFL.txt](OFL.txt).
- Build scripts and code: **MIT**. See [LICENSE](LICENSE).

Modified versions distributed publicly must follow the OFL Reserved Font Name rule and be renamed.
