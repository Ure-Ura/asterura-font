#!/usr/bin/env python3
"""Build Asterura weight-family and optical-size variants.

The variant manifest lives in asterura_common.py, so the build, comparison
pages and release script all use the same list.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_font as bf
from asterura_common import OPTICAL, STAGING, WEIGHTS, Variant, load_letters, load_punct


def build_variant(variant: Variant, out_dir: Path, letters, punct):
    if variant.stroke_style == "flat-miter":
        cap, join = "flat", "mitre"
    elif variant.stroke_style == "flat-bevel":
        cap, join = "flat", "bevel"
    else:
        cap, join = "round", "round"
    bf.build_one(
        Path(out_dir) / variant.filename, letters, punct,
        variant.stroke, variant.weight, variant.style,
        variant.margin, variant.space, variant.space_lower,
        track_gap=variant.track, cap_style=cap, join_style=join,
        mitre_limit=2.5, family=variant.family,
        stroke_style=variant.stroke_style,
        legacy_family=variant.legacy_family_name(),
        legacy_style=variant.legacy_style_name(),
    )


def build_all(out_dir: Path = STAGING):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    letters = load_letters()
    punct = load_punct()
    for variant in WEIGHTS + OPTICAL:
        build_variant(variant, out_dir, letters, punct)


def main():
    build_all()


if __name__ == "__main__":
    main()
