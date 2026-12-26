"""Generate a README header SVG: big title, subtitle and coloured pills.

Usage: python make_header.py out.svg "Title" "Subtitle" "Pill1,Pill2,..." [--arrows] [--dark]
"""
import argparse
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

parser = argparse.ArgumentParser(description="Generate a README header SVG: big title, subtitle and coloured pills.")
parser.add_argument("out", help="SVG file to write")
parser.add_argument("title")
parser.add_argument("subtitle")
parser.add_argument("pills", help='comma-separated, e.g. "Files,JDBC,Maven"')
parser.add_argument("--arrows", action="store_true", help="draw arrows between the pills")
parser.add_argument("--dark", action="store_true", help="dark background")
args = parser.parse_args()
out, title, subtitle, arrows, dark = args.out, args.title, args.subtitle, args.arrows, args.dark
pills = [p.strip() for p in args.pills.split(",") if p.strip()]
if not pills:
    parser.error("give at least one pill")


def text_width(text):
    """Estimated width in em, a little above the bold Segoe UI."""
    return sum(1.05 if c in "MWmw@%—…ÆŒæœЖМШЩЮЫФжмшщюыф" or unicodedata.east_asian_width(c) in "WF"
               else 0.36 if c in " iIjl.,:;'|!"
               else 0.45 if c in "frt()[]/-"
               else 0.80 if c.isupper()
               else 0.63 for c in text)


COLOURS = ["#4285F4", "#EA4335", "#FBBC04", "#34A853", "#A142F4", "#F06292"]
bg, fg, sub = ("#0d1117", "#f0f6fc", "#9198a1") if dark else ("#fbfbfd", "#1f2328", "#59636e")

pill_font, char_w, pad, gap = 30, 16.5, 36, 28
arrow_w = 52 if arrows else 0
widths = [max(len(p) * char_w + 2 * pad, text_width(p) * pill_font + 32) for p in pills]
total = sum(widths) + (len(pills) - 1) * (gap + arrow_w)
scale = min(1.0, 1152 / total)  # keep the row inside 64..1216
if scale < 1:
    pill_font = round(pill_font * scale)
    widths = [w * scale for w in widths]
    gap, arrow_w = gap * scale, arrow_w * scale

parts = []
x = 64.0
for i, (p, w) in enumerate(zip(pills, widths)):
    c = COLOURS[i % len(COLOURS)]
    text_c = "#1f2328" if c == "#FBBC04" else "#ffffff"
    parts.append(f'    <rect x="{x:.0f}" y="270" width="{w:.0f}" height="64" rx="32" fill="{c}"/>')
    parts.append(f'    <text x="{x + w / 2:.0f}" y="313" font-size="{pill_font}" font-weight="600" fill="{text_c}">{escape(p)}</text>')
    x += w
    if i < len(pills) - 1:
        if arrows:
            parts.append(f'    <text x="{x + (gap + arrow_w) / 2:.0f}" y="313" font-size="30" fill="#8c959f">→</text>')
        x += gap + arrow_w

title_size = 92 if len(title) <= 20 else max(60, int(92 * 20 / len(title)))
title_size = min(title_size, int((1076 + 2 * len(title)) / max(1, text_width(title))))  # end at 1140, before the dots
subtitle_size = min(30, int(1148 / max(1, text_width(subtitle))))  # end at 1216
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="400" viewBox="0 0 1280 400" role="img" aria-labelledby="t d">
  <title id="t">{escape(title)}</title>
  <desc id="d">Header: {escape(title)}, {escape(subtitle)}. Pills: {escape(", ".join(pills))}.</desc>
  <style>
    .f {{ font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif; }}
  </style>
  <rect width="1280" height="400" rx="28" fill="{bg}"/>
  <circle cx="1170" cy="70" r="16" fill="#4285F4"/>
  <circle cx="1212" cy="70" r="16" fill="#EA4335"/>
  <circle cx="1170" cy="112" r="16" fill="#FBBC04"/>
  <circle cx="1212" cy="112" r="16" fill="#34A853"/>
  <text x="64" y="150" class="f" font-size="{title_size}" font-weight="800" fill="{fg}" letter-spacing="-2">{escape(title)}</text>
  <text x="68" y="205" class="f" font-size="{subtitle_size}" font-weight="500" fill="{sub}">{escape(subtitle)}</text>
  <g class="f" text-anchor="middle">
{chr(10).join(parts)}
  </g>
</svg>
'''
Path(out).parent.mkdir(parents=True, exist_ok=True)
open(out, "w", encoding="utf-8", newline="\n").write(svg)
print(out, f"pills width={total:.0f} scale={scale:.2f}")
