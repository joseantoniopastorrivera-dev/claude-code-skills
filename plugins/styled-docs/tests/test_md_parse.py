from md_parse import parse, parse_inline, plain_text, slugify


def kinds(doc):
    return [b.kind for b in doc.blocks]


def test_front_matter_is_read_and_removed():
    doc = parse("---\ntitle: Tema 4\nauthor: \"Ana\"\n---\n# Uno\n")
    assert doc.front_matter == {"title": "Tema 4", "author": "Ana"}
    assert kinds(doc) == ["heading"]


def test_heading_attributes():
    doc = parse("# Chuleta final {#chuleta .compact}\n")
    h = doc.blocks[0]
    assert h.text == "Chuleta final"
    assert h.attrs == {"id": "chuleta", "classes": ["compact"]}


def test_code_fence_keeps_ascii_art_spacing():
    art = "┌────┐\n│ a  │\n└────┘"
    doc = parse(f"```\n{art}\n```\n")
    assert doc.blocks[0].kind == "code"
    assert doc.blocks[0].text == art


def test_heading_inside_code_is_not_a_heading():
    doc = parse("```\n# not a title\n```\n")
    assert kinds(doc) == ["code"]


def test_table_rows_and_escaped_pipe():
    doc = parse("| A | B |\n|---|:--:|\n| 1 | x \\| y |\n")
    assert doc.blocks[0].kind == "table"
    assert doc.blocks[0].items == [["A", "B"], ["1", "x | y"]]


def test_nested_list_and_ordered_flag():
    doc = parse("1. uno\n2. dos\n   - sub\n")
    items = doc.blocks[0].items
    assert items[0] == (0, True, "uno", 1)
    assert items[2] == (1, False, "sub", 0)


def test_blockquote_becomes_quote_with_children():
    doc = parse("> **Pregunta de test** texto\n> sigue\n")
    q = doc.blocks[0]
    assert q.kind == "quote"
    assert q.children[0].text == "**Pregunta de test** texto sigue"


def test_footnote_definitions_are_lifted_out():
    doc = parse("Texto[^a].\n\n[^a]: La nota\n    continúa.\n")
    assert kinds(doc) == ["para"]
    assert doc.footnotes == {"a": "La nota continúa."}


def test_pagebreak_and_rule():
    doc = parse("uno\n\n<!-- pagebreak -->\n\n---\n")
    assert kinds(doc) == ["para", "pagebreak", "rule"]


def test_inline_styles_links_and_notes():
    runs = parse_inline("a **b** *c* ***bi*** `d` [e](#f) [^n]")
    by_text = {r.text: r for r in runs if r.text.strip()}
    assert by_text["b"].bold and not by_text["b"].italic
    assert by_text["c"].italic and not by_text["c"].bold
    assert by_text["bi"].bold and by_text["bi"].italic
    assert by_text["d"].code
    assert by_text["e"].link == "#f"
    assert runs[-1].note == "n"


def test_snake_case_is_not_italic():
    runs = parse_inline("use set_location_relative here")
    assert len(runs) == 1 and not runs[0].italic


def test_slugify_is_github_like():
    assert slugify("Tema 2. Arquitectura **Swing**") == "tema-2-arquitectura-swing"
    assert slugify("Diseño") == "diseño"
    assert plain_text("Uso de `JFrame`") == "Uso de JFrame"


def test_blank_lines_do_not_split_a_list():
    doc = parse("1. uno\n\n2. dos\n\n   - sub\n\n3. tres\n\n- otra\n\ntexto\n")
    assert kinds(doc) == ["list", "list", "para"]
    assert [item[2] for item in doc.blocks[0].items] == ["uno", "dos", "sub", "tres"]


def test_code_inside_a_list_stays_a_code_block():
    doc = parse("1. uno\n   ```\n   a\n     b\n   ```\n2. dos\n")
    assert kinds(doc) == ["list", "code", "list"]
    assert doc.blocks[1].text == "a\n  b"
    assert doc.blocks[2].items == [(0, True, "dos", 2)]


def test_escaped_marks_print_as_they_are():
    assert plain_text(r"\*literal\* y \_otro\_, \[x\](y)") == "*literal* y _otro_, [x](y)"
    assert not any(r.italic or r.bold or r.link for r in parse_inline(r"\*literal\* \*\*b\*\*"))
    assert [r.text for r in parse_inline(r"`a\*b`")] == [r"a\*b"]
