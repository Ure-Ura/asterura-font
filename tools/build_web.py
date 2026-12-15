#!/usr/bin/env python3
"""Build WOFF2 assets, web CSS/demo, dist tree and release zip."""
from __future__ import annotations

import hashlib
import html
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.ttLib import TTFont

from asterura_common import (
    LICENSE_NAME, LICENSE_URL, OPTICAL, PACKAGE, RELEASE_VERSION, ROOT,
    VERSION, WEIGHTS,
)
import build_docs

WEB = PACKAGE / "web"
DIST_ROOT = ROOT / "dist"
DIST = DIST_ROOT / f"Asterura-{RELEASE_VERSION}"
ZIP = DIST_ROOT / f"Asterura-{RELEASE_VERSION}.zip"

WEIGHT_FILES = {
    300: "asterura-light",
    400: "asterura-regular",
    500: "asterura-medium",
    700: "asterura-bold",
    900: "asterura-black",
}


def woff2_name(filename: str):
    if filename == "asterura.ttf":
        return "asterura-regular.woff2"
    return filename.replace(".ttf", ".woff2")


def build_woff2():
    WEB.mkdir(parents=True, exist_ok=True)
    fonts = WEB / "fonts"
    if fonts.exists():
        shutil.rmtree(fonts)
    fonts.mkdir()
    sources = [v.package_path() for v in WEIGHTS] + [v.package_path() for v in OPTICAL]
    for src in sources:
        woff = fonts / woff2_name(src.name)
        font = TTFont(src, recalcTimestamp=False)
        original_cmap = len(font.getBestCmap())
        font.flavor = "woff2"
        font.save(woff)
        check = TTFont(woff)
        if len(check.getBestCmap()) != original_cmap:
            raise RuntimeError(f"{woff}: cmap changed")
        if "kern" not in check and "GPOS" not in check:
            raise RuntimeError(f"{woff}: lost kerning")
        print(f"woff2 {woff.name:26} {woff.stat().st_size / 1024:6.1f} KB")


def build_css():
    parts = [
        "/* Asterura Web Fonts",
        f" * Version {VERSION} / {RELEASE_VERSION}",
        f" * {LICENSE_NAME}",
        f" * {LICENSE_URL}",
        " */",
        "",
    ]
    for variant in WEIGHTS:
        family = "Asterura"
        weight = variant.weight
        file = WEIGHT_FILES.get(weight)
        if not file:
            continue
        parts.append(
            f'@font-face {{ font-family:"{family}"; '
            f'src:url("fonts/{file}.woff2") format("woff2"); '
            f'font-weight:{weight}; font-style:normal; font-display:swap; }}'
        )
    for variant in OPTICAL:
        family = variant.family
        file = woff2_name(variant.filename)
        parts.append(
            f'@font-face {{ font-family:"{family}"; '
            f'src:url("fonts/{file}") format("woff2"); '
            f'font-weight:400; font-style:normal; font-display:swap; }}'
        )
    parts += [
        "",
        ":root { --asterura-ink:#211b15; }",
        ".asterura { font-family:\"Asterura\", ui-sans-serif, system-ui, sans-serif;",
        "  font-kerning: normal; font-synthesis: none; }",
        ".asterura-display { font-family:\"Asterura Display\", \"Asterura\", sans-serif;",
        "  font-kerning: normal; font-synthesis: none; }",
        ".asterura-text { font-family:\"Asterura Text\", \"Asterura\", sans-serif;",
        "  font-kerning: normal; font-synthesis: none; }",
        ".asterura-micro { font-family:\"Asterura Micro\", \"Asterura\", sans-serif;",
        "  font-kerning: normal; font-synthesis: none; }",
        "",
    ]
    (WEB / "asterura.css").write_text("\n".join(parts), encoding="utf-8")


def build_index():
    title = html.escape("Asterura · Web Type Test")
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="asterura.css">
<style>
:root {{ --paper:#f3ecdd; --ink:#211b15; --muted:#6b5d4b; --line:#cbbfa8; --rust:#a9472d; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--paper); color:var(--ink); padding:36px 42px 52px;
  font-family:"Asterura Text", ui-sans-serif, system-ui, sans-serif; }}
