"""Emojis drawn as small PNGs: OpenOffice 4 does not paint colour emoji fonts in the PDF.

Pillow draws each emoji once with the system colour emoji font and caches the PNG.
Without Pillow or the font, the emoji is left as text (the PDF still builds).
"""

import hashlib
import os
import platform
import re
import tempfile
from pathlib import Path

# Pictographs that are emoji by default, plus the few older symbols that look like emoji
# (check marks, warning...). Plain arrows and box-drawing characters stay as text.
EMOJI = re.compile(
    "(?:[\U0001F000-\U0001FAFF]"
    "|[\u2600-\u27BF]\uFE0F"
    "|[\u2705\u274C\u274E\u2753\u2754\u2755\u2757\u2B50\u231B\u23F3\u26A1\u2728])"
    "[\uFE0F\u200D\U0001F3FB-\U0001F3FF]*"
    "(?:\u200D[\U0001F000-\U0001FAFF\u2600-\u27BF]\uFE0F?)*"
)

FONT_CANDIDATES = {
    "Windows": ["C:/Windows/Fonts/seguiemj.ttf"],
    "Darwin": ["/System/Library/Fonts/Apple Color Emoji.ttc"],
    "Linux": ["/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
              "/usr/share/fonts/noto/NotoColorEmoji.ttf",
              "/usr/share/fonts/google-noto-emoji/NotoColorEmoji.ttf"],
}

CACHE = Path(tempfile.gettempdir()) / "styled-docs-emoji"


def split_emoji(text: str) -> list:
    """Return [(is_emoji, piece), ...] covering the whole text in order."""
    out, pos = [], 0
    for m in EMOJI.finditer(text):
        if m.start() > pos:
            out.append((False, text[pos:m.start()]))
        out.append((True, m.group(0)))
        pos = m.end()
    if pos < len(text):
        out.append((False, text[pos:]))
    return out


def find_font():
    for path in FONT_CANDIDATES.get(platform.system(), []):
        if Path(path).exists():
            return path
    return None


def emoji_png(emoji: str):
    """Path of a PNG for this emoji, or None when it cannot be drawn here."""
    font_path = find_font()
    if not font_path:
        return None
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / (hashlib.sha1(emoji.encode("utf-8")).hexdigest()[:16] + ".png")
    if out.exists():
        return out
    size = 109 if "NotoColorEmoji" in font_path else 96   # Noto's bitmap font only loads at 109
    try:
        font = ImageFont.truetype(font_path, size)
        img = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((size // 4, size // 4), emoji, font=font, embedded_color=True)
    except (OSError, ValueError):
        return None
    box = img.getbbox()
    if not box:
        return None
    # Written aside and moved, so another build never reads a half-written picture.
    part = CACHE / f"{out.stem}-{os.getpid()}.png"
    img.crop(box).save(part)
    try:
        os.replace(part, out)
    except PermissionError:                 # Windows: the other build finished first and is reading it
        part.unlink()
    return out
