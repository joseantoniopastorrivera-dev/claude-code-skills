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


def test_another_type_brings_its_rules_and_keeps_the_user_changes(tmp_path):
    first = config.load_config("study-guide", None, ["cover=true", "formats=pdf"], {"author": "Ana"})
    first["formats"] = ["docx"]
    saved = tmp_path / "x.styled-docs.json"
    saved.write_text(json.dumps(first), encoding="utf-8")
    cfg = config.load_config("assignment", saved)
    assert cfg["numbered_headings"] and cfg["require_bibliography"] and not cfg["chapter_breaks"]
    assert cfg["toc"]["depth"] == 2
    assert cfg["cover"] and cfg["formats"] == ["docx"] and cfg["meta"]["author"] == "Ana"


@pytest.mark.parametrize("assignment, message", [
    ("coverr=true", "did you mean 'cover'"),
    ("toc.deph=1", "did you mean 'depth'"),
    ("toc=false", "toc is a group"),
    ("toc.depth=0", "from 1 to 6"),
    ("toc.depth=true", "takes a number"),
    ("cover=False", "takes true or false"),
    ("cover.x=1", "unknown rule"),
    ("fonts.body_size=big", "takes a number"),
])
def test_a_wrong_rule_is_an_error(assignment, message):
    with pytest.raises(ValueError, match=message):
        config.load_config("assignment", sets=[assignment])


@pytest.mark.parametrize("saved, message", [
    ([], "the saved config is a group"),
    ({"type": "assignment", "page": "A4"}, "page is a group"),
    ({"type": "assignment", "page": {"margins_cm": {"top": "2"}}}, "page.margins_cm.top takes a number"),
    ({"type": "assignment", "cover": "yes"}, "cover takes true or false"),
])
def test_a_wrong_saved_rule_is_an_error(tmp_path, saved, message):
    path = tmp_path / "x.styled-docs.json"
    path.write_text(json.dumps(saved), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        config.load_config("assignment", path)


def test_a_file_saved_by_0_1_0_still_loads(tmp_path):
    path = tmp_path / "x.styled-docs.json"
    path.write_text(json.dumps({"type": "assignment", "coverr": True, "meta": {"date": 2026}}), encoding="utf-8")
    assert config.load_config(None, path)["meta"]["date"] == "2026"


@pytest.mark.parametrize("value", [5, True, None, {"pdf": 1}, "", "doc"])
def test_formats_of_another_kind_are_an_error(value):
    with pytest.raises(ValueError, match="formats must be"):
        config.parse_formats(value)


def test_text_rules_keep_numbers_as_text():
    cfg = config.load_config("assignment", sets=["meta.date=2026", 'meta.author="Ana"', "meta.group=2"])
    assert (cfg["meta"]["date"], cfg["meta"]["author"], cfg["meta"]["group"]) == ("2026", "Ana", "2")
