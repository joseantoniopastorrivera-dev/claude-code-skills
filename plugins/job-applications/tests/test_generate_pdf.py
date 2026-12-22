"""Tests for generate_pdf.py: Markdown blocks, inline markup and the one-page PDF.

The CV used here is invented: no real person's data.
"""
import os
import sys

import pytest

pytest.importorskip("reportlab")
from reportlab.platypus import HRFlowable, Paragraph, Table  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import generate_pdf  # noqa: E402

SAMPLE_CV = """# Ana Ejemplo Núñez
Desarrolladora junior · Java, C# & .NET
Madrid · ana@example.com · [github.com/ana-ejemplo](https://github.com/ana-ejemplo)

## Experiencia
### Prácticas de desarrollo | Empresa Ficticia | 2026
- Mantenimiento de una API en **Spring Boot**
- Tests con JUnit

## Formación
### Técnico Superior en DAM | IES de ejemplo | 2025-2027
Proyecto final: aplicación de escritorio con Swing.
"""


@pytest.fixture(autouse=True)
def restore_styles():
    """main(--letter) changes the shared paragraph style: put it back after each test."""
    style = generate_pdf.STYLES["paragraph"]
    saved = (style.fontSize, style.leading, style.spaceAfter)
    yield
    style.fontSize, style.leading, style.spaceAfter = saved


@pytest.mark.parametrize("text, expected", [
    ("C# & .NET", "C# &amp; .NET"),
    ("a < b > c", "a &lt; b &gt; c"),
    ("**Java** y **SQL**", "<b>Java</b> y <b>SQL</b>"),
    ("[web](https://example.com)", '<link href="https://example.com" color="#1F3A5F">web</link>'),
])
def test_inline_escapes_and_converts(text, expected):
    assert generate_pdf.inline(text) == expected


def test_entry_puts_the_last_part_on_the_right():
    table = generate_pdf.entry("Prácticas | Empresa | Lugar | 2026")
    assert isinstance(table, Table)
    left, right = table._cellvalues[0]
    assert left.text == "<b>Prácticas</b> · Empresa · Lugar"
    assert right.text == "2026"


def test_entry_without_bars_is_a_title():
    block = generate_pdf.entry("Solo el puesto")
    assert isinstance(block, Paragraph) and block.text == "<b>Solo el puesto</b>"


def test_build_recognises_each_block():
    blocks = generate_pdf.build(SAMPLE_CV)
    styles = [b.style.name if isinstance(b, Paragraph) else type(b).__name__ for b in blocks]
    assert styles == ["name", "header", "header",
                      "section", "HRFlowable", "Table", "bullet", "bullet",
                      "section", "HRFlowable", "Table", "paragraph"]
    assert blocks[3].text == "EXPERIENCIA"  # section titles in upper case
    assert isinstance(blocks[4], HRFlowable)


def test_text_after_the_first_section_is_not_header():
    blocks = generate_pdf.build("# Nombre\nTitular\n## Perfil\nTexto normal")
    assert [b.style.name for b in blocks if isinstance(b, Paragraph)] == \
        ["name", "header", "section", "paragraph"]


def run_main(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["generate_pdf.py", *map(str, args)])
    return generate_pdf.main()


def test_main_writes_a_one_page_pdf_with_accents(tmp_path, monkeypatch, capsys):
    pypdf = pytest.importorskip("pypdf")
    source, target = tmp_path / "cv.md", tmp_path / "cv.pdf"
    source.write_text(SAMPLE_CV, encoding="utf-8")
    assert run_main(monkeypatch, source, target) == 0
    assert "(1 page)" in capsys.readouterr().out
    reader = pypdf.PdfReader(str(target))
    assert len(reader.pages) == 1
    text = reader.pages[0].extract_text()
    assert "Núñez" in text and "C# & .NET" in text
    assert reader.metadata.title == "Ana Ejemplo Núñez"  # what ATS filters read


def test_letter_uses_larger_paragraphs(tmp_path, monkeypatch):
    source = tmp_path / "carta.md"
    source.write_text("# Ana Ejemplo\nMadrid\n## Carta\nEstimada empresa:", encoding="utf-8")
    assert run_main(monkeypatch, source, tmp_path / "carta.pdf", "--letter") == 0
    assert generate_pdf.STYLES["paragraph"].fontSize == 11


def test_wrong_arguments_print_usage(monkeypatch, capsys):
    assert run_main(monkeypatch, "solo-uno.md") == 2
    assert "Usage" in capsys.readouterr().out
