import re
import string
from pathlib import Path

import pytest

import i18n
from duplicates import UnionFind, match_key, name_key

SCRIPTS = Path(i18n.__file__).parent
USED = sorted({key for name in ("common.py", "inventory.py", "duplicates.py")
               for key in re.findall(r'\bt\("(\w+)"', (SCRIPTS / name).read_text(encoding="utf-8"))})


@pytest.mark.parametrize("a, b", [
    ("01. Orbe - Hollow 2.flac", "149 - Orbe - Hollow 2.flac"),            # another track number
    ("Bjørn Skår - Low Tide.flac", "Bjorn Skar - Low Tide.m4a"),           # accents and extension
    ("Orbe - Hollow (Original Mix).flac", "Orbe - Hollow.flac"),
])
def test_name_key_matches_variants(a, b):
    assert name_key(a) == name_key(b)


def test_name_key_tells_remixes_apart():
    assert name_key("Orbe - Hollow.flac") != name_key("Orbe - Hollow (Kael remix).flac")


@pytest.mark.parametrize("a, b", [
    ("Лира - Снег 2.flac", "Ветер - Дом 2.flac"),
    ("月光 - 夜.flac", "海 - 朝.flac"),
])
def test_name_key_reads_every_alphabet(a, b):
    assert name_key(a) and name_key(a) != name_key(b)


@pytest.mark.parametrize("file, artist, title, usable", [
    ("01. Orbe - Hollow.wav", "", "", True),
    ("Orbe_-_Hollow.wav", "", "", True),
    ("01 - Intro.wav", "", "", False),
    ("Track 01.wav", "", "", False),
    ("01 - Intro.wav", "Orbe", "Intro", True),
    ("01 - Intro.wav", "", "Intro", False),
])
def test_match_key_needs_an_artist(file, artist, title, usable):
    assert bool(match_key({"file": file, "artist": artist, "title": title})) == usable


def test_union_find_is_transitive():
    uf = UnionFind(4)
    uf.union(0, 1)          # 0 and 1 share a name
    uf.union(1, 2)          # 1 and 2 share the audio
    assert uf.root(0) == uf.root(2)
    assert uf.root(3) != uf.root(0)


@pytest.mark.parametrize("key", USED)
def test_every_text_has_the_same_placeholders_in_every_language(key):
    """A {name} missing in one translation would crash only in that language."""
    texts = i18n.MESSAGES[key]
    assert set(texts) == set(i18n.LANGUAGES) == {"en", "es", "nl"}
    fields = {frozenset(f for _, f, _, _ in string.Formatter().parse(text) if f) for text in texts.values()}
    assert len(fields) == 1


@pytest.mark.parametrize("argv, env, expected", [
    (["x"], None, "en"),
    (["x", "--lang", "es"], None, "es"),
    (["x"], "nl", "nl"),
    (["x", "--lang=es"], None, "es"),
    (["x", "--lang", "es"], "nl", "es"),      # the command line wins
])
def test_detect_language(monkeypatch, argv, env, expected):
    monkeypatch.delenv("MLO_LANG", raising=False)
    if env:
        monkeypatch.setenv("MLO_LANG", env)
    assert i18n.detect_language(argv) == expected
