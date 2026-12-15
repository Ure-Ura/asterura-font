#!/usr/bin/env python3
"""Generate weight-family and optical-size comparison pages."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asterura_common import OPTICAL, PACKAGE, WEIGHTS, font_face

FINAL = PACKAGE


PAPER = """
:root{--paper:#f3ecdd;--ink:#211b15;--rust:#a9472d;--line:#cbbfa8;--muted:#6b5d4b}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);
padding:36px 44px 48px;font-family:ui-sans-serif,system-ui,"Segoe UI",sans-serif}
h1{font-size:22px;letter-spacing:.05em;margin:0 0 4px}
.sub{color:var(--muted);font-size:12px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:22px}
.row{display:grid;grid-template-columns:150px 1fr;gap:24px;border-top:1px solid var(--line);padding:16px 0;align-items:start}
.label{font:11px ui-monospace,Consolas,monospace;color:var(--rust);letter-spacing:.06em;text-transform:uppercase;padding-top:8px}
.big{font-family:Asterura;font-kerning:normal;font-synthesis:none;font-size:72px;line-height:1.0;white-space:nowrap}
.body{font-family:Asterura;font-kerning:normal;font-synthesis:none;font-size:24px;line-height:1.45;white-space:nowrap}
.note{font-size:12px;line-height:1.55;color:var(--muted);margin-top:12px}
"""


def weight_page():
    weights = [(v.weight, v.style, v.package_path()) for v in WEIGHTS]
    faces = "\n".join(font_face("Asterura", w, p) for w, _, p in weights)
    rows = []
    for w, name, _ in weights:
        rows.append(
            f'<section class="row"><div class="label">{name} / {w}</div>'
            f'<div><div class="big" style="font-weight:{w}">dog</div>'
            f'<div class="body" style="font-weight:{w}">The quick brown fox jumps over the lazy dog. 0123456789</div></div></section>'
        )
    doc = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>Asterura 字重家族</title><style>{faces}{PAPER}</style></head><body>
<h1>ASTERURA / WEIGHT FAMILY</h1>
<div class="sub">Light 300 · Regular 400 · Medium 500 · Bold 700 · Black 900</div>
{''.join(rows)}
<div class="note">Typographic family 统一为 Asterura；为兼容旧式 nameID 1 的 4 字体上限，Light/Medium/Black 的 legacy family 分别为 Asterura Light/Medium/Black，Regular/Bold 属于 Asterura。网页通过 @font-face 的 CSS family + font-weight 选档。</div>
</body></html>'''
    (FINAL / "weight-compare.html").write_text(doc, encoding="utf-8")
    print("wrote", FINAL / "weight-compare.html")


def optical_page():
    optical = [(v.family.replace("Asterura ", ""), v.package_path())
               for v in OPTICAL]
    faces = "\n".join(font_face(f"Asterura {name}", 400, p)
                       for name, p in optical)
    sizes = [(10, "The quick brown fox jumps over the lazy dog. 0123456789"),
             (12, "The quick brown fox jumps over the lazy dog. 0123456789"),
             (16, "The quick brown fox jumps over the lazy dog. 0123456789"),
             (24, "The quick brown fox jumps over the lazy dog. 0123456789"),
             (48, "dog"), (72, "dog")]
    header = ''.join(f'<div class="label">{name}</div>' for name, _ in optical)
    rows = []
    for size, text in sizes:
        cells = []
        for name, _ in optical:
            cells.append(
                f'<div class="opt" style="font-family:\'Asterura {name}\';font-size:{size}px">'
                f'{text}</div>'
            )
        rows.append(
            f'<section class="orow"><div class="label">{size} px</div>{"".join(cells)}</section>'
        )
    doc = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>Asterura 光学尺寸</title><style>{faces}
{PAPER}
.row,.orow{{display:grid;grid-template-columns:64px 1fr 1fr 1fr;gap:20px;border-top:1px solid var(--line);padding:14px 0;align-items:start}}
.orow .label{{padding-top:2px}}
.opt{{font-kerning:normal;font-synthesis:none;line-height:1.45;max-width:360px;overflow:hidden}}
.opt-head{{display:grid;grid-template-columns:64px 1fr 1fr 1fr;gap:20px;margin-top:18px;border-top:1px solid var(--line);padding-top:10px}}
</style></head><body>
<h1>ASTERURA / OPTICAL SIZE</h1>
<div class="sub">Display 40 / Text 48 / Micro 56 · d 0.36 / 0.42 / 0.46</div>
<div class="row"><div class="label">large</div>
<div class="big" style="font-family:'Asterura Display';font-size:64px">dog</div>
<div class="big" style="font-family:'Asterura Text';font-size:64px">dog</div>
<div class="big" style="font-family:'Asterura Micro';font-size:64px">dog</div></div>
<div class="opt-head"><div></div>{header}</div>
{''.join(rows)}
<div class="note">Display 更紧、笔画 40；Text 笔画 48、字距 0.42、字母边距 40；Micro 笔画 56、字距 0.46、边距 44。小字号应优先看 16px 以下三列。</div>
</body></html>'''
    (FINAL / "optical-compare.html").write_text(doc, encoding="utf-8")
    print("wrote", FINAL / "optical-compare.html")


if __name__ == "__main__":
    weight_page()
    optical_page()
