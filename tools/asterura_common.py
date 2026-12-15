#!/usr/bin/env python3
"""Shared Asterura constants, source readers and variant manifest.

This module is intentionally dependency-free (stdlib only) so every build
and page script can import it without pulling in fontTools/Shapely.
"""
from __future__ import annotations

import base64
import csv
import math
import struct
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "asterura-final"
STAGING = ROOT / "tools" / "out" / "variants"

SOURCE_CSV = ROOT / "hex-font.csv"
SOURCE_PUNCT = ROOT / "punct.csv"

VERSION = "1.001"
RELEASE_VERSION = "v1.0.1"
# Fixed head.created/head.modified for reproducible font binaries.
# 2026-12-13 00:00:00 UTC; override with SOURCE_DATE_EPOCH if needed.
BUILD_EPOCH = 1797120000
VENDOR_ID = "ASRA"
DESIGNER = "Mizura"
COPYRIGHT = 'Copyright 2026 Mizura, with Reserved Font Name "Asterura".'
LICENSE_NAME = "SIL Open Font License, Version 1.1"
LICENSE_URL = "https://openfontlicense.org"

# Unicode aliases that point at existing outlines.  Kept here so the build
# and the structural checker use the same table when the charset grows.
ALIASES = {
    0x00A0: "space",       # no-break space
    0x2010: "uni002D",     # hyphen
    0x2011: "uni002D",     # non-breaking hyphen
    0x2013: "uni002D",     # en dash
    0x2014: "uni002D",     # em dash
    0x2212: "uni002D",     # minus sign
    0x2018: "uni0027",     # left single quotation mark
    0x2019: "uni0027",     # right single quotation mark
    0x201C: "uni0022",     # left double quotation mark
    0x201D: "uni0022",     # right double quotation mark
}

CX = CY = 60.0
RAD = 40.0
SCALE = 10.0
BASE_Y = CY + RAD * math.sin(math.radians(60))
BAND = (BASE_Y - CY) * SCALE
DESCENDERS = set("gjpqy")

V = [
    (CX + RAD * math.cos(math.radians(120 - 60 * k)),
     CY - RAD * math.sin(math.radians(120 - 60 * k)))
    for k in range(6)
]
CENTER = (CX, CY)

# Fixed punctuation advances.  Kept here as the shared design table; the
# build can later read an advance column from punct.csv without touching
# the page generators.
PUNCT_ADV = {
    ".": 147, ",": 213, ":": 280, ";": 347, "-": 347, "!": 347, "?": 280,
    "'": 147, '"': 280, "(": 213, ")": 213, "/": 347, "*": 347, "+": 347,
    "\\": 347, "…": 480, "·": 147, "_": 480,
}


def segment_ends(seg_id: int):
    if seg_id <= 6:
        return V[seg_id - 1], V[seg_id % 6]
    return V[seg_id - 7], CENTER


def load_letters(path: Path = SOURCE_CSV):
    out = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            out[row["char"]] = [int(x) for x in row["edge_ids"].split()]
    return out


def load_categories(path: Path = SOURCE_CSV):
    with path.open(encoding="utf-8", newline="") as fh:
        return {row["char"]: row["category"] for row in csv.DictReader(fh)}


@dataclass(frozen=True)
class Punct:
    char: str
    parts: tuple[str, ...]
    advance: int


def load_punct(path: Path = SOURCE_PUNCT):
    out = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ch = row["char"]
            advance = int(row.get("advance") or PUNCT_ADV.get(ch, 280))
            out[ch] = Punct(ch, tuple(row["parts"].split()), advance)
    return out


def b64(path: Path):
    return base64.b64encode(Path(path).read_bytes()).decode()


def font_face(family: str, weight: int, path: Path, display: str = "block"):
    return (
        f'@font-face {{ font-family:"{family}"; '
        f'src:url("data:font/ttf;base64,{b64(path)}") format("truetype"); '
        f'font-weight:{weight}; font-style:normal; font-display:{display}; }}'
    )


def png_size(path: Path):
    """Return (width, height) from a PNG header without extra dependencies."""
    with Path(path).open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: not a PNG")
    return struct.unpack(">II", header[16:24])


@dataclass(frozen=True)
class Variant:
    filename: str
    stroke: int
    weight: int
    style: str
    family: str = "Asterura"
    margin: int = 30
    track: float = 0.36
    space: int = 520
    space_lower: int = 460
    stroke_style: str = "round"
    subdir: str = ""
    legacy_family: str = ""
    legacy_style: str = ""

    def package_path(self, base: Path = PACKAGE):
        return Path(base) / self.subdir / self.filename

    def legacy_family_name(self):
        return self.legacy_family or self.family

    def legacy_style_name(self):
        return self.legacy_style or self.style


WEIGHTS = [
    Variant("asterura-light.ttf", 28, 300, "Light",
            family="Asterura", legacy_family="Asterura Light", legacy_style="Regular"),
    Variant("asterura.ttf", 40, 400, "Regular", family="Asterura"),
    Variant("asterura-medium.ttf", 52, 500, "Medium",
            family="Asterura", legacy_family="Asterura Medium", legacy_style="Regular"),
    Variant("asterura-bold.ttf", 64, 700, "Bold", family="Asterura"),
    Variant("asterura-black.ttf", 84, 900, "Black",
            family="Asterura", legacy_family="Asterura Black", legacy_style="Regular"),
]

OPTICAL = [
    Variant("asterura-display.ttf", 40, 400, "Regular", "Asterura Display",
            30, 0.36, 520, 460, subdir="optical"),
    Variant("asterura-text.ttf", 48, 400, "Regular", "Asterura Text",
            40, 0.42, 500, 480, subdir="optical"),
    Variant("asterura-micro.ttf", 56, 400, "Regular", "Asterura Micro",
            44, 0.46, 500, 480, subdir="optical"),
]

ALL_VARIANTS = WEIGHTS + OPTICAL
