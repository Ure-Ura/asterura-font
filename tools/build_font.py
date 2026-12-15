#!/usr/bin/env python3
"""Build Asterura TTFs from hex-font.csv + punct.csv.

The outlines come from stroking the 12-segment centreline network.  Spacing is
the editor's global convex-hull rule, compiled into both a legacy ``kern``
table (for older layout engines) and a GPOS ``kern`` feature (the modern
OpenType path).  Punctuation keeps its fixed advances.

The build also normalises the compatibility metadata: one set of vertical
metrics, OS/2 ranges, vendor ID, Panose, name records, cmap aliases for common
Unicode punctuation, and a ``gasp`` table for small-size rendering.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
from fontTools.ttLib.tables.O_S_2f_2 import Panose
from fontTools.ttLib.tables.ttProgram import Program
from shapely.geometry import LineString, Polygon, MultiPolygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asterura_common import (
    BASE_Y,
    BAND,
    ALIASES,
    BUILD_EPOCH,
    COPYRIGHT,
    CX,
    DESIGNER,
    LICENSE_NAME,
    LICENSE_URL,
    CY,
    DESCENDERS,
    ROOT,
    SCALE,
    VENDOR_ID,
    VERSION,
    WEIGHTS,
    load_letters,
    load_punct,
    segment_ends,
)

HULL_NORMALS = [
    (math.cos(math.radians(d)), math.sin(math.radians(d)))
    for d in (0, 30, 90, 150, 180, 210, 270, 330)
]


def hull_template(ids):
    """Restricted convex hull of the endpoints, centred on the template."""
    seen = set()
    pts = []
    for i in ids:
        a, b = segment_ends(i)
        for p in (a, b):
            x, y = p[0] - CX, p[1] - CY
            k = (round(x, 6), round(y, 6))
            if k not in seen:
                seen.add(k)
                pts.append((x, y))
    if not pts:
        return []
    poly = [(-100, -100), (100, -100), (100, 100), (-100, 100)]
    for nx, ny in HULL_NORMALS:
        h = max(x * nx + y * ny for x, y in pts)
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            da = a[0] * nx + a[1] * ny - h
            db = b[0] * nx + b[1] * ny - h
            if da <= 1e-9:
                out.append(a)
            if (da < 0 < db) or (db < 0 < da):
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t,
                            a[1] + (b[1] - a[1]) * t))
        poly = out
    clean = []
    for p in poly:
        q = clean[-1] if clean else None
        if not q or math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6:
            clean.append(p)
    if len(clean) > 1 and math.hypot(clean[0][0] - clean[-1][0],
                                     clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return clean


def hull_font(ids, descender=False):
    """Hull in font units, baseline-aligned like the specimen."""
    max_y = max(max(segment_ends(i)[0][1], segment_ends(i)[1][1]) for i in ids)
    shift = BAND if descender else 0.0
    return [(x * SCALE, (y - max_y) * SCALE + shift)
            for x, y in hull_template(ids)]


def _seg_cross(p1, p2, p3, p4):
    d = (p2[0] - p1[0]) * (p4[1] - p3[1]) - (p2[1] - p1[1]) * (p4[0] - p3[0])
    if abs(d) < 1e-12:
        return False
    t = ((p3[0] - p1[0]) * (p4[1] - p3[1]) -
         (p3[1] - p1[1]) * (p4[0] - p3[0])) / d
    u = ((p3[0] - p1[0]) * (p2[1] - p1[1]) -
         (p3[1] - p1[1]) * (p2[0] - p1[0])) / d
    return 0 <= t <= 1 and 0 <= u <= 1


def _point_in_poly(p, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        a, b = poly[i], poly[j]
        if ((a[1] > p[1]) != (b[1] > p[1])) and (
                p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]):
            inside = not inside
        j = i
    return inside


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy or 1
    u = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2
    u = max(0.0, min(1.0, u))
    return math.hypot(p[0] - (a[0] + dx * u), p[1] - (a[1] + dy * u))


def poly_dist(A, B, shift):
    """Closest distance between two convex hulls, B shifted along x."""
    Bs = [(x + shift, y) for x, y in B]
    # overlap?
    for i in range(len(A)):
        a1, a2 = A[i], A[(i + 1) % len(A)]
        for j in range(len(Bs)):
            if _seg_cross(a1, a2, Bs[j], Bs[(j + 1) % len(Bs)]):
                return 0.0
    if _point_in_poly(Bs[0], A) or _point_in_poly(A[0], Bs):
        return 0.0
    best = math.inf
    for i in range(len(A)):
        a, b = A[i], A[(i + 1) % len(A)]
        for p in Bs:
            best = min(best, _seg_dist(p, a, b))
    for i in range(len(B)):
        p = (B[i][0] + shift, B[i][1])
        q = (B[(i + 1) % len(B)][0] + shift, B[(i + 1) % len(B)][1])
        for a in A:
            best = min(best, _seg_dist(a, p, q))
    return best


def pair_center_distance(hull_a, hull_b, d):
    """Horizontal distance between template centres at hull gap d.

    At the same centre the hulls normally overlap (distance 0), so move B
    right until the gap reaches d; binary search only on that branch.
    """
    if poly_dist(hull_a, hull_b, 0) > d:
        return 0.0
    lo, hi = 0.0, BAND
    for _ in range(12):
        if poly_dist(hull_a, hull_b, hi) >= d:
            break
        hi *= 2
    for _ in range(42):
        mid = (lo + hi) / 2
        if poly_dist(hull_a, hull_b, mid) <= d:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _flat_join_buffer(lines, half, join_style, mitre_limit):
    """Flat-capped network stroke with real joins at shared vertices.

    A plain union of two-point segment buffers only gets caps at shared
    endpoints.  Here each pair of adjacent incident segments is buffered as
    one three-point polyline, which produces a proper miter/bevel at the
    vertex; the base segment rectangles fill the rest.
    """
    incident = {}
    geoms = []
    for line in lines:
        a, b = line.coords[0], line.coords[1]
        geoms.append(line.buffer(half, quad_segs=8,
                                 cap_style="flat", join_style="round"))
        incident.setdefault((round(a[0], 6), round(a[1], 6)), []).append(b)
        incident.setdefault((round(b[0], 6), round(b[1], 6)), []).append(a)

    for vkey, far_points in incident.items():
        # collapse duplicate directions / points
        uniq = {}
        for p in far_points:
            uniq[(round(p[0], 6), round(p[1], 6))] = p
        pts = list(uniq.values())
        if len(pts) < 2:
            continue
        v = vkey
        pts.sort(key=lambda p: math.atan2(p[1] - v[1], p[0] - v[0]))
        if len(pts) == 2:
            pairs = [(pts[0], pts[1])]
        else:
            pairs = [(pts[i], pts[(i + 1) % len(pts)])
                     for i in range(len(pts))]
        for a, b in pairs:
            path = LineString([a, v, b])
            geoms.append(path.buffer(
                half, quad_segs=8, cap_style="flat",
                join_style=join_style, mitre_limit=mitre_limit))
    return unary_union(geoms)


def glyph_from_parts(parts, stroke, margin=None, advance=None,
                     ink_bottom=None, descender_shift=0.0, punctuation=False,
                     cap_style="round", join_style="round", mitre_limit=5.0,
                     stroke_style="round", min_side_bearing=0.0):
    """Stroke a network of centre lines.

    Returns (glyph, advance, lsb).  ``stroke_style`` is ``round`` (current)
    or ``flat-miter`` / ``flat-bevel`` for the flat-ended variants.
    """
    half = stroke / 2.0
    lines = []
    for a, b in parts:
        ax, bx = a[0] * SCALE, b[0] * SCALE
        if punctuation:
            ay = (BASE_Y - a[1]) * SCALE
            by = (BASE_Y - b[1]) * SCALE
        else:
            ay = (ink_bottom - a[1]) * SCALE - descender_shift
            by = (ink_bottom - b[1]) * SCALE - descender_shift
        if abs(ax - bx) < 1e-9 and abs(ay - by) < 1e-9:
            continue
        lines.append(LineString([(ax, ay), (bx, by)]))

    if not lines:
        return None, 0, 0, 0

    if stroke_style == "flat-miter":
        buffered = _flat_join_buffer(lines, half, "mitre", mitre_limit)
    elif stroke_style == "flat-bevel":
        buffered = _flat_join_buffer(lines, half, "bevel", mitre_limit)
    else:
        merged = unary_union(lines)
        buffered = merged.buffer(half, quad_segs=8,
                                 cap_style=cap_style, join_style=join_style,
                                 mitre_limit=mitre_limit)
    if isinstance(buffered, Polygon):
        polys = [buffered]
    elif isinstance(buffered, MultiPolygon):
        polys = list(buffered.geoms)
    else:
        polys = [g for g in getattr(buffered, "geoms", [])
                 if isinstance(g, Polygon)]
    if not polys:
        return None, 0, 0, 0

    min_x, min_y, max_x, max_y = buffered.bounds
    width = max_x - min_x
    if advance is None:
        advance = int(round(width + 2 * margin))
    advance = int(round(advance))
    if min_side_bearing:
        advance = max(advance, int(math.ceil(width + 2 * min_side_bearing)))
    # Centre the ink, not the template, so every glyph keeps equal side
    # bearings.  Template-centring let wide letters poke 70 units past their
    # advance, which made punctuation rectangles collide with neighbours.
    shift = advance / 2.0 - (min_x + max_x) / 2.0

    pen = TTGlyphPen(None)
    for poly in polys:
        rings = [poly.exterior] + list(poly.interiors)
        for ring in rings:
            coords = list(ring.coords)
            if len(coords) < 4:
                continue
            pts = [(round(x + shift), round(y)) for x, y in coords[:-1]]
            # Remove duplicate points and zero-length segments introduced by
            # integer rounding; fontbakery flags them as overlapping paths.
            clean = []
            for pt in pts:
                if not clean or pt != clean[-1]:
                    clean.append(pt)
            if len(clean) > 1 and clean[0] == clean[-1]:
                clean.pop()
            if len(clean) < 3:
                continue
            pen.moveTo(clean[0])
            for pt in clean[1:]:
                pen.lineTo(pt)
            pen.closePath()

    lsb = int(round(min_x + shift))
    # Distance from glyph origin to the template centre (x=60).
    center = 600.0 + shift
    return pen.glyph(), advance, lsb, center


def build_one(out_path: Path, letters, punct, stroke: int, weight: int,
              style: str, margin: int, space_adv: int, space_lower_adv: int,
              track_gap: float = 0.36, cap_style: str = "round",
              join_style: str = "round", mitre_limit: float = 5.0,
              family: str = "Asterura", stroke_style: str = "round",
              legacy_family: str | None = None,
              legacy_style: str | None = None):
    glyphs = {}
    metrics = {}
    cmap = {}
    order = [".notdef", "space"]

    # .notdef: visible hollow box, so missing glyphs are obvious.
    pen = TTGlyphPen(None)
    pen.moveTo((100, 0))
    pen.lineTo((100, 600))
    pen.lineTo((500, 600))
    pen.lineTo((500, 0))
    pen.closePath()
    pen.moveTo((140, 40))
    pen.lineTo((460, 40))
    pen.lineTo((460, 560))
    pen.lineTo((140, 560))
    pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (600, 100)

    pen = TTGlyphPen(None)
    glyphs["space"] = pen.glyph()
    metrics["space"] = (space_adv, 0)
    cmap[0x20] = "space"

    letter_info = []
    for ch, ids in sorted(letters.items(), key=lambda kv: ord(kv[0])):
        name = "uni%04X" % ord(ch)
        parts = [segment_ends(i) for i in ids]
        ink_bottom = max(max(a[1], b[1]) for a, b in parts) if parts else BASE_Y
        desc = BAND if ch in DESCENDERS else 0.0
        glyph, adv, lsb, center = glyph_from_parts(
            parts, stroke, margin=margin, ink_bottom=ink_bottom,
            descender_shift=desc, cap_style=cap_style,
            join_style=join_style, mitre_limit=mitre_limit,
            stroke_style=stroke_style)
        if glyph is None:
            continue
        hull = hull_font(ids, ch in DESCENDERS)
        letter_info.append({
            "char": ch, "name": name, "advance": adv,
            "center": center, "hull": hull,
        })
        order.append(name)
        glyphs[name] = glyph
        metrics[name] = (adv, lsb)
        cmap[ord(ch)] = name

    for ch, pdata in sorted(punct.items(), key=lambda kv: ord(kv[0])):
        name = "uni%04X" % ord(ch)
        parts = []
        for item in pdata.parts:
            seg_id_s, part_s = item.split(".")
            seg_id, part = int(seg_id_s), int(part_s)
            a, b = segment_ends(seg_id)
            t0, t1 = part / 3.0, (part + 1) / 3.0
            pa = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            pb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            parts.append((pa, pb))
        # Bold punctuation gets the same 20-unit sidebearing as regular:
        # +24 advance at stroke 64.  Without this the bold gap is 38, not 50.
        punct_advance = pdata.advance + max(0, stroke - 40)
        glyph, adv, lsb, _center = glyph_from_parts(
            parts, stroke, advance=punct_advance, punctuation=True,
            cap_style=cap_style, join_style=join_style,
            mitre_limit=mitre_limit, stroke_style=stroke_style,
            min_side_bearing=20.0)
        if glyph is None:
            continue
        order.append(name)
        glyphs[name] = glyph
        metrics[name] = (adv, lsb)
        cmap[ord(ch)] = name

    # Common Unicode aliases.  The font has one set of straight punctuation
    # marks; map their typographic counterparts to the same outlines so
    # copy-pasted text does not produce missing glyphs.
    for codepoint, glyph_name in ALIASES.items():
        if glyph_name in glyphs:
            cmap[codepoint] = glyph_name

    first_char = min(cmap)
    last_char = max(cmap)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-450, lineGap=0)
    legacy_family = legacy_family or family
    legacy_style = legacy_style or style
    fb.setupNameTable({
        "familyName": legacy_family,
        "styleName": legacy_style,
        "uniqueFontIdentifier": f"{family} {style} {VERSION};{VENDOR_ID}",
        "fullName": f"{family} {style}",
        "psName": f"{family.replace(' ', '')}-{style}",
        "version": f"Version {VERSION}",
        "copyright": COPYRIGHT,
        "manufacturer": DESIGNER,
        "designer": DESIGNER,
        "description": f"{family} is a 12-segment hexagonal typeface.",
        "licenseDescription": f"Licensed under the {LICENSE_NAME}.",
        "licenseInfoURL": LICENSE_URL,
        "sampleText": "The quick brown fox jumps over the lazy dog. 0123456789",
        "typographicFamily": family,
        "typographicSubfamily": style,
    }, mac=False)
    fb.setupOS2(
        sTypoAscender=900, sTypoDescender=-450, sTypoLineGap=0,
        usWinAscent=900, usWinDescent=450,
        # OS/2 asks for the ink height, not the centreline height.
        sxHeight=round(346 + stroke / 2),
        sCapHeight=round(693 + stroke / 2),
        usWeightClass=weight,
        fsSelection=(32 if weight >= 700 else 64),
        usFirstCharIndex=first_char, usLastCharIndex=last_char,
    )
    fb.setupPost(underlinePosition=-100, underlineThickness=50)
    fb.setupMaxp()
    font = fb.font
    font["head"].fontRevision = float(VERSION)
    font["head"].macStyle = 1 if weight >= 700 else 0

    os2 = font["OS/2"]
    os2.version = 4                 # required for fsSelection bit 7
    os2.fsSelection = (32 if weight >= 700 else 64) | 0x80
    os2.fsType = 0                  # installable embedding
    os2.usWidthClass = 5
    os2.usMaxContext = 2            # one pair of glyphs
    os2.ulUnicodeRange1 = (1 << 0) | (1 << 1) | (1 << 31)
    os2.ulCodePageRange1 = 1        # Latin 1 (CP1252)
    os2.achVendID = VENDOR_ID
    os2.panose = Panose()
    os2.panose.bFamilyType = 2      # Latin text
    os2.panose.bSerifStyle = 0
    os2.panose.bWeight = (
        3 if weight <= 300 else 5 if weight <= 400 else
        6 if weight <= 500 else 8 if weight <= 700 else 9
    )
    os2.panose.bProportion = 0
    os2.panose.bContrast = 0
    os2.panose.bStrokeVariation = 0
    os2.panose.bArmStyle = 0
    os2.panose.bLetterForm = 0
    os2.panose.bMidline = 0
    os2.panose.bXHeight = 0

    # Report the actual ink heights for the chosen stroke style.
    glyf_table = font["glyf"]
    if "uni0041" in glyf_table and hasattr(glyf_table["uni0041"], "yMax"):
        os2.sCapHeight = glyf_table["uni0041"].yMax
    if "uni0078" in glyf_table and hasattr(glyf_table["uni0078"], "yMax"):
        os2.sxHeight = glyf_table["uni0078"].yMax

    gasp = newTable("gasp")
    gasp.version = 1
    # grayscale + symmetric smoothing; there are no explicit instructions
    gasp.gaspRange = {0xFFFF: 0x000A}
    font["gasp"] = gasp

    # Smart dropout control: the standard 7-byte prep program fontbakery
    # expects.  It keeps thin monoline strokes from disappearing at small
    # ppem values even without full hinting.
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromBytecode(b"\xb8\x01\xff\x85\xb0\x04\x8d")
    font["prep"] = prep

    # Global hull spacing, applied to every letter/digit pair.
    # This is the algorithm from the editor's specimen, not hand-tuned
    # exceptions for individual pairs.
    d = track_gap * BAND
    kern_pairs = {}
    for a in letter_info:
        for b in letter_info:
            s = pair_center_distance(a["hull"], b["hull"], d)
            k = int(round(s - b["center"] + a["center"] - a["advance"]))
            if k:
                kern_pairs[(a["name"], b["name"])] = k

    # Case-aware word space: a space followed by a lowercase word uses the
    # tighter lower-case value.  Pairing the space with the *first letter*
    # keeps the decision local and works in both GPOS and legacy kern.
    space_delta = space_lower_adv - space_adv
    if space_delta:
        for ch in "abcdefghijklmnopqrstuvwxyz":
            name = "uni%04X" % ord(ch)
            if name in glyphs:
                kern_pairs[("space", name)] = space_delta

    # Legacy kern table for older layout engines.  Spec-compliant engines
    # prefer the GPOS kern feature below when both are present.
    if kern_pairs:
        kern = newTable("kern")
        kern.version = 0
        sub = KernTable_format_0()
        sub.version = 0
        sub.coverage = 1
        sub.format = 0
        sub.kernTable = kern_pairs
        kern.kernTables = [sub]
        font["kern"] = kern

    # Modern GPOS kern feature.  Same values, same global rule.
    if kern_pairs:
        fea = ["languagesystem DFLT dflt;", "languagesystem latn dflt;",
               "feature kern {"]
        for (left, right), value in kern_pairs.items():
            fea.append(f"    pos {left} {right} {value};")
        fea.append("} kern;")
        addOpenTypeFeaturesFromString(font, "\n".join(fea))

    # Negative total advances are legal in OpenType, but some legacy layout
    # engines clamp them.  Report the affected pairs so they get tested in
    # the apps people actually use.
    negative = []
    for a in letter_info:
        for b in letter_info:
            k = kern_pairs.get((a["name"], b["name"]), 0)
            total = a["advance"] + k
            if total < 0:
                negative.append((a["char"], b["char"], total))
    if negative:
        sample = ", ".join(f"{a}{b}={v}" for a, b, v in negative[:6])
        print(f"  note: {len(negative)} pairs have advance+kern < 0 "
              f"({sample})")

    head = font["head"]
    # TrueType head timestamps count seconds from 1904-01-01, not the Unix
    # epoch.  Add the 2,082,844,800-second offset so the stored date is 2026.
    unix_epoch = int(os.environ.get("SOURCE_DATE_EPOCH", BUILD_EPOCH))
    head.created = head.modified = unix_epoch + 2082844800

    out_path.parent.mkdir(parents=True, exist_ok=True)
    font.save(out_path)
    print(f"wrote {out_path}  glyphs={len(order)} cmap={len(cmap)} "
          f"kern={len(kern_pairs)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(ROOT / "tools" / "out"))
    ap.add_argument("--margin", type=int, default=30)
    ap.add_argument("--space", type=int, default=520,
                    help="word space before an uppercase word")
    ap.add_argument("--space-lower", type=int, default=460,
                    help="word space before a lowercase word")
    ap.add_argument("--stroke-style", default="round",
                    choices=["round", "flat-miter", "flat-bevel"])
    ap.add_argument("--mitre-limit", type=float, default=2.5)
    args = ap.parse_args()

    letters = load_letters()
    punct = load_punct()
    out = Path(args.out_dir)
    style_kwargs = dict(
        cap_style="flat" if args.stroke_style != "round" else "round",
        join_style=("mitre" if args.stroke_style == "flat-miter"
                    else "bevel" if args.stroke_style == "flat-bevel"
                    else "round"),
        mitre_limit=args.mitre_limit,
        stroke_style=args.stroke_style,
    )

    for variant in WEIGHTS:
        if variant.filename not in ("asterura.ttf", "asterura-bold.ttf"):
            continue
        build_one(
            out / variant.filename, letters, punct,
            variant.stroke, variant.weight, variant.style,
            args.margin, args.space, args.space_lower,
            track_gap=variant.track, family=variant.family,
            legacy_family=variant.legacy_family_name(),
            legacy_style=variant.legacy_style_name(),
            **style_kwargs,
        )


if __name__ == "__main__":
    main()
