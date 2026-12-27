"""End to end with the real OpenOffice 4: Markdown -> DOCX -> ODT + PDF -> link check.
Skipped where OpenOffice is not installed (it takes about 10 seconds)."""

import json
import re
import zipfile

import pytest

pytest.importorskip("docx")

import build  # noqa: E402
import check_pdf  # noqa: E402

pytestmark = pytest.mark.skipif(not build.find_aoo_python(), reason="OpenOffice 4 not installed")

DOC = """---
title: Prueba
author: Ana
---

# Primera

Texto[^a] con emoji ✅.

# Segunda

```
┌─┐
└─┘
```

# Bibliografía

- Libro.

[^a]: Nota.
"""


def test_assignment_pdf_has_working_toc_and_notes(tmp_path):
    md = tmp_path / "doc.md"
    md.write_text(DOC, encoding="utf-8")
    args = [str(md), "--type", "assignment", "--formats", "pdf,docx,odt", "--out-dir", str(tmp_path / "out")]
    assert build.main(args) == 0
    pdf = (tmp_path / "out" / "doc.pdf").read_bytes()
    report = check_pdf.analyze(pdf)
    assert not report["broken"]
    toc_targets = sorted(link["to_page"] for link in report["links"] if link["from_page"] == 1)
    assert toc_targets[:4] == [2, 2, 2, 2]           # short doc: every section on page 2
    assert b"/Lang(es-ES)" in pdf
    docx_xml = zipfile.ZipFile(tmp_path / "out" / "doc.docx").read("word/document.xml").decode("utf-8")
    assert "[[pg:" not in docx_xml                   # real page numbers written back
    assert (tmp_path / "out" / "doc.odt").exists()
    assert (tmp_path / "doc.styled-docs.json").exists()


def test_only_pdf_is_kept_and_the_choice_is_saved(tmp_path):
    md = tmp_path / "doc.md"
    md.write_text(DOC, encoding="utf-8")
    out = tmp_path / "out"
    assert build.main([str(md), "--type", "study-guide", "--formats", "pdf", "--out-dir", str(out)]) == 0
    assert sorted(p.name for p in out.iterdir()) == ["doc.pdf"]
    saved = json.loads((tmp_path / "doc.styled-docs.json").read_text(encoding="utf-8"))
    assert saved["formats"] == ["pdf"]


@pytest.mark.parametrize("page_numbers", ["true", "false"])
def test_a_missing_bookmark_fails_the_link_check(tmp_path, monkeypatch, capsys, page_numbers):
    """OpenOffice points a link without its bookmark at the link itself, which is a valid page."""
    import docx_writer
    real = docx_writer.add_bookmark_start
    monkeypatch.setattr(docx_writer, "add_bookmark_start",
                        lambda p, name, bid: real(p, "lost" if name == "sd_h2" else name, bid))
    md = tmp_path / "doc.md"
    md.write_text(DOC, encoding="utf-8")
    assert build.main([str(md), "--type", "assignment", "--set", f"toc.page_numbers={page_numbers}"]) == 1
    assert "points at itself" in capsys.readouterr().out


def test_notes_in_headings_keep_every_link_in_place(tmp_path):
    md = tmp_path / "doc.md"
    md.write_text("# T\n\n# [^1] A[^2]\n\nx\n\n# C\n\ny[^3]\n\n[^1]: a\n[^2]: b\n[^3]: c\n", encoding="utf-8")
    assert build.main([str(md), "--type", "study-guide"]) == 0
    links = check_pdf.analyze((tmp_path / "doc.pdf").read_bytes())["links"]
    went = {(link["from_page"], link["to_page"]) for link in links}
    assert went == {(1, 2), (1, 3), (1, 4), (2, 4), (3, 4), (4, 2), (4, 3)}


def test_a_large_picture_appears_once_in_the_odt(tmp_path):
    image = pytest.importorskip("PIL.Image")
    image.new("RGB", (400, 200), "navy").save(tmp_path / "big.png")
    md = tmp_path / "doc.md"
    md.write_text("# T\n\n# A\n\n![Foto](big.png)\n", encoding="utf-8")
    assert build.main([str(md), "--type", "study-guide", "--formats", "odt"]) == 0
    xml = zipfile.ZipFile(tmp_path / "doc.odt").read("content.xml").decode("utf-8")
    assert xml.count("<draw:frame") == 1


def test_docx_index_has_the_pages_of_the_pdf(tmp_path):
    """Emojis change the height of their lines, so page numbers are read after placing them."""
    lines = "\n".join(f"- punto {i} ✅" for i in range(60))
    md = tmp_path / "doc.md"
    md.write_text(f"# T\n\n# A\n\n{lines}\n\n# B\n\n{lines}\n\n# C\n\nfin\n", encoding="utf-8")
    assert build.main([str(md), "--type", "assignment", "--formats", "pdf,docx"]) == 0
    links = check_pdf.analyze((tmp_path / "doc.pdf").read_bytes())["links"]
    xml = zipfile.ZipFile(tmp_path / "doc.docx").read("word/document.xml").decode("utf-8")
    shown = re.findall(r'PAGEREF sd_h\d+ .*?"separate"/></w:r><w:r>.*?<w:t[^>]*>(\d+)</w:t>', xml)
    assert len(shown) == 3 and set(map(int, shown)) == {link["to_page"] for link in links if link["from_page"] == 1}


def test_docx_alone_gets_page_numbers_and_a_link_check(tmp_path, capsys):
    md = tmp_path / "doc.md"
    md.write_text(DOC, encoding="utf-8")
    out = tmp_path / "out"
    assert build.main([str(md), "--type", "assignment", "--formats", "docx", "--out-dir", str(out)]) == 0
    assert [p.name for p in out.iterdir()] == ["doc.docx"]
    printed = capsys.readouterr().out
    assert "link check:" in printed and "doc.pdf" not in printed
    xml = zipfile.ZipFile(out / "doc.docx").read("word/document.xml").decode("utf-8")
    assert re.search(r'fldCharType="separate"/></w:r><w:r><w:t>2</w:t>', xml)
