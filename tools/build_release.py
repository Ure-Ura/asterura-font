#!/usr/bin/env python3
"""One-command rebuild for the Asterura release package.

Builds all eight TTFs, bundles Asterura.ttc, creates local preview pages in
the ignored ``asterura-final/`` directory, renders docs and the dist release
zip, and runs checks.  Both ``asterura-final/`` and ``dist/`` are build
outputs and are not tracked in git.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from fontTools.ttLib import TTFont, TTCollection

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_variants import build_all
from asterura_common import OPTICAL, PACKAGE, ROOT, STAGING, WEIGHTS
import build_docs
import build_web
import check_release
import make_specimen
import make_variant_pages
import shoot_pages
import sync_editor


def clean_package():
    if PACKAGE.exists():
        shutil.rmtree(PACKAGE)
    PACKAGE.mkdir(parents=True, exist_ok=True)


def copy_variants():
    PACKAGE.mkdir(parents=True, exist_ok=True)
    optical_dir = PACKAGE / "optical"
    optical_dir.mkdir(parents=True, exist_ok=True)
    for variant in WEIGHTS:
        shutil.copy2(STAGING / variant.filename, PACKAGE / variant.filename)
    for variant in OPTICAL:
        shutil.copy2(STAGING / variant.filename, optical_dir / variant.filename)
    for name in ["OFL.txt", "LICENSE"]:
        shutil.copy2(ROOT / name, PACKAGE / name)


def build_ttc():
    paths = [variant.package_path() for variant in (*WEIGHTS, *OPTICAL)]
    fonts = [TTFont(path, recalcTimestamp=False) for path in paths]
    collection = TTCollection()
    collection.fonts = fonts
    out = PACKAGE / "Asterura.ttc"
    collection.save(out)
    print("wrote", out, f"faces={len(fonts)}")


def preview_pages():
    """Generate local preview HTML used for docs/images screenshots."""
    sync_editor.main()
    make_specimen.generate()
    make_variant_pages.weight_page()
    make_variant_pages.optical_page()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--screenshots", action="store_true",
                    help="re-render docs/images preview PNGs with a headless browser")
    args = ap.parse_args()

    print("1/8 build variants")
    build_all(STAGING)
    print("2/8 clean and install package fonts")
    clean_package()
    copy_variants()
    print("3/8 bundle TTC")
    build_ttc()
    print("4/8 preview pages")
    preview_pages()
    print("5/8 render package docs")
    build_docs.build_package()
    if args.screenshots:
        print("6/8 render preview screenshots")
        browser = shoot_pages.find_browser()
        if shoot_pages.shoot(browser):
            raise SystemExit("screenshot rendering failed")
    else:
        print("6/8 preview screenshots skipped (use --screenshots)")
    print("7/8 web + dist")
    build_web.main()
    print("8/8 structural and documentation checks")
    check_release.main()
    print("done:", PACKAGE)


if __name__ == "__main__":
    main()