header {{ border-bottom:1px solid var(--line); padding-bottom:18px; margin-bottom:24px; }}
h1 {{ margin:0 0 6px; font-family:"Asterura Display", sans-serif; font-size:76px; line-height:1; font-weight:400; }}
.sub {{ font:11px/1.6 ui-monospace,Consolas,monospace; color:var(--rust); letter-spacing:.12em; text-transform:uppercase; }}
.lede {{ max-width:820px; font-size:22px; line-height:1.45; margin:18px 0; }}
.row {{ display:grid; grid-template-columns:150px 1fr; gap:20px; border-top:1px solid var(--line); padding:14px 0; align-items:baseline; }}
.label {{ font:10px/1.5 ui-monospace,Consolas,monospace; color:var(--muted); letter-spacing:.08em; text-transform:uppercase; }}
.sample {{ font-family:"Asterura", sans-serif; font-size:48px; line-height:1.2; font-kerning:normal; }}
.optical {{ font-size:30px; line-height:1.55; }}
.small {{ font-family:"Asterura Micro", sans-serif; font-size:14px; line-height:1.6; }}
.symbols {{ font-family:"Asterura", sans-serif; font-size:42px; line-height:1.5; font-kerning:normal; }}
.note {{ margin-top:24px; color:var(--muted); font:11px/1.6 ui-monospace,Consolas,monospace; }}
a {{ color:var(--rust); }}
</style></head><body>
<header>
  <h1>Asterura</h1>
  <div class="sub">12-segment hexagonal typeface · web test · {VERSION} / {RELEASE_VERSION}</div>
</header>
<p class="lede">One global hull rule for the letters, fixed advances and clear rectangles for marks, and round caps and joins throughout. This page loads the WOFF2 build, not the TTF.</p>
<div class="row"><div class="label">Display</div><div class="sample" style="font-family:'Asterura Display'">dog / ASTERURA</div></div>
<div class="row"><div class="label">Text</div><div class="optical" style="font-family:'Asterura Text'">The quick brown fox jumps over the lazy dog. 0123456789</div></div>
<div class="row"><div class="label">Micro</div><div class="small">On 7 May 2026, 3 cats and 8 dogs ate 45 fish, 90 bones and 12 mice.</div></div>
<div class="row"><div class="label">ASCII marks</div><div class="symbols"># $ % &amp; &lt; = &gt; @ [ ] ^ ` {{ | }} ~</div></div>
<div class="row"><div class="label">Marks</div><div class="symbols">€ £ ¥ ¢ © ® ™ ° ± × ÷ • § ¶ ≤ ≥ ≠ ∞ ← → ↑ ↓</div></div>
<div class="row"><div class="label">Kerning</div><div class="sample">dog / ig / F. T, o. b;</div></div>
<p class="note">{LICENSE_NAME}. See <a href="OFL.txt">OFL.txt</a>. Asterura is a Reserved Font Name; modified versions must be renamed.</p>
</body></html>"""
    (WEB / "index.html").write_text(doc, encoding="utf-8")


def copy_licenses():
    for name in ["OFL.txt", "LICENSE"]:
        shutil.copy2(ROOT / name, WEB / name)


def build_dist():
    DIST_ROOT.mkdir(parents=True, exist_ok=True)
    # Remove every previous Asterura-v* tree and zip so old releases never
    # linger next to the current build.
    for old in DIST_ROOT.glob("Asterura-v*"):
        if old.is_dir():
            shutil.rmtree(old)
        elif old.is_file():
            old.unlink()
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "fonts").mkdir()
    (DIST / "web").mkdir()

    for variant in WEIGHTS:
        shutil.copy2(variant.package_path(), DIST / "fonts" / variant.filename)
    (DIST / "fonts" / "optical").mkdir()
    for variant in OPTICAL:
        shutil.copy2(variant.package_path(), DIST / "fonts" / "optical" / variant.filename)
    ttc = PACKAGE / "Asterura.ttc"
    if ttc.exists():
        shutil.copy2(ttc, DIST / "Asterura.ttc")

    shutil.copytree(WEB, DIST / "web", dirs_exist_ok=True)
    build_docs.write_dist(DIST)
    for name in ["OFL.txt", "LICENSE"]:
        shutil.copy2(ROOT / name, DIST / name)

    checks = []
    for path in sorted(DIST.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            rel = path.relative_to(DIST).as_posix()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            checks.append(f"{digest}  {rel}")
    (DIST / "SHA256SUMS").write_text("\n".join(checks) + "\n", encoding="utf-8")

    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(DIST.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(DIST).as_posix())
    print("dist", DIST)
    print("zip ", ZIP, f"{ZIP.stat().st_size / 1024:.1f} KB")


def main():
    build_woff2()
    build_css()
    build_index()
    copy_licenses()
    build_dist()


if __name__ == "__main__":
    main()
