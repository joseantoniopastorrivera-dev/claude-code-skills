"""What build.py does with its input and without OpenOffice."""

import zipfile

import pytest

pytest.importorskip("docx")

import build  # noqa: E402
import emoji_png  # noqa: E402

TEXT = "---\ntitle: Con BOM\n---\n\n# Uno\n\ntexto\n"


@pytest.fixture
def no_openoffice(monkeypatch):
    monkeypatch.setattr(build, "find_aoo_python", lambda: None)


def test_a_bom_does_not_hide_the_front_matter(tmp_path, no_openoffice):
    md = tmp_path / "doc.md"
    md.write_text(TEXT, encoding="utf-8-sig")
    assert build.main([str(md), "--type", "study-guide", "--formats", "docx"]) == 0
    xml = zipfile.ZipFile(tmp_path / "doc.docx").read("word/document.xml").decode("utf-8")
    assert ">Con BOM<" in xml and "title:" not in xml


@pytest.mark.parametrize("content", [None, "# Título".encode("cp1252")])
def test_an_unreadable_file_is_an_input_error(tmp_path, capsys, content):
    md = tmp_path / "doc.md"
    if content:
        md.write_bytes(content)
    assert build.main([str(md), "--type", "assignment"]) == 2
    assert capsys.readouterr().err.startswith("error: ")
