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


@pytest.mark.parametrize("text, expected", [
    ("C# & .NET", "C# &amp; .NET"),
    ("a < b > c", "a &lt; b &gt; c"),
    ("**Java** y **SQL**", "<b>Java</b> y <b>SQL</b>"),
    ("[web](https://example.com)", '<link href="https://example.com" color="#1F3A5F">web</link>'),
    ("[wiki](https://example.com/Java_(lenguaje))",
     '<link href="https://example.com/Java_(lenguaje)" color="#1F3A5F">wiki</link>'),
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


LETTER = """# Ana Ejemplo Núñez
Madrid · [ana@example.com](mailto:ana@example.com)

23 de diciembre de 2026

Estimado equipo:

En Biblioteca Ficticia escribí las pruebas.
"""


def paragraph_styles(blocks):
    return [b.style.name for b in blocks if isinstance(b, Paragraph)]


def test_letter_body_is_not_header():
    """The letter the skill describes has no "## " section: a blank line ends its header."""
    blocks = generate_pdf.build(LETTER, letter=True)
    assert paragraph_styles(blocks) == ["name", "header", "letter", "letter", "letter"]
    assert blocks[-1].style.fontSize == 11 and blocks[-1].style.alignment == 0


def test_blank_line_after_the_name_keeps_the_contact_line_in_the_header():
    blocks = generate_pdf.build("# Ana\n\nMadrid\n\nEstimado equipo:", letter=True)
    assert paragraph_styles(blocks) == ["name", "header", "letter"]


def test_a_letter_does_not_change_the_next_cv(tmp_path, monkeypatch):
    source = tmp_path / "letter.md"
    source.write_text(LETTER, encoding="utf-8")
    assert run_main(monkeypatch, source, tmp_path / "letter.pdf", "--letter") == 0
    assert generate_pdf.build("## Perfil\nTexto")[-1].style.fontSize == 9.5


def test_asterisk_bullets():
    blocks = generate_pdf.build("* Java\n**Git** a diario")
    assert [b.style.name for b in blocks] == ["bullet", "paragraph"]


def test_bom_keeps_the_name(tmp_path, monkeypatch):
    pypdf = pytest.importorskip("pypdf")
    source, target = tmp_path / "cv.md", tmp_path / "cv.pdf"
    source.write_text(SAMPLE_CV, encoding="utf-8-sig")  # what Notepad and PowerShell write
    assert run_main(monkeypatch, source, target) == 0
    assert pypdf.PdfReader(str(target)).metadata.title == "Ana Ejemplo Núñez"


def test_creates_the_output_folder(tmp_path, monkeypatch):
    source, target = tmp_path / "cv.md", tmp_path / "nueva" / "cv.pdf"
    source.write_text(SAMPLE_CV, encoding="utf-8")
    assert run_main(monkeypatch, source, target) == 0
    assert target.is_file()


@pytest.mark.parametrize("extra, warning", [
    ("- Una línea\n" * 90, "2 pages"),
    ("Łódź", "Łź"),
])
def test_problems_are_reported_and_fail(tmp_path, monkeypatch, capsys, extra, warning):
    source, target = tmp_path / "cv.md", tmp_path / "cv.pdf"
    source.write_text(SAMPLE_CV + extra, encoding="utf-8")
    assert run_main(monkeypatch, source, target) == 1
    assert warning in capsys.readouterr().err
    assert target.is_file()  # written anyway, to look at it


def test_symbols_the_pdf_can_draw_are_not_reported():
    assert generate_pdf.undrawable("Núñez → SQL ✓ € · «C#»") == ""


def test_wrong_arguments_print_usage(monkeypatch, capsys):
    assert run_main(monkeypatch, "solo-uno.md") == 2
    assert "Usage" in capsys.readouterr().out
