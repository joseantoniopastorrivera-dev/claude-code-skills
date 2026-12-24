"""End to end with the real OpenOffice 4: Markdown -> DOCX -> ODT + PDF -> link check.
Skipped where OpenOffice is not installed (it takes about 10 seconds)."""

import json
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
