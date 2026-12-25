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


def test_docx_without_openoffice_says_what_is_missing(tmp_path, no_openoffice, capsys):
    md = tmp_path / "doc.md"
    md.write_text(TEXT, encoding="utf-8")
    assert build.main([str(md), "--type", "study-guide", "--formats", "docx"]) == 0
    assert "links are not checked" in capsys.readouterr().out
    assert build.main([str(md), "--type", "study-guide", "--formats", "docx,pdf"]) == 3


@pytest.mark.parametrize("blocked", ["out", "out/doc.docx"])
def test_a_file_that_cannot_be_written_is_not_a_broken_link(tmp_path, no_openoffice, capsys, blocked):
    md = tmp_path / "doc.md"
    md.write_text(TEXT, encoding="utf-8")
    if blocked == "out":
        (tmp_path / "out").write_text("a file, not a folder", encoding="utf-8")
    else:
        (tmp_path / "out" / "doc.docx").mkdir(parents=True)
    args = [str(md), "--type", "study-guide", "--formats", "docx", "--out-dir", str(tmp_path / "out")]
    assert build.main(args) == 2
    assert capsys.readouterr().err.startswith("error: ")


def test_an_openoffice_that_does_not_start_is_exit_3(tmp_path, monkeypatch, capsys):
    (tmp_path / "python.exe").write_text("not a program", encoding="utf-8")
    monkeypatch.setattr(build, "find_aoo_python", lambda: str(tmp_path / "python.exe"))
    md = tmp_path / "doc.md"
    md.write_text(TEXT, encoding="utf-8")
    assert build.main([str(md), "--type", "study-guide", "--formats", "pdf"]) == 3
    assert "OpenOffice did not start" in capsys.readouterr().err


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


@pytest.mark.parametrize("name, data", [("a.svg", b"<svg xmlns='http://www.w3.org/2000/svg'/>"), ("a.png", b"\x89PNG cut")])
def test_a_picture_that_cannot_be_read_is_a_warning(tmp_path, no_openoffice, capsys, name, data):
    (tmp_path / name).write_bytes(data)
    md = tmp_path / "doc.md"
    md.write_text(f"{TEXT}\n![Esquema]({name})\n", encoding="utf-8")
    assert build.main([str(md), "--type", "study-guide", "--formats", "docx"]) == 0
    assert f"image cannot be read (use PNG or JPEG): {name}" in capsys.readouterr().out
    xml = zipfile.ZipFile(tmp_path / "doc.docx").read("word/document.xml").decode("utf-8")
    assert ">[Esquema]<" in xml


def test_emoji_cache_survives_a_build_that_finished_first(tmp_path, monkeypatch):
    if not emoji_png.find_font():
        pytest.skip("no colour emoji font")
    monkeypatch.setattr(emoji_png, "CACHE", tmp_path)

    def busy(part, out):
        out.write_bytes(part.read_bytes())
        raise PermissionError
    monkeypatch.setattr(emoji_png.os, "replace", busy)
    out = emoji_png.emoji_png("✅")
    assert out.read_bytes().startswith(b"\x89PNG") and list(tmp_path.iterdir()) == [out]


@pytest.mark.parametrize("formats", ["pdf", "docx,pdf"])
def test_a_failed_build_leaves_the_docx_alone(tmp_path, no_openoffice, formats):
    md = tmp_path / "doc.md"
    md.write_text(TEXT, encoding="utf-8")
    (tmp_path / "doc.docx").write_bytes(b"edited by hand")
    assert build.main([str(md), "--type", "study-guide", "--formats", formats]) == 3
    assert (tmp_path / "doc.docx").read_bytes() == b"edited by hand"
