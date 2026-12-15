#!/usr/bin/env python3
"""Generate the Asterura specimen poster (self-contained HTML)."""
from __future__ import annotations

import argparse
import html
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asterura_common import (
    CX, CY, PACKAGE, RELEASE_VERSION, VERSION, b64, load_letters,
    load_punct, segment_ends,
)

OUT = PACKAGE / "specimen.html"

PALETTES = {
    "cobalt": {
        "paper": "#efeee7", "ink": "#0f0f10", "paper_ink": "#f4f2ea",
        "accent": "#2438ff", "accent_ink": "#f4f2ea", "accent2": "#a9472d",
        "glow": "#5b6cff", "muted": "#6b6b64", "line": "#c9c8bd",
        "dark_line": "#34343a",
    },
    "editorial": {
        "paper": "#f3ecdd", "ink": "#211b15", "paper_ink": "#f8f2e4",
        "accent": "#a9472d", "accent_ink": "#f8f2e4", "accent2": "#1f5c45",
        "glow": "#e0a26b", "muted": "#6b5d4b", "line": "#cbbfa8",
        "dark_line": "#3a332c",
    },
    "vermillion": {
        "paper": "#f1ede2", "ink": "#141414", "paper_ink": "#f7f3e8",
        "accent": "#c9301c", "accent_ink": "#fff8ef", "accent2": "#2438ff",
        "glow": "#ff6a4d", "muted": "#6d675d", "line": "#ccc5b5",
        "dark_line": "#37332f",
    },
    "forest": {
        "paper": "#ece8dc", "ink": "#141f19", "paper_ink": "#f3f0e6",
        "accent": "#1f5c45", "accent_ink": "#f3f0e6", "accent2": "#c2672f",
        "glow": "#7ec9a1", "muted": "#5d665e", "line": "#c8c4b4",
        "dark_line": "#2f3b33",
    },
    "midnight": {
        "paper": "#eae7df", "ink": "#11131a", "paper_ink": "#f2f0e8",
        "accent": "#9a6510", "band": "#d99a1e", "accent_ink": "#11131a",
        "accent2": "#3f6da8", "glow": "#f0b63c", "muted": "#66666c",
        "line": "#c9c6bb", "dark_line": "#2e323c",
    },
}

PUNCT_GROUPS = [
    ("Punctuation", list(".,:;!?'\"()/*+-\\…·_")),
    ("ASCII marks", list("#$%&<=>@[]^`{|}~")),
    ("Currency & legal", list("€£¥¢©®™°±×÷•§¶")),
    ("Math & arrows", list("≤≥≠∞←→↑↓")),
]


def rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def seg(i):
    return segment_ends(i)


def esc(s):
    return html.escape(str(s), quote=True)


def letters_grid(chars, total_cells=13):
    cells = "".join(
        f'<div class="cell"><span class="glyph">{esc(ch)}</span></div>' for ch in chars
    )
    for _ in range(total_cells - len(chars)):
        cells += '<div class="cell empty"></div>'
    return cells


def segment_labels():
    labels = {}
    for i in range(1, 13):
        a, b = seg(i)
        if i <= 6:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = mx - CX, my - CY
            ln = math.hypot(dx, dy) or 1
            labels[i] = (mx + dx / ln * 8.5, my + dy / ln * 8.5)
        else:
            k = i - 7
            ang = math.radians(120 - 60 * k + 16)
            labels[i] = (CX + 24 * math.cos(ang), CY - 24 * math.sin(ang))
    return labels


def glyph_svg(ids, *, numbers=False, cls="glyph-svg", label=""):
    ids = list(ids)
    parts = []
    labels = segment_labels() if numbers else {}
    for i in range(1, 13):
        a, b = seg(i)
        line_cls = "seg sel" if i in ids else "seg faint"
        parts.append(
            f'<line class="{line_cls}" x1="{a[0]:.2f}" y1="{a[1]:.2f}" '
            f'x2="{b[0]:.2f}" y2="{b[1]:.2f}"/>'
        )
        if numbers:
            x, y = labels[i]
            num_cls = "num selnum" if i in ids else "num"
            parts.append(f'<text class="{num_cls}" x="{x:.2f}" y="{y:.2f}">{i}</text>')
    parts.append(f'<circle class="dot" cx="{CX}" cy="{CY}" r="2.2"/>')
    return (
        f'<svg class="{cls}" viewBox="0 0 120 120" aria-label="{esc(label)}">'
        + "".join(parts) + "</svg>"
    )


