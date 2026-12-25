"""Write the parsed Markdown into a .docx with python-docx, applying the document-type rules.

Every heading gets a bookmark; the table of contents, internal links and notes are
hyperlinks to those bookmarks, so the PDF exported by OpenOffice keeps them clickable.
Headings use custom styles ("SD Heading n"), not Word's "Heading n": OpenOffice puts the
built-in ones in its numbered outline and prints "2. 2. Title".
"""

import re
from pathlib import Path

from docx import Document as new_docx
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.image.exceptions import InvalidImageStreamError, UnexpectedEndOfFileError, UnrecognizedImageError
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import emoji_png
from config import BIBLIOGRAPHY_TITLES, strings_for
from md_parse import parse_inline, plain_text, slugify

HEADING_SIZES = {1: 18, 2: 14, 3: 12, 4: 11, 5: 11, 6: 11}
LINK_COLOR = RGBColor(0x1F, 0x4E, 0x9A)
CODE_FILL = "F2F2F2"
CALLOUT_FILL = "EAF1FB"
PAGE_SIZES = {"A4": (21.0, 29.7), "LETTER": (21.59, 27.94)}


class Writer:
    def __init__(self, parsed, config, base_dir):
        self.parsed = parsed
        self.config = config
        self.base_dir = Path(base_dir)
        self.text = strings_for(config)
        self.doc = new_docx()
        self.bookmark_id = 0
        self.anchors = {}          # slug or {#id} -> bookmark name
        self.headings = []         # dicts: level, number, text, bookmark, compact
        self.note_order = []       # footnote ids in order of first call
        self.note_calls = set()
        self.note_marks = []       # bookmark each note goes back to, in the order of note_order
        self.open_heading = ""     # bookmark of the heading being written
        self.warnings = []
        self.internal_links = 0
        self.link_targets = set()  # bookmarks some link points to
        self.compact_level = 0     # >0 while inside a .compact section
        self.title_from_h1 = False
        self.forbidden_emojis = []  # emojis found while forbid_emojis is on, in order

    # ---------- setup ----------

    def setup(self):
        cfg = self.config
        section = self.doc.sections[0]
        width, height = PAGE_SIZES.get(cfg["page"]["size"].upper(), PAGE_SIZES["A4"])
        section.page_width, section.page_height = Cm(width), Cm(height)
        m = cfg["page"]["margins_cm"]
        section.top_margin, section.bottom_margin = Cm(m["top"]), Cm(m["bottom"])
        section.left_margin, section.right_margin = Cm(m["left"]), Cm(m["right"])
        self.text_width = section.page_width - section.left_margin - section.right_margin

        fonts = cfg["fonts"]
        normal = self.doc.styles["Normal"]
        normal.font.name = fonts["body"]
        normal.font.size = Pt(fonts["body_size"])
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.line_spacing = 1.15
        set_east_asian_font(normal, fonts["body"])
        set_language(self.doc, cfg["language"])
        self.doc.core_properties.language = cfg["language"]
        self.doc.core_properties.title = cfg["meta"].get("title", "")
        self.doc.core_properties.author = cfg["meta"].get("author", "")

        for level, size in HEADING_SIZES.items():
            st = self.doc.styles.add_style(f"SD Heading {level}", WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = normal
            st.font.name = fonts["heading"]
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F) if level <= 2 else RGBColor(0x26, 0x26, 0x26)
            st.paragraph_format.space_before = Pt(18 if level == 1 else 12)
            st.paragraph_format.space_after = Pt(6)
            st.paragraph_format.keep_with_next = True
        for level in range(1, 5):
            st = self.doc.styles.add_style(f"SD TOC {level}", WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = normal
            st.paragraph_format.left_indent = Cm(0.6 * (level - 1))
            st.paragraph_format.space_after = Pt(2 if level > 1 else 4)
            st.font.bold = level == 1
            st.paragraph_format.tab_stops.add_tab_stop(self.text_width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        code = self.doc.styles.add_style("SD Code", WD_STYLE_TYPE.PARAGRAPH)
        code.base_style = normal
        code.font.name = fonts["mono"]
        code.font.size = Pt(fonts["mono_size"])
        # Exact spacing equal to the font's own cell height, so box-drawing lines join up.
        code.paragraph_format.line_spacing = Pt(round(fonts["mono_size"] * 1.17, 1))
        code.paragraph_format.space_before = Pt(4)
        code.paragraph_format.space_after = Pt(8)
        code.paragraph_format.left_indent = Cm(0.2)
        set_east_asian_font(code, fonts["mono"])
        title = self.doc.styles.add_style("SD Title", WD_STYLE_TYPE.PARAGRAPH)
        title.base_style = normal
        title.font.size = Pt(26)
        title.font.bold = True
        title.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
        title.paragraph_format.space_after = Pt(4)

    # ---------- passes ----------

    def collect_headings(self):
        """First pass: number headings and give each one its bookmark, so links can point forward."""
        blocks = self.parsed.blocks
        meta = self.config["meta"]
        if not meta.get("title") and blocks and blocks[0].kind == "heading" and blocks[0].level == 1:
            meta["title"] = plain_text(blocks[0].text)
            self.title_from_h1 = True
            blocks.pop(0)
        counters = [0] * 7
        seen = {}
        explicit = set()           # {#id} anchors: they win over the automatic ones
        for block in blocks:
            if block.kind != "heading":
                continue
            text = plain_text(block.text)
            numbered = self.config["numbered_headings"] and not is_bibliography(text)
            number = ""
            if numbered:
                counters[block.level] += 1
                for deeper in range(block.level + 1, 7):
                    counters[deeper] = 0
                top = next((lv for lv in range(1, 7) if counters[lv]), block.level)
                number = ".".join(str(counters[lv]) for lv in range(top, block.level + 1))
            name = self.new_bookmark_name("h")
            slug = slugify(text)
            if slug in seen:
                seen[slug] += 1
                slug = f"{slug}-{seen[slug]}"
            else:
                seen[slug] = 0
            if slug not in explicit:
                self.anchors[slug] = name
            own_id = block.attrs.get("id")
            if own_id in explicit:
                self.warnings.append(f"two sections share {{#{own_id}}}: links go to the first one")
            elif own_id:
                explicit.add(own_id)
                self.anchors[own_id] = name
            block.attrs["bookmark"] = name
            block.attrs["number"] = number
            self.headings.append({"level": block.level, "number": number, "text": text, "bookmark": name})
        if self.config.get("require_bibliography") and not any(is_bibliography(h["text"]) for h in self.headings):
            self.warnings.append("this document type requires a bibliography section (e.g. '# Bibliografía')")

    def new_bookmark_name(self, kind):
        self.bookmark_id += 1
        return f"sd_{kind}{self.bookmark_id}"

    def build(self):
        self.setup()
        self.collect_headings()
        if self.config["cover"]:
            self.write_cover()
        else:
            self.write_title_block()
        self.write_toc()
        for block in self.parsed.blocks:
            self.write_block(self.doc, block)
        self.write_notes()
        self.write_footer()
        for note_id in self.parsed.footnotes:
            if note_id not in self.note_calls:
                self.warnings.append(f"note [^{note_id}] is defined but never called")
        if self.forbidden_emojis:
            self.warnings.append("emojis are not allowed in this document (forbid_emojis): "
                                 + " ".join(self.forbidden_emojis))
        return self.doc

    # ---------- front ----------

    def meta_line(self):
        meta = self.config["meta"]
        parts = [meta.get(k, "") for k in ("subject", "author", "school", "course", "date")]
        return " · ".join(p for p in parts if p)

    def write_title_block(self):
        meta = self.config["meta"]
        if not meta.get("title"):
            self.warnings.append("no title: set meta.title or start the file with '# Title'")
            return
        self.doc.add_paragraph(meta["title"], style="SD Title")
        if meta.get("subtitle"):
            p = self.doc.add_paragraph()
            r = p.add_run(meta["subtitle"])
            r.font.size, r.italic = Pt(14), True
        line = self.meta_line()
        if line:
            p = self.doc.add_paragraph()
            r = p.add_run(line)
            r.font.size, r.font.color.rgb = Pt(10), RGBColor(0x59, 0x59, 0x59)

    def write_cover(self):
        meta = self.config["meta"]
        for _ in range(8):
            self.doc.add_paragraph()
        p = self.doc.add_paragraph(meta.get("title") or "", style="SD Title")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if meta.get("subtitle"):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(meta["subtitle"])
            r.font.size, r.italic = Pt(16), True
        for _ in range(10):
            self.doc.add_paragraph()
        for key in ("subject", "author", "school", "course", "date"):
            if meta.get(key):
                p = self.doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run(meta[key]).font.size = Pt(12)
        self.doc.sections[0].different_first_page_header_footer = True
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def write_toc(self):
        depth = self.config["toc"]["depth"]
        entries = [h for h in self.headings if h["level"] <= depth]
        if self.config["notes"]["enabled"] and called_notes(self.parsed):
            self.notes_bookmark = self.new_bookmark_name("h")
            entries.append({"level": 1, "number": "", "text": self.text["notes"], "bookmark": self.notes_bookmark})
        self.toc_entries = len(entries)
        heading = self.doc.add_paragraph(self.text["toc"], style="SD Heading 1")
        heading.paragraph_format.space_before = Pt(0)
        top = min((e["level"] for e in entries), default=1)
        for entry in entries:
            level = min(entry["level"] - top + 1, 4)
            p = self.doc.add_paragraph(style=f"SD TOC {level}")
            label = f"{entry['number']}  {entry['text']}" if entry["number"] else entry["text"]
            link = self.internal_link(p, entry["bookmark"])
            self.emit_text(p, label, target=link, link_look=False)
            if self.config["toc"]["page_numbers"]:
                p.add_run("\t")
                # The field result is a token: aoo_convert.py swaps it for a live page-number
                # field (OpenOffice imports PAGEREF as plain text) and build.py writes the real
                # number back into the delivered .docx.
                add_field(p, f" PAGEREF {entry['bookmark']} \\h ", page_token(entry["bookmark"]))
        p = self.doc.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)

    # ---------- blocks ----------

    def body_size(self):
        size = self.config["fonts"]["body_size"]
        return Pt(size - 2) if self.compact_level else None

    def write_block(self, container, block):
        kind = block.kind
        if kind == "heading" and "bookmark" in block.attrs:
            self.write_heading(block)
        elif kind == "heading":                  # inside a quote: bold text, not a section
            self.add_runs(container.add_paragraph(), block.text, size=self.body_size(), bold=True)
        elif kind == "para":
            p = container.add_paragraph()
            self.add_runs(p, block.text, size=self.body_size())
        elif kind == "list":
            self.write_list(container, block)
        elif kind == "table":
            self.write_table(container, block.items)
        elif kind == "code":
            self.write_code(container, block)
        elif kind == "quote":
            self.write_quote(container, block)
        elif kind == "image":
            self.write_image(container, block)
        elif kind == "rule":
            p = container.add_paragraph()
            set_bottom_border(p)
        elif kind == "pagebreak":
            container.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def write_heading(self, block):
        if self.compact_level and block.level <= self.compact_level:
            self.compact_level = 0
        compact = self.config["compact_sections"] and "compact" in block.attrs.get("classes", [])
        level = min(block.level, 6)
        p = self.doc.add_paragraph(style=f"SD Heading {level}")
        if (level == 1 and self.config["chapter_breaks"]) or compact:
            p.paragraph_format.page_break_before = True
        number = block.attrs.get("number", "")
        start = add_bookmark_start(p, block.attrs["bookmark"], self.next_id())
        if number:
            p.add_run(number + "  ")
        self.open_heading = block.attrs["bookmark"]
        self.add_runs(p, block.text)
        self.open_heading = ""
        add_bookmark_end(p, start)
        if compact:
            self.compact_level = block.level

    def write_list(self, container, block):
        counters = [0, 0]
        for depth, ordered, text, number in block.items:
            # A list starts at the number written in the Markdown; bullets in between restart it.
            counters[depth] = (counters[depth] + 1 if counters[depth] else number) if ordered else 0
            if depth == 0:
                counters[1] = 0
            marker = f"{counters[depth]}." if ordered else ("•" if depth == 0 else "◦")
            p = container.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.75 + 0.6 * depth)
            pf.first_line_indent = Cm(-0.5)
            pf.space_after = Pt(2)
            pf.tab_stops.add_tab_stop(Cm(0.75 + 0.6 * depth))
            r = p.add_run(marker + "\t")
            if self.body_size():
                r.font.size = self.body_size()
            self.add_runs(p, text, size=self.body_size())

    def write_table(self, container, rows):
        cols = max(len(r) for r in rows)
        table = container.add_table(rows=len(rows), cols=cols)
        table.style = self.doc.styles["Table Grid"]
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        size = Pt(self.config["fonts"]["body_size"] - (3 if self.compact_level else 1))
        for i, row in enumerate(rows):
            for j in range(cols):
                cell = table.cell(i, j)
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                text = row[j] if j < len(row) else ""
                self.add_runs(p, text, size=size, bold=(i == 0))
                if i == 0:
                    shade(cell, "D9E2F3")
        mark_header_row(table.rows[0])
        container.add_paragraph().paragraph_format.space_after = Pt(0)

    def write_code(self, container, block):
        lines = block.text.split("\n")
        limit = self.code_chars_limit()
        if any(len(line) > limit for line in lines):
            self.warnings.append(f"code block wider than {limit} characters will wrap: '{lines[0][:30]}...'")
        if emoji_png.EMOJI.search(block.text):
            self.warnings.append("emoji inside a code block: it takes two columns and breaks ASCII art alignment")
        p = container.add_paragraph(style="SD Code")
        shade_paragraph(p, CODE_FILL)
        if len(lines) <= 45:
            p.paragraph_format.keep_together = True
        size = Pt(self.config["fonts"]["mono_size"] - (1 if self.compact_level else 0))
        if self.compact_level:
            p.paragraph_format.line_spacing = Pt(round(size.pt * 1.17, 1))
        for i, line in enumerate(lines):
            run = p.add_run(line)
            run.font.size = size
            if i < len(lines) - 1:
                run.add_break()

    def code_chars_limit(self):
        char_width = Pt(self.config["fonts"]["mono_size"] * 0.55)
        return int(self.text_width / char_width)

    def write_quote(self, container, block):
        if not self.config["callouts"]:
            for child in block.children:
                self.write_block(container, child)
            return
        table = container.add_table(rows=1, cols=1)
        cell = table.cell(0, 0)
        shade(cell, CALLOUT_FILL)
        set_left_border(cell)
        for child in block.children:
            self.write_block(cell, child)
        first = cell.paragraphs[0]
        if not first.runs and len(cell.paragraphs) > 1:
            first._p.getparent().remove(first._p)
        container.add_paragraph().paragraph_format.space_after = Pt(0)

    def write_image(self, container, block):
        src = block.attrs["src"]
        path = (self.base_dir / src) if not Path(src).is_absolute() else Path(src)
        if not path.exists():
            self.warnings.append(f"image not found: {src}")
            container.add_paragraph().add_run(f"[{block.text or src}]").italic = True
            return
        p = container.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        try:
            from PIL import Image
            with Image.open(path) as img:
                w_px, h_px = img.size
                dpi = img.info.get("dpi", (96, 96))[0] or 96
            native = Cm(w_px / dpi * 2.54)
            run.add_picture(str(path), width=min(native, self.text_width))
        except ImportError:
            run.add_picture(str(path), width=self.text_width)
        except (OSError, InvalidImageStreamError, UnexpectedEndOfFileError, UnrecognizedImageError):
            self.warnings.append(f"image cannot be read (use PNG or JPEG): {src}")
            run.text, run.italic = f"[{block.text or src}]", True
            return
        if block.text:
            cap = container.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cap.add_run(block.text)
            r.italic, r.font.size = True, Pt(9)

    # ---------- inline ----------

    def internal_link(self, p, bookmark):
        self.internal_links += 1
        self.link_targets.add(bookmark)
        return add_internal_link(p, bookmark)

    def next_id(self):
        self.bookmark_id += 1
        return self.bookmark_id

    def add_runs(self, p, text, size=None, bold=False):
        for run in parse_inline(text):
            if run.note:
                self.add_note_call(p, run.note)
                continue
            target = None
            if run.link:
                if run.link.startswith("#"):
                    name = self.anchors.get(run.link[1:]) or self.anchors.get(slugify(run.link[1:]))
                    if name:
                        target = self.internal_link(p, name)
                    else:
                        self.warnings.append(f"internal link to a missing section: {run.link}")
                else:
                    target = add_external_link(p, run.link)
            self.emit_text(p, run.text, size, target, bold=run.bold or bold, italic=run.italic, code=run.code)

    def emit_text(self, p, text, size=None, target=None, bold=False, italic=False, code=False, link_look=True):
        """Add text runs (emojis as PNG pictures), moving them into a hyperlink when target is set."""
        pieces = emoji_png.split_emoji(text) if not code else [(False, text)]
        for is_emoji, piece in pieces:
            if is_emoji and self.config.get("forbid_emojis") and piece not in self.forbidden_emojis:
                self.forbidden_emojis.append(piece)
            r = p.add_run()
            if is_emoji and self.config.get("emoji_as_images", True):
                png = emoji_png.emoji_png(piece)
                if png:
                    r.add_picture(str(png), height=size or Pt(self.config["fonts"]["body_size"]))
                else:
                    r.text = piece
            else:
                r.text = piece
            r.bold = bold or None
            r.italic = italic or None
            if size:
                r.font.size = size
            if code:
                r.font.name = self.config["fonts"]["mono"]
                set_run_east_asian(r, self.config["fonts"]["mono"])
                shade_run(r, CODE_FILL)
                if size is None:
                    r.font.size = Pt(self.config["fonts"]["body_size"] - 1)
            if target is not None:
                if link_look:
                    r.font.color.rgb = LINK_COLOR
                    r.font.underline = True
                target.append(r._r)

    def add_note_call(self, p, note_id):
        if note_id not in self.parsed.footnotes or not self.config["notes"]["enabled"]:
            self.warnings.append(f"note [^{note_id}] has no definition")
            p.add_run(f"[^{note_id}]")
            return
        first = note_id not in self.note_calls
        if first:
            self.note_order.append(note_id)
            self.note_calls.add(note_id)
        n = self.note_order.index(note_id) + 1
        # OpenOffice loses a bookmark inside another one, so in a heading the note goes back to the heading.
        start = add_bookmark_start(p, f"sd_r{n}", self.next_id()) if first and not self.open_heading else None
        if first:
            self.note_marks.append(self.open_heading or f"sd_r{n}")
        link = self.internal_link(p, f"sd_n{n}")
        r = p.add_run(f"({n})")
        r.font.superscript = True
        r.font.color.rgb = LINK_COLOR
        link.append(r._r)
        if start is not None:
            add_bookmark_end(p, start)

    def write_notes(self):
        if not self.note_order:
            return
        p = self.doc.add_paragraph(style="SD Heading 1")
        if self.config["chapter_breaks"]:
            p.paragraph_format.page_break_before = True
        start = add_bookmark_start(p, self.notes_bookmark, self.next_id())
        p.add_run(self.text["notes"])
        add_bookmark_end(p, start)
        size = Pt(self.config["fonts"]["body_size"] - 1)
        for n, note_id in enumerate(self.note_order, 1):
            p = self.doc.add_paragraph()
            p.paragraph_format.space_after = Pt(4)
            start = add_bookmark_start(p, f"sd_n{n}", self.next_id())
            r = p.add_run(f"({n})")
            r.bold, r.font.size = True, size
            add_bookmark_end(p, start)
            p.add_run(" ").font.size = size
            self.add_runs(p, self.parsed.footnotes[note_id], size=size)
            if self.config["notes"]["back_links"]:
                p.add_run("  ")
                link = self.internal_link(p, self.note_marks[n - 1])
                r = p.add_run(self.text["back"])
                r.font.size, r.font.color.rgb, r.font.underline = size, LINK_COLOR, True
                link.append(r._r)

    def write_footer(self):
        footer_cfg = self.config["footer"]
        if not footer_cfg["enabled"]:
            return
        # On the style, so the page number fields get it too.
        style = self.doc.styles["Footer"]
        style.font.size = Pt(9)
        style.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        p = self.doc.sections[0].footer.paragraphs[0]
        p.style = style
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        author = self.config["meta"].get("author", "")
        prefix = f"{author} · " if footer_cfg.get("with_author") and author else ""
        template = prefix + self.text["page"]
        for piece in re.split(r"(\{page\}|\{pages\})", template):
            if piece == "{page}":
                add_simple_field(p, "PAGE", "1")
            elif piece == "{pages}":
                add_simple_field(p, "NUMPAGES", "1")
            elif piece:
                p.add_run(piece)


