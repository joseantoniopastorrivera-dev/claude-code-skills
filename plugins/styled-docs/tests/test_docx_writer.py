"""The .docx written by docx_writer: every link has its bookmark, notes go and come back."""

import os
import re
import subprocess
import sys
import zipfile

import pytest

pytest.importorskip("docx")

import build  # noqa: E402
from config import load_config  # noqa: E402
from docx_writer import page_token, write_docx  # noqa: E402
from md_parse import parse  # noqa: E402

SAMPLE = """# Guía de prueba

# Parte uno

Texto con nota[^a] y enlace a [la parte dos](#parte-dos).

## Detalle

> **Pregunta de test** ¿Sí?

```
┌──┐
└──┘
```

# Parte dos

Otra llamada[^a] y otra nota[^b].

# Chuleta {.compact}

| A | B |
|---|---|
| 1 | 2 |

[^a]: Nota A.
[^b]: Nota B.
"""


def build_xml(tmp_path, doc_type="study-guide", text=SAMPLE, sets=()):
    parsed = parse(text)
    cfg = load_config(doc_type, None, sets, parsed.front_matter)
    out = tmp_path / "out.docx"
    manifest = write_docx(parsed, cfg, tmp_path, out)
    xml = zipfile.ZipFile(out).read("word/document.xml").decode("utf-8")
    return manifest, xml, cfg


def test_every_internal_link_has_a_bookmark(tmp_path):
    manifest, xml, _ = build_xml(tmp_path)
    anchors = re.findall(r'w:anchor="([^"]+)"', xml)
    bookmarks = set(re.findall(r'<w:bookmarkStart [^>]*w:name="([^"]+)"', xml))
    assert anchors and set(anchors) <= bookmarks
    assert manifest["internal_links"] == len(anchors)
    assert manifest["warnings"] == []


def test_toc_has_one_entry_per_heading_plus_notes(tmp_path):
    manifest, xml, _ = build_xml(tmp_path)
    # Parte uno, Detalle, Parte dos, Chuleta, Notas (the first H1 became the title)
    assert manifest["toc_entries"] == 5
    assert xml.count("PAGEREF") == 5
    assert page_token("sd_h1") in xml


def test_notes_go_and_come_back(tmp_path):
    manifest, xml, _ = build_xml(tmp_path)
    assert manifest["notes"] == 2
    for n in (1, 2):
        assert f'w:anchor="sd_n{n}"' in xml          # call -> note
        assert f'w:anchor="sd_r{n}"' in xml          # note -> back to the first call
        assert f'w:name="sd_r{n}"' in xml and f'w:name="sd_n{n}"' in xml
    assert xml.count('w:anchor="sd_n1"') == 2         # note A is called twice
    assert "↑ volver" in xml


def test_first_h1_becomes_title_and_language_is_set(tmp_path):
    _, xml, cfg = build_xml(tmp_path)
    assert cfg["meta"]["title"] == "Guía de prueba"
    styles = zipfile.ZipFile(tmp_path / "out.docx").read("word/styles.xml").decode("utf-8")
    assert 'w:lang w:val="es-ES"' in styles


def test_numbered_headings_skip_bibliography(tmp_path):
    text = "# Intro\n## Uno\n## Dos\n# Final\n# Bibliografía\n- x\n"
    manifest, xml, _ = build_xml(tmp_path, "assignment", text, sets=["meta.title=T"])
    for label in ("1  Intro", "1.1  Uno", "1.2  Dos", "2  Final"):
        assert label.split("  ")[0] + "  " in xml
    assert "3  Bibliografía" not in xml
    assert manifest["warnings"] == []


def test_bibliography_title_with_emoji(tmp_path):
    for title in ("Referencias 📚", "📚 Referencias", "Bibliografía:"):
        text = f"# Intro\n# {title}\n- x\n"
        manifest, xml, _ = build_xml(tmp_path, "assignment", text, sets=["meta.title=T"])
        assert manifest["warnings"] == [], title
        assert "2  " not in xml, title


def test_forbid_emojis_warns_once_per_emoji(tmp_path):
    text = "# Idea 💡\nTexto 💡 y 🚀.\n\n```\n📦 dibujo\n```\n# Referencias\n- x\n"
    manifest, _, _ = build_xml(tmp_path, "assignment", text, sets=["meta.title=T", "forbid_emojis=true"])
    found = [w for w in manifest["warnings"] if "forbid_emojis" in w]
    assert found == ["emojis are not allowed in this document (forbid_emojis): 💡 🚀"]
    manifest, _, _ = build_xml(tmp_path, "assignment", text, sets=["meta.title=T"])
    assert not any("forbid_emojis" in w for w in manifest["warnings"])


