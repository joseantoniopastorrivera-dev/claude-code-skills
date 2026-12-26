"""A small Markdown reader for the subset these documents use (no third-party packages).

Blocks: headings (with optional {#id .compact}), paragraphs, lists (two levels), pipe tables,
fenced code (ASCII art keeps its spacing), blockquotes, images, rules, page breaks
(<!-- pagebreak -->) and footnotes [^id] with their definitions.
"""

import re
import unicodedata
from dataclasses import dataclass, field

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
ATTRS = re.compile(r"\s*\{([^}]*)\}\s*$")
FENCE = re.compile(r"^(```|~~~)\s*([\w+-]*)")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
FOOTNOTE_DEF = re.compile(r"^\[\^([^\]]+)\]:\s*(.*)$")
IMAGE = re.compile(r"^!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)\s*$")
PAGEBREAK = re.compile(r"^\s*(<!--\s*pagebreak\s*-->|\\newpage)\s*$", re.I)
RULE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")


@dataclass
class Block:
    kind: str                      # heading, para, list, table, code, quote, image, rule, pagebreak
    text: str = ""
    level: int = 0
    attrs: dict = field(default_factory=dict)
    items: list = field(default_factory=list)      # list: [(depth, ordered, text, number)]; table: rows
    children: list = field(default_factory=list)   # quote: nested blocks
    lang: str = ""


@dataclass
class Document:
    blocks: list
    footnotes: dict                # id -> text, in definition order
    front_matter: dict


def slugify(text: str) -> str:
    """GitHub-style anchor: lowercase, accents kept, punctuation removed, spaces to hyphens."""
    text = re.sub(r"[*_`]", "", text).strip().lower()
    text = "".join(ch for ch in text if ch.isalnum() or ch in " -_" or unicodedata.category(ch) == "Mn")
    return text.replace(" ", "-")


def parse_attrs(raw: str) -> dict:
    attrs = {"classes": []}
    for token in raw.split():
        if token.startswith("#"):
            attrs["id"] = token[1:]
        elif token.startswith("."):
            attrs["classes"].append(token[1:])
    return attrs


