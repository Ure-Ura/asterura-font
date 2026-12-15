# Changelog

## v1.0.1 — 2026-12-13

- Production stroke style changed to Round/Round (round caps + round joins).
- Flat/Miter and Flat/Bevel remain comparison-only options.
- Documentation split into `docs/data-format.md`, `docs/font-spec.md`,
  `docs/build-and-release.md`, and a `docs/release-readme.md` template.
- Package and dist READMEs are now generated; stale package notes and legacy
  editors were removed.
- Repository boundary tightened: generated `asterura-final/` and `dist/`,
  internal experiments and dev test pages are no longer tracked; only three
  curated preview images live in `docs/images/`.
- Release zip focuses on fonts, web assets and docs; source and tooling stay
  in the GitHub repository.
- Fixed `head.created` / `head.modified` in generated fonts for reproducible
  binaries.
- Added `tools/shoot_pages.py` for deterministic preview screenshots.
- Added documentation, link, preview image, and dist consistency checks.
- CI now publishes GitHub Releases on version tags with the zip, `Asterura.ttc`,
  and the 8 individual TTFs.

## v1.0.0 — 2026-12-11

Initial public release candidate.

- 120 glyphs / 129 cmap entries.
- 62 letters and digits.
- 56 punctuation and symbol marks:
  - 18 original punctuation marks
  - 16 missing ASCII printable marks (`# $ % & < = > @ [ ] ^ \` { | } ~`)
  - 14 common currency / legal marks (`€ £ ¥ ¢ © ® ™ ° ± × ÷ • § ¶`)
  - 8 optional math / arrow marks (`≤ ≥ ≠ ∞ ← → ↑ ↓`)
- Five weights: Light 300, Regular 400, Medium 500, Bold 700, Black 900.
- Three optical sizes: Display, Text, Micro.
- Flat/Miter joins with miter limit 2.5.
- Global convex-hull letter spacing.
- Case-aware word spacing: 520 before uppercase words, 460 before lowercase.
- GPOS and legacy `kern` tables from the same algorithmic rules.
- `Asterura.ttc` 8-face collection for one-step installation.
- WOFF2 web build, web CSS, demo, and `dist/` release zip.
- OFL 1.1 with Reserved Font Name `Asterura`; build code under MIT.
- Known fontbakery warnings: `contour_count` and `math_signs_width`.
