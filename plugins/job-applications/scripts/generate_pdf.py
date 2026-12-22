"""Turns a CV or a cover letter written in Markdown into a plain one-column PDF.

Usage:
    python -X utf8 generate_pdf.py input.md output.pdf [--letter]

With --letter the text is larger and has more space between paragraphs,
which is what a one-page cover letter needs.

It only understands the Markdown that the skills of this plugin write:

    # Name                         -> name, large
    Text right below the name      -> headline and contact line, centered
    ## Section                     -> section title with a rule below
    ### Role | Company | Dates     -> entry; whatever follows the last bar
                                      is aligned to the right
    - Bullet                       -> bullet
    Any other line                 -> paragraph
    **bold** and [text](url)       -> bold and link

Requires the reportlab library (pip install reportlab).
"""

import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table

# A single accent colour and one grey: that is what keeps the design plain.
BLUE = colors.HexColor("#1F3A5F")
GREY = colors.HexColor("#555555")
MARGIN = 16 * mm
USABLE_WIDTH = A4[0] - 2 * MARGIN

# Helvetica ships with every PDF reader: no font files to embed, and
# accented letters and ñ render correctly.
BASE = ParagraphStyle("base", fontName="Helvetica", fontSize=9.5, leading=12.5)
STYLES = {
    "name": ParagraphStyle("name", parent=BASE, fontName="Helvetica-Bold",
                           fontSize=20, leading=24, alignment=TA_CENTER, textColor=BLUE),
    "header": ParagraphStyle("header", parent=BASE, alignment=TA_CENTER, textColor=GREY),
    "section": ParagraphStyle("section", parent=BASE, fontName="Helvetica-Bold",
                              fontSize=11, leading=14, textColor=BLUE, spaceBefore=7),
    "entry": ParagraphStyle("entry", parent=BASE, spaceBefore=4),
    "dates": ParagraphStyle("dates", parent=BASE, alignment=TA_RIGHT,
                            textColor=GREY, spaceBefore=4),
    "paragraph": ParagraphStyle("paragraph", parent=BASE, spaceAfter=6),
    "bullet": ParagraphStyle("bullet", parent=BASE, leftIndent=10, bulletIndent=1),
}


def inline(text: str) -> str:
    """Converts **bold** and [text](url) into the markup reportlab understands."""
    # &, < and > are escaped first, because reportlab reads the text as XML
    # and an unescaped "C# & .NET" would break the PDF.
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<link href="\2" color="#1F3A5F">\1</link>', text)


def entry(line: str):
    """Turns "Role | Company | Dates" into a row with the dates on the right."""
    parts = [p.strip() for p in line.split("|")]
    title = f"<b>{inline(parts[0])}</b>"
    if len(parts) == 1:
        return Paragraph(title, STYLES["entry"])
    if len(parts) > 2:
        title += " · " + " · ".join(inline(p) for p in parts[1:-1])
    # A one-row, two-cell table is the simple way to have text on the left
    # and on the right of the same line.
    row = [[Paragraph(title, STYLES["entry"]),
            Paragraph(inline(parts[-1]), STYLES["dates"])]]
    table = Table(row, colWidths=[USABLE_WIDTH * 0.79, USABLE_WIDTH * 0.21])
    table.setStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                    ("VALIGN", (0, 0), (-1, -1), "TOP")])
    return table


def build(markdown: str) -> list:
    """Walks the Markdown line by line and returns the PDF blocks."""
    blocks = []
    in_header = False  # true between "# Name" and the first "## Section"
    for line in markdown.splitlines():
        line = line.strip()
        if not line:
            continue
        # Order matters: "### " also starts with "# ", so the longer
        # prefixes are checked first.
        if line.startswith("### "):
            blocks.append(entry(line[4:]))
        elif line.startswith("## "):
            in_header = False
            blocks.append(Paragraph(inline(line[3:]).upper(), STYLES["section"]))
            blocks.append(HRFlowable(width="100%", thickness=0.6, color=BLUE, spaceAfter=3))
        elif line.startswith("# "):
            in_header = True
            blocks.append(Paragraph(inline(line[2:]), STYLES["name"]))
        elif line.startswith("- "):
            blocks.append(Paragraph(inline(line[2:]), STYLES["bullet"], bulletText="•"))
        elif in_header:
            blocks.append(Paragraph(inline(line), STYLES["header"]))
        else:
            blocks.append(Paragraph(inline(line), STYLES["paragraph"]))
    return blocks


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--letter"]
    if len(args) != 2:
        print(__doc__)
        return 2
    source, target = Path(args[0]), Path(args[1])
    vertical_margin = 13 * mm
    if "--letter" in sys.argv:
        # A CV uses the whole page; a letter needs larger type and more space.
        # Only paragraphs change: the header stays the same as in the CV.
        STYLES["paragraph"].fontSize = 11
        STYLES["paragraph"].leading = 16
        STYLES["paragraph"].spaceAfter = 11
        vertical_margin = 22 * mm
    markdown = source.read_text(encoding="utf-8")
    blocks = build(markdown)
    # The document title comes from "# Name": it is what the PDF reader shows
    # in its tab and what automatic filters (ATS) read.
    title = next((l[2:].strip() for l in markdown.splitlines() if l.startswith("# ")),
                 target.stem)
    doc = SimpleDocTemplate(str(target), pagesize=A4, title=title, author=title,
                            leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=vertical_margin, bottomMargin=vertical_margin)
    doc.build(blocks + [Spacer(1, 1)])
    print(f"{target} ({doc.page} page{'s' if doc.page != 1 else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
