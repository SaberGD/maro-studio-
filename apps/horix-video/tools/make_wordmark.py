#!/usr/bin/env python3
"""HORIX's wordmark (the letters of apps/sg-ps/assets/horix-lockup.svg, without the falcon) as the two
PNGs the app shows on Import and About: ivory for dark themes, ink for light ones.

    pip install cairosvg
    python3 apps/horix-video/tools/make_wordmark.py
"""
from pathlib import Path

import cairosvg

HERE = Path(__file__).resolve().parent.parent
svg = (HERE.parent / "sg-ps/assets/horix-lockup.svg").read_text(encoding="utf-8")
assert 'viewBox="227 316 1334 1107"' in svg
svg = svg.replace('viewBox="227 316 1334 1107"', 'viewBox="227 1150 1334 277"')
out = HERE / "assets/brand"
out.mkdir(parents=True, exist_ok=True)
for name, text in (("horix-wordmark-white.png", svg), ("horix-wordmark-ink.png", svg.replace("#F3EFE8", "#141314"))):
    cairosvg.svg2png(bytestring=text.encode(), write_to=str(out / name), output_width=1334, output_height=277)