CSS = """
  * { box-sizing:border-box; }
  html, body { margin:0; background:var(--paper); color:var(--ink); }
  body { font-family:var(--sans); }
  .page { width:1600px; height:2050px; margin:0 auto; display:flex; flex-direction:column; overflow:hidden; }

  .hero {
    flex:0 0 480px; background:var(--ink); color:var(--paper-ink);
    display:grid; grid-template-columns:400px 1fr; gap:44px;
    padding:28px 64px 22px;
  }
  .hero-art { position:relative; min-width:0; }
  .hero-svg { display:block; width:390px; height:390px; overflow:visible; }
  .seg { fill:none; stroke-linecap:round; stroke-linejoin:round; }
  .hero-svg .seg.faint { stroke:var(--glow); stroke-width:1.0; opacity:.55; }
  .hero-svg .seg.sel { stroke:var(--paper-ink); stroke-width:10; }
  .hero-svg text { font-family:var(--sans); font-size:4.4px; text-anchor:middle; dominant-baseline:middle; }
  .hero-svg .num { fill:var(--glow); opacity:.9; }
  .hero-svg .selnum { font-weight:700; opacity:1; }
  .hero-svg .dot { fill:var(--glow); }
  .hero-meta {
    display:flex; justify-content:space-between; width:390px; margin-top:4px;
    font-size:12.5px; letter-spacing:.04em; color:var(--glow);
  }

  .hero-copy { min-width:0; display:flex; flex-direction:column; }
  .brand {
    font-family:"Asterura"; font-weight:700; font-size:128px; line-height:1.0;
    color:var(--paper-ink); white-space:nowrap;
  }
  .cn { font-family:var(--serif); font-size:30px; letter-spacing:.12em; margin-top:6px; }
  .statement {
    font-family:"Asterura"; font-size:50px; line-height:1.0;
    margin-top:14px; color:var(--paper-ink);
  }
  .sub {
    font-size:17px; line-height:1.4; color:rgba(248,247,242,.68);
    margin-top:10px; max-width:760px;
  }
  .facts {
    display:grid; grid-template-columns:repeat(4,1fr); gap:18px;
    margin-top:auto; padding-top:12px; border-top:1px solid var(--dark-line);
  }
  .facts b {
    display:block; font-family:"Asterura"; font-weight:400; font-size:52px;
    line-height:.9; color:var(--paper-ink);
  }
  .facts span {
    display:block; margin-top:4px; font-size:11px; letter-spacing:.12em;
    text-transform:uppercase; color:rgba(248,247,242,.55);
  }

  .section-head {
    display:flex; align-items:baseline; justify-content:space-between; gap:24px;
    margin-bottom:8px;
  }
  .section-head h2 {
    margin:0; font-size:30px; font-weight:700; line-height:1; letter-spacing:-.03em;
  }
  .section-head span { font-size:12px; letter-spacing:.06em; color:var(--muted); }

  .construction {
    flex:0 0 230px; background:var(--band); color:var(--accent-ink);
    padding:18px 64px 14px;
  }
  .construction .section-head { margin-bottom:10px; }
  .construction .section-head span { color:var(--accent-ink); opacity:.72; }
  .construct-grid {
    display:grid; grid-template-columns:150px repeat(3, 146px) 1fr;
    gap:18px; align-items:stretch;
  }
  .construct-intro { display:flex; flex-direction:column; }
  .mini-svg { display:block; width:128px; height:128px; }
  .on-accent .seg.faint { stroke:var(--accent-ink); stroke-width:1.3; opacity:.42; }
  .on-accent .seg.sel { stroke:var(--accent-ink); stroke-width:10; }
  .on-accent text { font-family:var(--sans); font-size:4.4px; text-anchor:middle; dominant-baseline:middle; }
  .on-accent .num { fill:var(--accent-ink); opacity:.78; }
  .on-accent .dot { fill:var(--accent-ink); }
  .construct-intro p {
    margin:4px 0 0; font-size:11px; line-height:1.35; text-transform:uppercase;
    letter-spacing:.08em; opacity:.8;
  }
  .construct-card {
    border:1px solid var(--accent-line); background:var(--accent-soft);
    padding:6px 8px; display:flex; flex-direction:column; align-items:center;
  }
  .construct-card svg { width:108px; height:108px; display:block; }
  .card-label { display:flex; align-items:baseline; gap:8px; margin-top:2px; }
  .card-label b { font-size:15px; }
  .card-label code { font:10px ui-monospace,Consolas,monospace; opacity:.85; }
  .construct-facts { display:flex; flex-direction:column; justify-content:center; gap:8px; }
  .construct-facts div { display:flex; align-items:baseline; gap:10px; }
  .construct-facts b { font-size:23px; line-height:1; }
  .construct-facts span { font-size:11px; letter-spacing:.08em; text-transform:uppercase; opacity:.75; }

  .alphabet { flex:0 0 380px; padding:14px 64px 10px; border-bottom:1px solid var(--line); }
  .alpha-block { margin-top:3px; }
  .alpha-label {
    display:flex; justify-content:space-between; align-items:baseline;
    font-size:10.5px; letter-spacing:.14em; text-transform:uppercase;
    line-height:1.1; color:var(--muted); margin-bottom:2px;
  }
  .alpha-label em { font-style:normal; letter-spacing:.06em; color:var(--accent); }
  .alpha-grid { display:grid; grid-template-columns:repeat(13,1fr); }
  .cell {
    height:52px; display:flex; align-items:center; justify-content:center;
    border-bottom:1px solid var(--line-soft); border-left:1px solid var(--line-soft);
  }
  .cell:nth-child(13n+1) { border-left:0; }
  .cell .glyph { font-family:"Asterura"; font-size:52px; line-height:1; }

  .in-use { flex:0 0 270px; padding:16px 64px 12px; border-bottom:1px solid var(--line); }
  .display-line { font-family:"Asterura"; font-size:56px; line-height:1.0; white-space:nowrap; }
  .upper-line {
    font-family:"Asterura"; font-size:30px; line-height:1.1; margin-top:4px;
    color:var(--accent); white-space:nowrap;
  }
  .small-lines {
    font-family:"Asterura"; font-size:19px; line-height:1.38; margin-top:5px;
    color:var(--ink);
  }
  .kern-strip {
    display:flex; align-items:baseline; gap:16px; margin-top:8px; padding-top:8px;
    border-top:1px solid var(--line);
  }
  .kern-strip span {
    font-size:10.5px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted);
    white-space:nowrap;
  }
  .kern-strip b { font-family:"Asterura"; font-weight:400; font-size:31px; line-height:1; }

  .family { flex:0 0 380px; padding:16px 64px 10px; border-bottom:1px solid var(--line); }
  .weight-row {
    display:grid; grid-template-columns:122px 1fr 88px; align-items:baseline; gap:12px;
    height:37px; border-bottom:1px solid var(--line-soft);
  }
  .w-label { font-size:11px; letter-spacing:.08em; text-transform:uppercase; white-space:nowrap; }
  .w-label em { font-style:normal; color:var(--accent); }
  .weight-sample { font-family:"Asterura"; font-size:31px; line-height:1.05; white-space:nowrap; }
  .weight-sample.light { font-weight:300; }
  .weight-sample.regular { font-weight:400; }
  .weight-sample.medium { font-weight:500; }
  .weight-sample.bold { font-weight:700; }
  .weight-sample.black { font-weight:900; }
  .w-metric { font:10.5px ui-monospace,Consolas,monospace; color:var(--muted); text-align:right; }
  .optical { display:grid; grid-template-columns:repeat(3,1fr); gap:18px; margin-top:10px; }
  .optical-card { border-top:2px solid var(--accent); padding-top:6px; }
  .o-head { display:flex; justify-content:space-between; align-items:baseline; gap:10px; }
  .o-head b { font-size:14px; letter-spacing:.02em; }
  .o-head code { font:10.5px ui-monospace,Consolas,monospace; color:var(--muted); }
  .o-sample { font-size:44px; line-height:1.05; margin-top:2px; white-space:nowrap; }
  .o-desc { font-size:11.5px; color:var(--muted); margin-top:1px; }

  .marks { flex:0 0 220px; padding:14px 64px 10px; border-bottom:1px solid var(--line); }
  .marks .section-head { margin-bottom:4px; }
  .marks .section-head h2 { font-size:28px; }
  .mark-groups { display:grid; grid-template-columns:1fr 1fr; gap:2px 32px; }
  .mark-group {
    display:grid; grid-template-columns:132px 1fr; align-items:center;
    border-bottom:1px solid var(--line-soft); padding:5px 0;
  }
  .mg-label {
    display:flex; align-items:baseline; gap:6px; font-size:9.5px;
    letter-spacing:.08em; text-transform:uppercase; color:var(--muted);
    white-space:nowrap;
  }
  .mg-label em { font-style:normal; color:var(--accent); }
  .mg-glyphs { display:flex; align-items:center; gap:2px; }
  .mg-cell { width:30px; height:42px; display:flex; align-items:center; justify-content:center; }
  .mg-glyph { font-family:"Asterura"; font-size:35px; line-height:1; }
  .psentence {
    font-family:"Asterura"; font-size:29px; line-height:1.2; margin-top:10px; white-space:nowrap;
  }

  footer {
    flex:1 1 auto; min-height:50px; background:var(--ink); color:var(--paper-ink);
    padding:0 64px; display:flex; align-items:center; justify-content:space-between; gap:20px;
    font-size:11.5px; letter-spacing:.03em; color:rgba(248,247,242,.62);
  }
  footer b { color:var(--paper-ink); font-weight:600; }
  footer .sep { color:var(--glow); }
"""