def test_warnings_for_missing_bibliography_and_bad_link(tmp_path):
    text = "# Intro\nVer [x](#no-existe) y nota[^z].\n"
    manifest, _, _ = build_xml(tmp_path, "assignment", text, sets=["meta.title=T"])
    joined = " ".join(manifest["warnings"])
    assert "bibliography" in joined
    assert "#no-existe" in joined
    assert "[^z]" in joined


def test_patch_docx_pages_writes_numbers_or_asks_word(tmp_path):
    build_xml(tmp_path)
    docx = tmp_path / "out.docx"
    build.patch_docx_pages(docx, {"sd_h1": "2"})
    xml = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8")
    assert "[[pg:" not in xml
    build_xml(tmp_path)
    build.patch_docx_pages(docx, {})
    settings = zipfile.ZipFile(docx).read("word/settings.xml").decode("utf-8")
    assert "updateFields" in settings


def test_page_map_reads_converter_output():
    assert build.page_map('bookmarks: 3\npages: {"sd_h1": "2"}\nwritten x') == {"sd_h1": "2"}
    assert build.page_map("written x") == {}


@pytest.mark.parametrize("text", ["# A\n\ntexto\n\n[^z]: huérfana\n",
                                  "# A\n\n```text\nHick[^h]\n\n[^h]: Hick 1952.\n```\n"])
def test_index_lists_notes_only_when_one_is_called(tmp_path, text):
    xml = build_xml(tmp_path, text=text)[1]
    assert "Notas" not in xml
    assert "[^h]: Hick 1952." in xml or "Hick" not in text


@pytest.mark.parametrize("text", ["- item[^a]", "> cita[^a]", "| A |\n|---|\n| x[^a] |", "## B[^a]"])
def test_notes_called_from_any_block_reach_the_index(tmp_path, text):
    xml = build_xml(tmp_path, text=f"# T\n\n# A\n\n{text}\n\n[^a]: nota\n")[1]
    assert xml.count(">Notas<") == 2             # index entry and section


def test_a_note_in_a_heading_opens_no_second_bookmark(tmp_path):
    xml = build_xml(tmp_path, text="# T\n\n# A[^a]\n\nx[^b]\n\n[^a]: uno\n[^b]: dos\n")[1]
    marks = re.findall(r"<w:bookmark(Start|End)", xml)
    assert marks == ["Start", "End"] * (len(marks) // 2)      # OpenOffice loses a nested one
    heading = re.search(r'w:name="(sd_h\d+)"', xml).group(1)
    assert re.findall(r'w:anchor="(\w+)"', xml)[-2:] == [heading, "sd_r2"]


def test_emoji_warning_prints_on_a_windows_pipe(tmp_path):
    md = tmp_path / "doc.md"
    md.write_text("# T\n\n# Uno ✅\n", encoding="utf-8")
    proc = subprocess.run([sys.executable, build.__file__, str(md), "--type", "study-guide", "--formats", "docx",
                           "--set", "forbid_emojis=true"],
                          capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
    assert proc.returncode == 0, proc.stderr
    assert "✅" in proc.stdout.decode("utf-8")



@pytest.mark.parametrize("text, expected", [
    ("1. a\n\n2. b\n\n3. c", ["1.", "2.", "3."]),
    ("5. a\n6. b", ["5.", "6."]),
    ("1. a\n1. b", ["1.", "2."]),
    ("1. a\n   ```\n   x\n   ```\n2. b", ["1.", "2."]),
    ("1. a\n   1. x\n   2. y\n2. b\n   1. z", ["1.", "1.", "2.", "2.", "1."]),
])
def test_numbered_lists_keep_their_numbers(tmp_path, text, expected):
    xml = build_xml(tmp_path, text=f"# T\n\n# A\n\n{text}\n", sets=["toc.page_numbers=false"])[1]
    assert re.findall(r">(\d+\.)<", xml) == expected


def test_a_heading_inside_a_quote_is_text(tmp_path):
    xml = build_xml(tmp_path, text="# T\n\n# A\n\n> ## Dentro\n>\n> texto\n")[1]
    assert xml.count(">Dentro<") == 1            # in the callout, not in the index


@pytest.mark.parametrize("text, target, warned", [
    ("[v](#anexo)\n\n# A {#anexo}\n\n# B {#anexo}", "A", True),
    ("[v](#anexo)\n\n# A {#anexo}\n\n# Anexo", "A", False),
])
def test_a_repeated_anchor_goes_to_the_first_section(tmp_path, text, target, warned):
    manifest, xml, _ = build_xml(tmp_path, text=f"# T\n\n# Uno\n\n{text}\n")
    body = xml[xml.index(">v<") - 600:]
    link = re.findall(r'w:anchor="(\w+)"', body[:600])[-1]
    section = xml[xml.index(f'w:name="{link}"'):]
    assert re.search(r"<w:t[^>]*>([^<]+)", section).group(1) == target
    assert any("two sections share" in w for w in manifest["warnings"]) == warned
