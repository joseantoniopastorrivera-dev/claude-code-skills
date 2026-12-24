"""check_pdf.py against tiny hand-made PDFs (the parser does not need a valid xref table)."""

import zlib

import pytest

import check_pdf


def make_pdf(link_dicts, names_tree=False, dests=None, packed=False):
    """Two pages; page 1 carries one /Link annotation per dict in link_dicts."""
    objs = {}
    annots = []
    for i, body in enumerate(link_dicts):
        num = 10 + i
        objs[num] = f"<< /Type /Annot /Subtype /Link /Rect [0 0 10 10] {body} >>"
        annots.append(f"{num} 0 R")
    dests = dests or {}
    if names_tree:
        flat = " ".join(f"({k}) [{v} 0 R /XYZ 0 800 0]" for k, v in dests.items())
        objs[6] = f"<< /Dests 7 0 R >>"
        objs[7] = f"<< /Names [{flat}] >>"
        catalog = "<< /Type /Catalog /Pages 2 0 R /Names 6 0 R >>"
    else:
        flat = " ".join(f"/{k} [{v} 0 R /XYZ 0 800 0]" for k, v in dests.items())
        objs[6] = f"<< {flat} >>"
        catalog = "<< /Type /Catalog /Pages 2 0 R /Dests 6 0 R >>"
    objs[1] = catalog
    objs[2] = "<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>"
    objs[3] = f"<< /Type /Page /Parent 2 0 R /Annots [{' '.join(annots)}] >>"
    objs[4] = "<< /Type /Page /Parent 2 0 R >>"
    out = "%PDF-1.4\n"
    if packed:
        # Put the link annotations in a compressed object stream, as newer writers do.
        inner = {k: objs.pop(k) for k in list(objs) if k >= 10}
        header, body, offset = [], "", 0
        for num, text in inner.items():
            header.append(f"{num} {offset}")
            body += text + "\n"
            offset = len(body)
        head = " ".join(header) + "\n"
        data = zlib.compress((head + body).encode("latin-1"))
        objs[20] = (f"<< /Type /ObjStm /N {len(inner)} /First {len(head)} /Filter /FlateDecode "
                    f"/Length {len(data)} >>\nstream\n", data)
    raw = out.encode("latin-1")
    for num, text in objs.items():
        if isinstance(text, tuple):
            raw += f"{num} 0 obj\n{text[0]}".encode("latin-1") + text[1] + b"\nendstream\nendobj\n"
        else:
            raw += f"{num} 0 obj\n{text}\nendobj\n".encode("latin-1")
    return raw + b"%%EOF\n"


def test_explicit_page_destination_is_ok_and_page_is_reported():
    r = check_pdf.analyze(make_pdf(["/Dest [4 0 R /XYZ 0 800 0]"]))
    assert r["internal_ok"] == 1 and not r["broken"]
    assert r["links"] == [{"from_page": 1, "to_page": 2}]


def test_a_link_to_its_own_corner_is_broken():
    # The /Rect of every link here is [0 0 10 10] on page 1.
    r = check_pdf.analyze(make_pdf(["/Dest [3 0 R /XYZ 5 10 0]", "/Dest [3 0 R /XYZ 5 400 0]", "/Dest [4 0 R /XYZ 5 10 0]"]))
    assert len(r["broken"]) == 1 and "points at itself" in r["broken"][0]["reason"]
    assert r["internal_ok"] == 2


def test_links_to_one_place_count_as_one_destination():
    r = check_pdf.analyze(make_pdf(["/Dest [4 0 R /XYZ 0 800 0]"] * 2 + ["/Dest [4 0 R /XYZ 0 300 0]"]))
    assert r["internal_ok"] == 3 and r["destinations"] == 2


def test_named_destination_in_dests_dict_and_in_names_tree():
    for tree in (False, True):
        r = check_pdf.analyze(make_pdf(["/Dest /toc-1", "/A << /S /GoTo /D (toc-1) >>"],
                                       names_tree=tree, dests={"toc-1": 4}))
        assert r["internal_ok"] == 2, r


def test_missing_named_destination_is_broken():
    r = check_pdf.analyze(make_pdf(["/Dest /nowhere"], dests={"toc-1": 4}))
    assert r["internal_ok"] == 0
    assert "does not exist" in r["broken"][0]["reason"]


def test_file_links_and_hash_uris_are_broken_external_uris_are_not():
    r = check_pdf.analyze(make_pdf([
        "/A << /S /GoToR /F (doc.pdf) /D (x) >>",
        "/A << /S /URI /URI (#sd_h1) >>",
        "/A << /S /URI /URI (https://example.org) >>",
    ]))
    assert len(r["broken"]) == 2
    assert r["external"] == 1


def test_destination_that_is_not_a_page():
    r = check_pdf.analyze(make_pdf(["/Dest [99 0 R /Fit]"]))
    assert r["broken"] and "not a page" in r["broken"][0]["reason"]


def test_links_inside_compressed_object_streams_are_found():
    r = check_pdf.analyze(make_pdf(["/Dest [4 0 R /Fit]", "/Dest [3 0 R /Fit]"], packed=True))
    assert r["internal_ok"] == 2


def test_cli_exit_codes(tmp_path, capsys):
    good = tmp_path / "good.pdf"
    good.write_bytes(make_pdf(["/Dest [4 0 R /Fit]"]))
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(make_pdf(["/Dest /nowhere"]))
    junk = tmp_path / "junk.pdf"
    junk.write_bytes(b"hello")
    assert check_pdf.main([str(good)]) == 0
    assert check_pdf.main([str(good), "--min-internal", "2"]) == 1     # fewer links than expected
    assert check_pdf.main([str(bad)]) == 1
    assert check_pdf.main([str(junk)]) == 2


@pytest.mark.parametrize("raw,expected", [(b"(a\\(b\\)c)", "a(b)c"), (b"<feff0041>", "A")])
def test_string_decoding(raw, expected):
    tokens = list(check_pdf.tokenize(raw))
    assert tokens[0] == ("str", expected)