def split_front_matter(text: str):
    """Read a leading '---' block of 'key: value' lines (title, author...)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            meta = {}
            for line in lines[1:i]:
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip()] = value.strip().strip('"')
            return meta, "\n".join(lines[i + 1:])
    return {}, text


def split_row(line: str) -> list:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [c.strip().replace("\\|", "|") for c in cells]


def parse(text: str) -> Document:
    text = text.replace("\r\n", "\n").replace("\t", "    ")
    front, text = split_front_matter(text)
    lines = text.split("\n")
    footnotes = {}
    body = []
    # Footnote definitions can sit anywhere but in a code block; lift them out first (with
    # indented continuation lines).
    i = 0
    fence = ""
    while i < len(lines):
        mark = FENCE.match(lines[i].strip())
        if fence:
            fence = "" if lines[i].strip().startswith(fence) else fence
        elif mark:
            fence = mark.group(1)
        m = None if fence else FOOTNOTE_DEF.match(lines[i])
        if m:
            parts = [m.group(2)]
            i += 1
            while i < len(lines) and lines[i].startswith("    ") and lines[i].strip():
                parts.append(lines[i].strip())
                i += 1
            footnotes[m.group(1)] = " ".join(parts)
            continue
        body.append(lines[i])
        i += 1
    return Document(parse_blocks(body), footnotes, front)


def parse_blocks(lines: list) -> list:
    blocks = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fence = FENCE.match(line.strip())
        if fence:
            marker, lang = fence.group(1), fence.group(2)
            indent = len(line) - len(line.lstrip())
            code = []
            i += 1
            while i < n and not lines[i].strip().startswith(marker):
                code.append(lines[i][indent:] if lines[i][:indent].strip() == "" else lines[i])
                i += 1
            blocks.append(Block("code", text="\n".join(code), lang=lang))
            i += 1
            continue
        if PAGEBREAK.match(line):
            blocks.append(Block("pagebreak"))
            i += 1
            continue
        m = HEADING.match(line)
        if m:
            title = m.group(2)
            attrs = {"classes": []}
            am = ATTRS.search(title)
            if am:
                attrs = parse_attrs(am.group(1))
                title = title[:am.start()].rstrip()
            blocks.append(Block("heading", text=title, level=len(m.group(1)), attrs=attrs))
            i += 1
            continue
        if RULE.match(line):
            blocks.append(Block("rule"))
            i += 1
            continue
        im = IMAGE.match(line.strip())
        if im:
            blocks.append(Block("image", text=im.group(1), attrs={"src": im.group(2)}))
            i += 1
            continue
        if line.lstrip().startswith(">"):
            quoted = []
            while i < n and lines[i].lstrip().startswith(">"):
                quoted.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            blocks.append(Block("quote", children=parse_blocks(quoted)))
            continue
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            rows = [split_row(line)]
            i += 2
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            blocks.append(Block("table", items=rows))
            continue
        if LIST_ITEM.match(line):
            items = []
            base = len(LIST_ITEM.match(line).group(1))
            kind = LIST_ITEM.match(line).group(2)[-1]          # -, *, +, . or )
            while i < n:
                lm = LIST_ITEM.match(lines[i])
                if lm:
                    depth = 1 if len(lm.group(1)) - base >= 2 else 0
                    kind = kind if depth else lm.group(2)[-1]
                    number = int(lm.group(2)[:-1]) if lm.group(2)[0].isdigit() else 0
                    items.append([depth, lm.group(2)[0].isdigit(), lm.group(3).strip(), number])
                    i += 1
                elif not lines[i].strip() and list_goes_on(lines, i, base, kind):
                    i += 1
                elif lines[i].strip() and lines[i].startswith("  ") and not FENCE.match(lines[i].strip()):
                    items[-1][2] += " " + lines[i].strip()      # wrapped item text
                    i += 1
                else:
                    break
            blocks.append(Block("list", items=[tuple(it) for it in items]))
            continue
        para = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not starts_block(lines, i):
            para.append(lines[i].strip())
            i += 1
        blocks.append(Block("para", text=" ".join(para)))
    return blocks


def starts_block(lines: list, i: int) -> bool:
    line = lines[i]
    return bool(HEADING.match(line) or FENCE.match(line.strip()) or line.lstrip().startswith(">")
                or LIST_ITEM.match(line) or PAGEBREAK.match(line) or IMAGE.match(line.strip())
                or ("|" in line and i + 1 < len(lines) and is_table_sep(lines[i + 1])))


def list_goes_on(lines: list, i: int, base: int, kind: str) -> bool:
    """Whether the first line of text after the blank line i is another item of the same list."""
    line = next((ln for ln in lines[i:] if ln.strip()), "")
    m = LIST_ITEM.match(line)
    return bool(m and not RULE.match(line) and (len(m.group(1)) - base >= 2 or m.group(2)[-1] == kind))


def is_table_sep(line: str) -> bool:
    """|---|:-:| row under a table header (needs a pipe, so a plain --- rule is not one)."""
    return "|" in line and bool(TABLE_SEP.match(line))


# ---------- inline ----------

@dataclass
class Run:
    text: str
    bold: bool = False
    italic: bool = False
    code: bool = False
    link: str = ""          # "#anchor" for internal links, URL otherwise
    note: str = ""          # footnote id for [^id]


INLINE = re.compile(
    r"\\(?P<escaped>[\\`*_{}\[\]()#+\-.!|>])|"
    r"(?P<code>`+)(?P<codetext>.+?)(?P=code)"
    r"|\[\^(?P<note>[^\]]+)\]"
    r"|\[(?P<ltext>[^\]]+)\]\((?P<url>[^)\s]+)(?:\s+\"[^\"]*\")?\)"
    r"|<(?P<auto>https?://[^>\s]+)>"
    r"|(?P<bi>\*\*\*|___)(?P<bitext>.+?)(?P=bi)"
    r"|\*\*(?P<btext>.+?)\*\*"
    r"|__(?P<b2text>.+?)__"
    r"|\*(?P<itext>[^*\s](?:[^*]*[^*\s])?)\*"
    r"|(?<![\w])_(?P<i2text>[^_\s](?:[^_]*[^_\s])?)_(?![\w])"
)


def parse_inline(text: str, bold=False, italic=False, link="") -> list:
    """Split one line of Markdown into styled runs; nesting such as **a *b*** is followed."""
    runs = []
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            runs.append(Run(text[pos:m.start()], bold, italic, link=link))
        if m.group("escaped"):
            runs.append(Run(m.group("escaped"), bold, italic, link=link))
        elif m.group("code"):
            runs.append(Run(m.group("codetext").strip(" ") or m.group("codetext"), bold, italic, code=True, link=link))
        elif m.group("note"):
            runs.append(Run("", note=m.group("note")))
        elif m.group("ltext"):
            runs += parse_inline(m.group("ltext"), bold, italic, link=m.group("url"))
        elif m.group("auto"):
            runs.append(Run(m.group("auto"), bold, italic, link=m.group("auto")))
        elif m.group("bitext"):
            runs += parse_inline(m.group("bitext"), True, True, link)
        elif m.group("btext") or m.group("b2text"):
            runs += parse_inline(m.group("btext") or m.group("b2text"), True, italic, link)
        else:
            runs += parse_inline(m.group("itext") or m.group("i2text"), bold, True, link)
        pos = m.end()
    if pos < len(text):
        runs.append(Run(text[pos:], bold, italic, link=link))
    return [r for r in runs if r.text or r.note]


def plain_text(text: str) -> str:
    """Heading text without Markdown marks (for the table of contents and anchors)."""
    return "".join(r.text for r in parse_inline(text))
