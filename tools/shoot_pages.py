#!/usr/bin/env python3
"""Render the package's proof pages to PNG with a headless browser.

This is a release step, not part of build_release.py: screenshots need a
Chromium-based browser.  Run ``--check`` in CI/release checks to verify the
existing PNGs exist and have the expected dimensions.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asterura_common import PACKAGE, ROOT, png_size

PREVIEW = ROOT / "docs" / "images"

# (output stem, source page in asterura-final/, width, height, device scale)
SHOTS = [
    ("specimen", "specimen.html", 1600, 2050, 1),
    ("weight-compare", "weight-compare.html", 1280, 1300, 1),
    ("optical-compare", "optical-compare.html", 1280, 1500, 2),
]


def find_browser(explicit: str | None = None) -> str:
    if explicit:
        if Path(explicit).exists() or shutil.which(explicit):
            return explicit
        raise SystemExit(f"browser not found: {explicit}")
    env = os.environ.get("BROWSER")
    if env:
        return env
    names = ["msedge", "chrome", "chromium", "chromium-browser",
             "google-chrome", "google-chrome-stable"]
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    roots = [os.environ.get("ProgramFiles", ""),
             os.environ.get("ProgramFiles(x86)", ""),
             os.environ.get("LOCALAPPDATA", "")]
    rels = [
        r"Microsoft\Edge\Application\msedge.exe",
        r"Google\Chrome\Application\chrome.exe",
    ]
    for root in roots:
        if not root:
            continue
        for rel in rels:
            candidate = Path(root) / rel
            if candidate.exists():
                return str(candidate)
    raise SystemExit("no Chromium-based browser found; set BROWSER or pass --browser")


def check() -> int:
    errors = []
    for stem, _page, width, height, scale in SHOTS:
        path = PREVIEW / f"{stem}.png"
        if not path.exists():
            errors.append(f"missing {path}")
            continue
        actual = png_size(path)
        expected = (width * scale, height * scale)
        if actual != expected:
            errors.append(f"{path.name}: {actual[0]}x{actual[1]}, "
                          f"expected {expected[0]}x{expected[1]}")
    if errors:
        print("FAIL")
        for error in errors:
            print(" -", error)
        return 1
    print(f"OK: {len(SHOTS)} proof PNGs with expected dimensions")
    return 0


def shoot(browser: str):
    profile = Path(tempfile.mkdtemp(prefix="asterura-shots-"))
    failed = []
    PREVIEW.mkdir(parents=True, exist_ok=True)
    try:
        for stem, page, width, height, scale in SHOTS:
            src = PACKAGE / page
            out = PREVIEW / f"{stem}.png"
            if not src.exists():
                failed.append(f"missing source page {src}")
                continue
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-first-run",
                "--allow-file-access-from-files",
                "--virtual-time-budget=5000",
                f"--force-device-scale-factor={scale}",
                f"--window-size={width},{height}",
                f"--user-data-dir={profile}",
                f"--screenshot={out}",
                src.resolve().as_uri(),
            ]
            proc = subprocess.run(cmd, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
            if proc.returncode != 0 or not out.exists():
                failed.append(f"failed to render {page}")
                continue
            size = png_size(out)
            print(f"{out.name:24} {size[0]}x{size[1]}")
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if failed:
        print("FAIL")
        for error in failed:
            print(" -", error)
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="only verify existing PNG dimensions")
    ap.add_argument("--browser", help="path to msedge/chrome/chromium")
    args = ap.parse_args()
    if args.check:
        raise SystemExit(check())
    raise SystemExit(shoot(find_browser(args.browser)))


if __name__ == "__main__":
    main()