# ---------- XML helpers ----------

def page_token(bookmark):
    return f"[[pg:{bookmark}]]"


def called_notes(parsed):
    """Ids of the defined notes that the text calls, so the index lists Notes only when it exists."""
    def texts(blocks):
        for b in blocks:
            if b.kind in ("heading", "para"):
                yield b.text
            elif b.kind == "list":
                yield from (item[2] for item in b.items)
            elif b.kind == "table":
                yield from (cell for row in b.items for cell in row)
            yield from texts(b.children)
    return {run.note for text in texts(parsed.blocks) for run in parse_inline(text) if run.note} \
        & parsed.footnotes.keys()


def is_bibliography(text):
    # Emojis and punctuation around the title ("📚 Referencias", "Referencias 📚:") do not count.
    words = re.sub(r"[^\w\s]", " ", text).split()
    return " ".join(words).lower() in BIBLIOGRAPHY_TITLES


def add_bookmark_start(p, name, bid):
    el = OxmlElement("w:bookmarkStart")
    el.set(qn("w:id"), str(bid))
    el.set(qn("w:name"), name)
    p._p.append(el)
    return bid


def add_bookmark_end(p, bid):
    el = OxmlElement("w:bookmarkEnd")
    el.set(qn("w:id"), str(bid))
    p._p.append(el)


