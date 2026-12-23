import json

import pytest

import config


def test_every_profile_has_a_label_and_loads():
    types = config.list_types()
    assert {"study-guide", "assignment", "topic-presentation"} <= set(types)
    for name, label in types.items():
        assert label.get("es") and label.get("en")
        cfg = config.load_config(name)
        assert cfg["type"] == name
        assert cfg["toc"]["depth"] >= 1          # the clickable index is never switched off


def test_type_rules_differ_as_agreed():
    guide = config.load_config("study-guide")
    work = config.load_config("assignment")
    assert guide["cover"] is False and guide["numbered_headings"] is False
    assert guide["compact_sections"] and guide["callouts"] and guide["notes"]["back_links"]
    assert work["numbered_headings"] and work["require_bibliography"] and work["footer"]["with_author"]


def test_precedence_defaults_profile_saved_front_matter_set(tmp_path):
    saved = tmp_path / "doc.styled-docs.json"
    saved.write_text(json.dumps({"type": "assignment", "toc": {"depth": 3}, "meta": {"author": "Saved"}}),
                     encoding="utf-8")
    cfg = config.load_config(None, saved, ["meta.author=Set", "cover=true"], {"title": "FM", "author": "FM"})
    assert cfg["type"] == "assignment"          # taken from the saved file
    assert cfg["toc"]["depth"] == 3             # saved beats profile
    assert cfg["toc"]["page_numbers"] is True   # nested merge keeps sibling keys
    assert cfg["meta"]["title"] == "FM"         # front matter
    assert cfg["meta"]["author"] == "Set"       # --set wins
    assert cfg["cover"] is True


def test_unknown_or_missing_type_is_an_error():
    with pytest.raises(ValueError):
        config.load_config("poster")
    with pytest.raises(ValueError):
        config.load_config(None)


def test_set_needs_key_value():
    with pytest.raises(ValueError):
        config.apply_set({}, "cover")
    assert config.apply_set({}, "meta.title=a=b") == {"meta": {"title": "a=b"}}


def test_strings_follow_language():
    assert config.strings_for({"language": "es-ES"})["toc"] == "Índice"
    assert config.strings_for({"language": "en-GB"})["toc"] == "Contents"


def test_formats_default_parse_and_order():
    assert config.load_config("study-guide")["formats"] == ["pdf"]
    assert config.parse_formats("odt, PDF") == ["pdf", "odt"]
    assert config.parse_formats(["docx"]) == ["docx"]
    for bad in ("", "pdf,epub", []):
        with pytest.raises(ValueError):
            config.parse_formats(bad)
