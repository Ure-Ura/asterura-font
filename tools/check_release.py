#!/usr/bin/env python3
"""Fast structural and documentation checks for the Asterura release."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.ttLib import TTFont, TTCollection

import build_docs
from asterura_common import (
    ALIASES, ALL_VARIANTS, COPYRIGHT, DESIGNER, LICENSE_NAME, LICENSE_URL,
    PACKAGE, RELEASE_VERSION, ROOT, VERSION, load_letters, load_punct,
    png_size,
)
from shoot_pages import PREVIEW, SHOTS

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def check_sources(errors):
    letters = load_letters()
    punct = load_punct()
    if len(letters) != 62:
        errors.append(f"letter source has {len(letters)} rows, expected 62")
    if len(punct) < 18:
        errors.append(f"punctuation source has {len(punct)} rows, expected at least 18")
    for ch, ids in letters.items():
        if not ids or any(i < 1 or i > 12 for i in ids):
            errors.append(f"letter {ch!r}: bad edge_ids {ids}")
    for ch, p in punct.items():
        if not p.parts or p.advance <= 0:
            errors.append(f"punctuation {ch!r}: bad parts/advance")
            continue
        for item in p.parts:
            try:
                seg, part = (int(x) for x in item.split("."))
            except ValueError:
                errors.append(f"punctuation {ch!r}: bad token {item!r}")
                continue
            if not (1 <= seg <= 12 and 0 <= part <= 2):
                errors.append(f"punctuation {ch!r}: out-of-range {item!r}")


def check_fonts(errors):
    letters = load_letters()
    punct = load_punct()
    expected_glyphs = 2 + len(letters) + len(punct)
    expected_cmap = 1 + len(letters) + len(punct) + len(ALIASES)
    for variant in ALL_VARIANTS:
        path = variant.package_path()
        if not path.exists():
            errors.append(f"missing {path}")
            continue
        font = TTFont(path)
        os2 = font["OS/2"]
        if font["maxp"].numGlyphs != expected_glyphs:
            errors.append(f"{path.name}: glyphs={font['maxp'].numGlyphs}, expected {expected_glyphs}")
        if len(font.getBestCmap()) != expected_cmap:
            errors.append(f"{path.name}: cmap={len(font.getBestCmap())}, expected {expected_cmap}")
        if os2.usWeightClass != variant.weight:
            errors.append(f"{path.name}: weight={os2.usWeightClass}")
        if font["name"].getDebugName(1) != variant.legacy_family_name():
            errors.append(f"{path.name}: family={font['name'].getDebugName(1)}")
        if font["name"].getDebugName(2) != variant.legacy_style_name():
            errors.append(f"{path.name}: style={font['name'].getDebugName(2)}")
        if font["name"].getDebugName(16) != variant.family:
            errors.append(f"{path.name}: typographic family={font['name'].getDebugName(16)}")
        if os2.fsType != 0 or os2.achVendID != "ASRA":
            errors.append(f"{path.name}: fsType/vendor metadata")
        names = font["name"]
        if names.getDebugName(0) != COPYRIGHT:
            errors.append(f"{path.name}: copyright={names.getDebugName(0)!r}")
        if DESIGNER not in (names.getDebugName(8), names.getDebugName(9)):
            errors.append(f"{path.name}: designer/manufacturer metadata")
        if LICENSE_NAME not in (names.getDebugName(13) or ""):
            errors.append(f"{path.name}: license description")
        if names.getDebugName(14) != LICENSE_URL:
            errors.append(f"{path.name}: license URL")
        if names.getDebugName(5) != f"Version {VERSION}":
            errors.append(f"{path.name}: version name={names.getDebugName(5)!r}")
        head = font["head"]
        if round(head.fontRevision, 3) != round(float(VERSION), 3):
            errors.append(f"{path.name}: fontRevision={head.fontRevision}")
        if head.created != head.modified:
            errors.append(f"{path.name}: head.created != head.modified")
        font.close()


def check_ttc(errors):
    path = PACKAGE / "Asterura.ttc"
    if not path.exists():
        errors.append(f"missing {path}")
        return
    with TTCollection(path) as collection:
        if len(collection.fonts) != len(ALL_VARIANTS):
            errors.append(f"{path.name}: {len(collection.fonts)} faces, "
                          f"expected {len(ALL_VARIANTS)}")


def check_pages(errors):
    for name in ["README.md", "data-format.md", "font-spec.md", "CHANGELOG.md",
                 "specimen.html", "weight-compare.html", "optical-compare.html",
                 "web/index.html", "web/asterura.css"]:
        if not (PACKAGE / name).exists():
            errors.append(f"missing {PACKAGE / name}")
    for variant in ALL_VARIANTS:
        stem = "asterura-regular" if variant.filename == "asterura.ttf" else variant.filename[:-4]
        if not (PACKAGE / "web" / "fonts" / f"{stem}.woff2").exists():
            errors.append(f"missing {PACKAGE / 'web' / 'fonts' / (stem + '.woff2')}")


def check_docs(errors):
    readme = PACKAGE / "README.md"
    if not readme.exists():
        errors.append(f"missing {readme}")
        return
    text = readme.read_text(encoding="utf-8")
    if not text.startswith("<!-- GENERATED by tools/build_docs.py"):
        errors.append("package README is missing the GENERATED marker")
    if text != build_docs.render_doc("release-readme.md", "package"):
        errors.append("package README does not match docs/release-readme.md")
    if "{{" in text:
        errors.append("package README has unreplaced placeholders")

    expected = {
        "font-spec.md": build_docs.render_doc("font-spec.md", "package"),
        "data-format.md": (ROOT / "docs" / "data-format.md").read_text(encoding="utf-8"),
        "CHANGELOG.md": (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
    }
    for name, want in expected.items():
        path = PACKAGE / name
        if not path.exists():
            errors.append(f"missing {path}")
        elif path.read_text(encoding="utf-8") != want:
            errors.append(f"{path.name} is out of date; run build_release.py")

    for name in ["字体说明.txt", "标点编辑器.html", "编辑器.html",
                 "compat-test.html", "font-demo.html", "font-test.html",
                 "text-demo.html", "style-compare.html", "symbols-proof.html"]:
        if (PACKAGE / name).exists():
            errors.append(f"deprecated output still in package: {name}")

    # Stale style claims.  CHANGELOG keeps the v1.0.0 Flat/Miter history.
    style_files = [
        ROOT / "README.md", ROOT / "README.en.md", ROOT / "CONTRIBUTING.md",
        ROOT / "docs" / "font-spec.md", ROOT / "docs" / "release-readme.md",
        PACKAGE / "README.md", PACKAGE / "font-spec.md",
    ]
    for path in style_files:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            lowered = line.lower()
            if "flat / miter" in lowered and ("当前生产" in line or "current production" in lowered):
                errors.append(f"{path}: stale production style claim: {line.strip()[:90]}")

    web_index = (PACKAGE / "web" / "index.html").read_text(encoding="utf-8")
    if f"{VERSION} / {RELEASE_VERSION}" not in web_index:
        errors.append("web/index.html: version string mismatch")

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## {RELEASE_VERSION}" not in changelog:
        errors.append(f"CHANGELOG has no section for {RELEASE_VERSION}")
    for name in ["README.md", "README.en.md"]:
        text = (ROOT / name).read_text(encoding="utf-8")
        if RELEASE_VERSION not in text:
            errors.append(f"{name}: missing {RELEASE_VERSION}")
        for found in re.findall(r"Asterura-(v\d+\.\d+\.\d+)", text):
            if found != RELEASE_VERSION:
                errors.append(f"{name}: stale release name {found}")


def check_links(errors):
    files = [
        ROOT / "README.md", ROOT / "README.en.md", ROOT / "CONTRIBUTING.md",
        ROOT / "tools" / "README.md",
    ]
    files += sorted((ROOT / "docs").glob("*.md"))
    files += [PACKAGE / "README.md", PACKAGE / "data-format.md",
              PACKAGE / "font-spec.md"]
    dist = ROOT / "dist" / f"Asterura-{RELEASE_VERSION}"
    if dist.exists():
        files += [dist / "docs" / "README.md", dist / "docs" / "data-format.md",
                  dist / "docs" / "font-spec.md"]
    for path in files:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for target in LINK_RE.findall(text):
            target = target.strip()
            if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"{path.name}: broken link {target}")


def check_screenshots(errors):
    for stem, _page, width, height, scale in SHOTS:
        path = PREVIEW / f"{stem}.png"
        if not path.exists():
            errors.append(f"missing preview image {path}")
            continue
        try:
            actual = png_size(path)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        expected = (width * scale, height * scale)
        if actual != expected:
            errors.append(f"{path.name}: {actual[0]}x{actual[1]}, "
                          f"expected {expected[0]}x{expected[1]}")


def check_dist(errors):
    dist = ROOT / "dist" / f"Asterura-{RELEASE_VERSION}"
    if not dist.exists():
        return
    want = build_docs.render_doc("release-readme.md", "dist")
    readme = dist / "docs" / "README.md"
    if not readme.exists():
        errors.append(f"missing {readme}")
    elif readme.read_text(encoding="utf-8") != want:
        errors.append("dist docs README does not match the dist template")
    docs_want = {
        "font-spec.md": build_docs.render_doc("font-spec.md", "dist"),
        "data-format.md": (ROOT / "docs" / "data-format.md").read_text(encoding="utf-8"),
        "CHANGELOG.md": (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
    }
    for name, content in docs_want.items():
        path = dist / "docs" / name
        if not path.exists():
            errors.append(f"missing {path}")
        elif path.read_text(encoding="utf-8") != content:
            errors.append(f"dist docs {name} is out of date")
    for rel in ["Asterura.ttc", "fonts/asterura.ttf", "fonts/asterura-bold.ttf",
                "fonts/optical/asterura-display.ttf", "web/asterura.css",
                "OFL.txt", "LICENSE"]:
        if not (dist / rel).exists():
            errors.append(f"missing dist file {dist / rel}")
    if (dist / "source").exists():
        errors.append("dist must not ship source/")
    for png in dist.rglob("*.png"):
        errors.append(f"dist must not ship preview PNG: {png.relative_to(dist)}")
    zip_path = ROOT / "dist" / f"Asterura-{RELEASE_VERSION}.zip"
    if not zip_path.exists():
        errors.append(f"missing release zip {zip_path}")
    for old in (ROOT / "dist").glob("Asterura-v*"):
        if old.name not in {f"Asterura-{RELEASE_VERSION}", f"Asterura-{RELEASE_VERSION}.zip"}:
            errors.append(f"stale dist artifact: {old.name}")


def main():
    errors = []
    check_sources(errors)
    check_fonts(errors)
    check_ttc(errors)
    check_pages(errors)
    check_docs(errors)
    check_links(errors)
    check_screenshots(errors)
    check_dist(errors)
    if errors:
        print("FAIL")
        for error in errors:
            print(" -", error)
        raise SystemExit(1)
    print(f"OK: {len(ALL_VARIANTS)} fonts + TTC, docs, links, preview images and dist checks")


if __name__ == "__main__":
    main()
