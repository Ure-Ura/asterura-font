# Asterura · 星阵

Asterura is a **12-segment hexagonal typeface**: 6 hexagon edges plus 6 spokes from the vertices to the center. Every glyph is a subset of those 12 segments.

Designed by Mizura, 2026. Current release: **v1.0.1**.

[中文](README.md) | **English**

![Asterura specimen](docs/images/specimen.png)

More specimens: [weights](docs/images/weight-compare.png) · [optical sizes](docs/images/optical-compare.png)

## Features and coverage

- A–Z, a–z, 0–9, U+0020 space, and 56 common punctuation/symbol marks
- 5 weights: Light 300 / Regular 400 / Medium 500 / Bold 700 / Black 900
- 3 optical sizes: Display / Text / Micro; each is a separate 400-weight family, chosen by use case
- Built-in kerning that works in modern and legacy layout engines
- WOFF2 + CSS web fonts
- No accented characters

## Download and install

Download from [GitHub Releases](https://github.com/Ure-Ura/asterura-font/releases); the release page provides a complete zip, `Asterura.ttc`, and the 8 individual TTFs. If you only want to try one weight, download that TTF directly.

```text
Asterura-v1.0.1/
  Asterura.ttc     all-in-one installer
  fonts/           5 weights
  fonts/optical/   3 optical sizes
  web/             WOFF2 + CSS + demo
  docs/            README, data format, font spec, changelog
  OFL.txt / LICENSE
```

For a one-step install, double-click `Asterura.ttc` in the release root; Windows installs all 5 weights and 3 optical sizes together. The TTC is just a container, not a variable font. TTC files cannot be read directly by some apps, including Adobe Creative Cloud / Acrobat; use the individual TTFs in `fonts/` for those.

If you only want the 5 main weights, install those TTFs instead. `fonts/asterura.ttf` is Regular; the 3 files in `fonts/optical/` are optical sizes, not extra weights.

On Windows, Light / Medium / Black appear as `Asterura Light` / `Asterura Medium` / `Asterura Black`, while Regular and Bold remain under `Asterura`; this is expected. On macOS, double-click a TTF to install it with Font Book. On Linux, copy the files to `~/.local/share/fonts` and run `fc-cache -f`.

## Web

Copy the whole `web/` directory to your site and keep `asterura.css` next to `fonts/`:

```html
<link rel="stylesheet" href="web/asterura.css">
<h1 class="asterura-display">Asterura</h1>
<p class="asterura-text">The quick brown fox jumps over the lazy dog.</p>
```

Adjust the path to where you put the directory. `.asterura-display`, `.asterura-text`, and `.asterura-micro` already set `font-kerning: normal`; you can also open `web/index.html` directly to see the demo.

## Construction and design limits

Each Asterura glyph is a subset of 12 segments: 6 edges plus 6 spokes. The geometry has real limits worth knowing before use:

- Only horizontal, +60°, and −60° directions; no vertical strokes or curves. Glyphs such as `T`, `K`, and `1` can only be approximated.
- Uppercase and lowercase are distinguished by segment combination, not size. Pairs such as `C/c`, `O/o`, `X/x`, and `S/s` are inherently less distinct.
- Marks use fixed widths and keep clear space from adjacent letters.
- Word spacing depends on the first letter of the following word: 0.52 em for uppercase, 0.46 em for lowercase.

See [`docs/data-format.md`](docs/data-format.md) for the complete data format, coordinates, and editing workflow, and [`docs/font-spec.md`](docs/font-spec.md) for metrics, OpenType tables, and variant parameters (both in Chinese).

## Build from source

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
python -I -X utf8 tools/build_release.py --screenshots
python -I -X utf8 tools/check_release.py
```

`build_release.py` produces the 8 TTFs, WOFF2 files, web assets, docs, and `dist/Asterura-v1.0.1.zip`; `--screenshots` also re-renders the preview images in `docs/images/` (requires local Edge/Chrome). Source and build scripts live in this repository; the release zip does not include source. Edit the CSV sources rather than the TTFs; see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`docs/build-and-release.md`](docs/build-and-release.md).

## License

- Font outlines and design data: **SIL Open Font License 1.1**, with Reserved Font Name **Asterura**. See [`OFL.txt`](OFL.txt).
- Build scripts and code: **MIT**. See [`LICENSE`](LICENSE).
- Modified versions distributed publicly must follow the OFL Reserved Font Name rule and be renamed.

## Contributing

Open an [Issue](https://github.com/Ure-Ura/asterura-font/issues) for bugs, glyph suggestions, or build problems. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before submitting code; release history is in [`CHANGELOG.md`](CHANGELOG.md).