def generate(palette_name="editorial", out=OUT):
    palette = PALETTES[palette_name]
    letters = load_letters()
    punct = list(load_punct())
    punct_count = len(punct)

    reg = b64(PACKAGE / "asterura.ttf")
    light = b64(PACKAGE / "asterura-light.ttf")
    medium = b64(PACKAGE / "asterura-medium.ttf")
    bold = b64(PACKAGE / "asterura-bold.ttf")
    black = b64(PACKAGE / "asterura-black.ttf")
    display = b64(PACKAGE / "optical" / "asterura-display.ttf")
    text = b64(PACKAGE / "optical" / "asterura-text.ttf")
    micro = b64(PACKAGE / "optical" / "asterura-micro.ttf")

    font_faces = """
  @font-face { font-family:"Asterura"; src:url("data:font/ttf;base64,__LIGHT__") format("truetype"); font-weight:300; font-display:block; }
  @font-face { font-family:"Asterura"; src:url("data:font/ttf;base64,__REG__") format("truetype"); font-weight:400; font-display:block; }
  @font-face { font-family:"Asterura"; src:url("data:font/ttf;base64,__MEDIUM__") format("truetype"); font-weight:500; font-display:block; }
  @font-face { font-family:"Asterura"; src:url("data:font/ttf;base64,__BOLD__") format("truetype"); font-weight:700; font-display:block; }
  @font-face { font-family:"Asterura"; src:url("data:font/ttf;base64,__BLACK__") format("truetype"); font-weight:900; font-display:block; }
  @font-face { font-family:"Asterura Display"; src:url("data:font/ttf;base64,__DISPLAY__") format("truetype"); font-weight:400; font-display:block; }
  @font-face { font-family:"Asterura Text"; src:url("data:font/ttf;base64,__TEXT__") format("truetype"); font-weight:400; font-display:block; }
  @font-face { font-family:"Asterura Micro"; src:url("data:font/ttf;base64,__MICRO__") format("truetype"); font-weight:400; font-display:block; }
"""
    for key, value in {
        "__LIGHT__": light, "__REG__": reg, "__MEDIUM__": medium,
        "__BOLD__": bold, "__BLACK__": black, "__DISPLAY__": display,
        "__TEXT__": text, "__MICRO__": micro,
    }.items():
        font_faces = font_faces.replace(key, value)

    p = palette
    root_css = f"""
  :root {{
    --paper:{p['paper']}; --ink:{p['ink']}; --paper-ink:{p['paper_ink']};
    --accent:{p['accent']}; --band:{p.get('band', p['accent'])};
    --accent-ink:{p['accent_ink']}; --accent2:{p['accent2']};
    --glow:{p['glow']}; --muted:{p['muted']}; --line:{p['line']};
    --line-soft:{rgba(p['line'], .55)};
    --dark-line:{p['dark_line']};
    --accent-line:{rgba(p['accent_ink'], .38)};
    --accent-soft:{rgba(p['accent_ink'], .08)};
    --sans:"Segoe UI","Microsoft YaHei",Arial,sans-serif;
    --serif:"Songti SC","Noto Serif SC","SimSun",serif;
  }}
"""

    upper = [ch for ch, ids in letters.items() if "A" <= ch <= "Z"]
    lower = [ch for ch, ids in letters.items() if "a" <= ch <= "z"]
    digits = [ch for ch, ids in letters.items() if ch.isdigit()]

    construct_cards = "".join(
        f'<div class="construct-card">{glyph_svg(letters[ch], cls="card-svg", label=ch)}'
        f'<div class="card-label"><b>{ch}</b>'
        f'<code>{" ".join(str(i) for i in letters[ch])}</code></div></div>'
        for ch in "AOR"
    )

    weights = [
        ("Light", "300", "light", "28"),
        ("Regular", "400", "regular", "40"),
        ("Medium", "500", "medium", "52"),
        ("Bold", "700", "bold", "64"),
        ("Black", "900", "black", "84"),
    ]
    weight_html = "".join(
        f'<div class="weight-row"><span class="w-label">{label} <em>{num}</em></span>'
        f'<span class="weight-sample {slug}">the quick brown fox jumps over the lazy dog 0123456789</span>'
        f'<span class="w-metric">stroke {stroke}</span></div>'
        for label, num, slug, stroke in weights
    )

    optical = [
        ("Display", "Asterura Display", "stroke 40 · d 0.36 · margin 30",
         "Headlines, posters, 24px and above"),
        ("Text", "Asterura Text", "stroke 48 · d 0.42 · margin 40",
         "Body copy, 14–24px"),
        ("Micro", "Asterura Micro", "stroke 56 · d 0.46 · margin 44",
         "Small sizes, 10–14px"),
    ]
    optical_html = "".join(
        f'<div class="optical-card"><div class="o-head"><b>{label}</b><code>{spec}</code></div>'
        f'<div class="o-sample" style="font-family:\'{family}\'">dog / ASTERURA</div>'
        f'<div class="o-desc">{desc}</div></div>'
        for label, family, spec, desc in optical
    )

    punct_set = set(punct)
    group_html = []
    for name, chars in PUNCT_GROUPS:
        chars = [ch for ch in chars if ch in punct_set]
        cells = "".join(
            f'<div class="mg-cell"><span class="mg-glyph">{esc(ch)}</span></div>'
            for ch in chars
        )
        group_html.append(
            f'<div class="mark-group"><div class="mg-label"><span>{esc(name)}</span>'
            f'<em>{len(chars):02d}</em></div><div class="mg-glyphs">{cells}</div></div>'
        )
    grouped = set().union(*(set(chars) for _, chars in PUNCT_GROUPS))
    other = [ch for ch in punct if ch not in grouped]
    if other:
        cells = "".join(
            f'<div class="mg-cell"><span class="mg-glyph">{esc(ch)}</span></div>'
            for ch in other
        )
        group_html.append(
            f'<div class="mark-group"><div class="mg-label"><span>Other</span>'
            f'<em>{len(other):02d}</em></div><div class="mg-glyphs">{cells}</div></div>'
        )

    body = f"""
<div class="page">
  <section class="hero">
    <div class="hero-art">
      {glyph_svg(letters["A"], numbers=True, cls="hero-svg", label="A constructed from 12 segments")}
      <div class="hero-meta">
        <span>A = 1 · 2 · 3 · 5 · 6 · 9</span>
        <span>6 edges + 6 spokes / 12 segments</span>
      </div>
    </div>
    <div class="hero-copy">
      <div class="brand">ASTERURA</div>
      <div class="cn">星阵</div>
      <div class="statement">Twelve lines.<br>No curves.</div>
      <div class="sub">A 12-segment hexagonal typeface. Every letter is a subset of six edges and six spokes, drawn with one geometry from A to Z.</div>
      <div class="facts">
        <div><b>05</b><span>weights</span></div>
        <div><b>03</b><span>optical sizes</span></div>
        <div><b>62</b><span>letters &amp; digits</span></div>
        <div><b>{punct_count:02d}</b><span>marks</span></div>
      </div>
    </div>
  </section>

  <section class="construction on-accent">
    <div class="section-head"><h2>Construction</h2><span>Every glyph is a subset of the same twelve lines</span></div>
    <div class="construct-grid">
      <div class="construct-intro">
        {glyph_svg([], numbers=True, cls="mini-svg", label="12-segment template")}
        <p>6 edges + 6 spokes / 12 segments</p>
      </div>
      {construct_cards}
      <div class="construct-facts">
        <div><b>12</b><span>segments per template</span></div>
        <div><b>3870</b><span>kern pairs</span></div>
        <div><b>520 / 460</b><span>word space</span></div>
      </div>
    </div>
  </section>

  <section class="alphabet">
    <div class="section-head"><h2>Alphabet</h2><span>62 letters and digits · complete Latin set</span></div>
    <div class="alpha-block">
      <div class="alpha-label"><span>Uppercase</span><em>A–Z · 26</em></div>
      <div class="alpha-grid">{letters_grid(upper)}</div>
    </div>
    <div class="alpha-block">
      <div class="alpha-label"><span>Lowercase</span><em>a–z · 26</em></div>
      <div class="alpha-grid">{letters_grid(lower)}</div>
    </div>
    <div class="alpha-block">
      <div class="alpha-label"><span>Digits</span><em>0–9 · 10</em></div>
      <div class="alpha-grid">{letters_grid(digits)}</div>
    </div>
  </section>

  <section class="in-use">
    <div class="section-head"><h2>In use</h2><span>Kerning on, no tracking tricks</span></div>
    <div class="display-line">The quick brown fox jumps over the lazy dog.</div>
    <div class="upper-line">THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG. 0123456789</div>
    <div class="small-lines">Sphinx of black quartz, judge my vow. Pack my box with five dozen liquor jugs.<br>How vexingly quick daft zebras jump — 120 glyphs / 129 cmap.</div>
    <div class="kern-strip"><span>Kerning</span><b>AVATAR · Tokyo · Wave · 7.9 — 3870 kern pairs</b></div>
  </section>

  <section class="family">
    <div class="section-head"><h2>Weights &amp; optical sizes</h2><span>Five cuts · three optical families</span></div>
    <div class="weights">{weight_html}</div>
    <div class="optical">{optical_html}</div>
  </section>

  <section class="marks">
    <div class="section-head"><h2>Marks</h2><span>{punct_count} punctuation and symbol marks</span></div>
    <div class="mark-groups">{''.join(group_html)}</div>
    <div class="psentence">On 7 May 2026, 3 cats &amp; 8 dogs ate 45 fish, 90 bones and 12 mice.</div>
  </section>

  <footer>
    <span><b>Asterura / 星阵</b> &nbsp;<span class="sep">/</span>&nbsp; 12-segment hexagonal typeface</span>
    <span><b>{RELEASE_VERSION}</b> &nbsp;·&nbsp; font {VERSION} &nbsp;·&nbsp; 120 glyphs / 129 cmap &nbsp;·&nbsp; 8-face TTC</span>
    <span>Mizura, 2026 &nbsp;·&nbsp; OFL 1.1 / MIT</span>
  </footer>
</div>
"""

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Asterura Specimen · {palette_name}</title>
<style>{font_faces}{root_css}{CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_doc, encoding="utf-8")
    print("wrote", out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--palette", default="editorial", choices=sorted(PALETTES))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args(argv)
    generate(args.palette, args.out)


if __name__ == "__main__":
    main()