def add_internal_link(p, bookmark):
    link = OxmlElement("w:hyperlink")
    link.set(qn("w:anchor"), bookmark)
    link.set(qn("w:history"), "1")
    p._p.append(link)
    return link


def add_external_link(p, url):
    rid = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rid)
    p._p.append(link)
    return link


def add_field(p, instruction, placeholder):
    """Complex field (begin / instruction / separate / result / end), e.g. PAGEREF."""
    def fld(kind):
        r = p.add_run()
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
        r._r.append(el)
    fld("begin")
    r = p.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    r._r.append(instr)
    fld("separate")
    p.add_run(placeholder)
    fld("end")


def add_simple_field(p, instruction, placeholder):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instruction)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = placeholder
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def shade_paragraph(p, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p._p.get_or_add_pPr().append(shd)


def shade_run(r, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    r._r.get_or_add_rPr().append(shd)


def set_left_border(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        if side == "left":
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "24")
            el.set(qn("w:color"), "2F5597")
        else:
            el.set(qn("w:val"), "nil")
        borders.append(el)
    tc_pr.append(borders)


def set_bottom_border(p):
    p_pr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:color"), "A6A6A6")
    bdr.append(bottom)
    p_pr.append(bdr)


def mark_header_row(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    tr_pr.append(el)


def set_language(doc, lang):
    """Default language of every run (spell-check and the /Lang of the exported PDF)."""
    defaults = doc.styles.element.find(qn("w:docDefaults"))
    rpr = defaults.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    el = rpr.find(qn("w:lang"))
    if el is None:
        el = OxmlElement("w:lang")
        rpr.append(el)
    el.set(qn("w:val"), lang)
    el.set(qn("w:eastAsia"), lang)
    el.set(qn("w:bidi"), lang)


def set_east_asian_font(style, name):
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), name)


def set_run_east_asian(run, name):
    rpr = run._r.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), name)


def write_docx(parsed, config, base_dir, out_path):
    writer = Writer(parsed, config, base_dir)
    doc = writer.build()
    doc.save(str(out_path))
    return {
        "docx": str(out_path),
        "headings": len(writer.headings),
        "toc_entries": writer.toc_entries,
        "notes": len(writer.note_order),
        "internal_links": writer.internal_links,
        "destinations": len(writer.link_targets),
        "warnings": writer.warnings,
    }
