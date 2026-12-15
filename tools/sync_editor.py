#!/usr/bin/env python3
"""Refresh the editor's embedded DATA / PUNCT_DATA / PUNCT_ADV from source CSVs."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asterura_common import ROOT, load_letters, load_punct

TARGETS = [ROOT / "editor.html"]
DATA_RE = re.compile(r"const DATA = \[.*?\];", re.S)
PUNCT_RE = re.compile(r"const PUNCT_DATA = \[.*?\];", re.S)
ADV_RE = re.compile(r"const PUNCT_ADV = \{.*?\};", re.S)


def sync(path: Path):
    if not path.exists():
        return
    letters = load_letters()
    # preserve the editor's upper/lower/digit order and category labels
    rows = []
    for ch, ids in letters.items():
        category = ("upper" if "A" <= ch <= "Z" else
                    "lower" if "a" <= ch <= "z" else "digit")
        rows.append([ch, category, ids])
    punct_data = load_punct()
    punct_rows = [[p.char, " ".join(p.parts)] for p in punct_data.values()]
    advances = {p.char: p.advance for p in punct_data.values()}

    text = path.read_text(encoding="utf-8")
    data_js = "const DATA = " + json.dumps(rows, ensure_ascii=False) + ";"
    punct_js = "const PUNCT_DATA = " + json.dumps(punct_rows, ensure_ascii=False) + ";"
    adv_js = "const PUNCT_ADV = " + json.dumps(advances, ensure_ascii=False) + ";"
    text = DATA_RE.sub(lambda _: data_js, text, count=1)
    text = PUNCT_RE.sub(lambda _: punct_js, text, count=1)
    text = ADV_RE.sub(lambda _: adv_js, text, count=1)
    path.write_text(text, encoding="utf-8")
    print("synced", path)


def main():
    for path in TARGETS:
        sync(path)


if __name__ == "__main__":
    main()
