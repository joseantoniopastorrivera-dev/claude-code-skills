"""Both scripts, end to end, on generated libraries."""
import hashlib
import struct
from pathlib import Path

import pytest

import sample_library as sample

EXPECTED = {   # lang -> texts the two scripts print for sample_library.build()
    "en": ("Total: 16 | Broken: 1 | Truncated: 1", "Unique tracks: 9", "Extra copies: 5"),
    "es": ("Total: 16 | Rotos: 1 | Truncados: 1", "Canciones únicas: 9", "Archivos sobrantes: 5"),
    "nl": ("Totaal: 16 | Kapot: 1 | Afgekapt: 1", "Unieke nummers: 9", "Overbodige kopieën: 5"),
}


def snapshot(root: Path) -> dict:
    """Content and modification time of every file, except the report's own folder."""
    return {p.relative_to(root).as_posix(): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
            for p in root.rglob("*") if p.is_file() and "_mlo" not in p.parts}


@pytest.mark.parametrize("lang", EXPECTED)
def test_figures_and_music_untouched(tmp_path, report, lang):
    sample.build(tmp_path)
    before = snapshot(tmp_path)
    text, rows = report(tmp_path, lang)
    for expected in EXPECTED[lang]:
        assert expected in text
    assert snapshot(tmp_path) == before
    assert len(before) == 16
    assert {p.name for p in tmp_path.iterdir()} == {"January List", "February List", "March Downloads", "_mlo"}
    assert set(rows) == {"inventory", "tracks", "files", "to_redownload"}
    assert all("\\" not in r["relative_path"] for r in rows["inventory"])


@pytest.mark.parametrize("damage", [
    lambda f: f.write_bytes(f.read_bytes()[:-1] + b"!"),
    lambda f: f.rename(f.with_name("other.mp3")),
    lambda f: f.unlink(),
])
def test_the_snapshot_notices_damage(tmp_path, damage):
    """Proves the check above can fail."""
    track = sample.make_mp3(tmp_path / "a.mp3", "A")
    before = snapshot(tmp_path)
    damage(track)
    assert snapshot(tmp_path) != before


def test_each_signal_finds_its_copies(tmp_path, report):
    sample.build(tmp_path)
    _, rows = report(tmp_path)
    tracks = {Path(r["chosen_file"]).name: r for r in rows["tracks"]}

    assert tracks["06. Orbe - Hollow.wav"]["copies"] == "2"         # by name: the WAV beats the MP3
    fever = next(r for name, r in tracks.items() if "Fever" in name)
    assert (fever["copies"], fever["doubtful"]) == ("2", "same audio, different names")   # by FLAC MD5
    basalt = next(r for name, r in tracks.items() if "Basalt" in name)
    assert basalt["playlist_count"] == "2"
    assert [name for name, r in tracks.items() if r["lossy_only"]] == ["07 - Ilo Vant - Low Tide.mp3"]


def test_exact_copy_with_another_name_is_found_by_hash(tmp_path, report):
    track = sample.make_wav(tmp_path / "a" / "Orbe - Hollow.wav", "Hollow", 1)
    sample.save(tmp_path / "b" / "download.wav", track.read_bytes())
    _, rows = report(tmp_path)
    assert [r["copies"] for r in rows["tracks"]] == ["2"]


def test_a_broken_file_with_a_good_copy_is_not_downloaded_again(tmp_path, report):
    sample.cut(sample.make_wav(tmp_path / "a" / "Orbe - Hollow.wav", "Hollow", 1), 0.2)
    sample.make_wav(tmp_path / "b" / "Orbe - Hollow.wav", "Hollow", 1)
    sample.save(tmp_path / "b" / "Kito - Empty.wav", b"")
    _, rows = report(tmp_path)
    assert sorted(r["status"] for r in rows["inventory"]) == ["BROKEN", "OK", "TRUNCATED"]
    assert [r["file"] for r in rows["to_redownload"]] == ["Kito - Empty.wav"]


def make_aiff(path: Path, seed) -> Path:
    audio = sample.noise(seed, sample.SECONDS)
    rate = bytes.fromhex("400dac44000000000000")          # 22,050 as an 80-bit float
    comm = struct.pack(">hIh", 1, len(audio) // 2, 16) + rate
    body = (b"AIFFCOMM" + struct.pack(">I", 18) + comm
            + b"SSND" + struct.pack(">I", len(audio) + 8) + bytes(8) + audio)
    return sample.save(path, b"FORM" + struct.pack(">I", len(body)) + body)


@pytest.mark.parametrize("a, b", [
    ("Album A/01 - Intro.wav", "Album B/01 - Intro.wav"),
    ("Album A/Track 01.wav", "Album B/Track 01.wav"),
    ("ru/02 - Лира - Снег 2.wav", "ru/03 - Ветер - Дом 2.wav"),
    ("Album A/1 - 01 - Intro.wav", "Album B/1 - 01 - Intro.wav"),
    ("Album A/CD1 - Track 01.wav", "Album B/CD1 - Track 01.wav"),
    ("Album A/A1 - Intro.wav", "Album B/A1 - Intro.wav"),
    ("Album A/01 - Unknown Artist - Track 01.wav", "Album B/01 - Unknown Artist - Track 01.wav"),
])
def test_different_songs_are_never_plain_extra_copies(tmp_path, report, a, b):
    sample.make_wav(tmp_path / a, "A", 1)
    sample.make_wav(tmp_path / b, "B", 2)
    _, rows = report(tmp_path)
    assert [r["action"] for r in rows["files"]] == ["KEEP", "KEEP"]


def test_a_generic_name_needs_the_same_tags(tmp_path, report):
    """The same "01 - Intro.flac" twice: one pair shares artist and title, the third file does not."""
    for folder, artist, seed in (("a", "Orbe", 1), ("b", "Orbe", 2), ("c", "Kael", 3)):
        sample.make_flac(tmp_path / folder / "01 - Intro.flac", artist, "Intro", seed)
    _, rows = report(tmp_path)
    assert sorted(r["copies"] for r in rows["tracks"]) == ["1", "2"]


@pytest.mark.parametrize("name, first, second", [
    ("Disc 1 - Intro.flac", ("Orbe", "Intro"), ("Kael", "Intro")),
    ("01 - Intro - Live.flac", ("Orbe", "Intro"), ("Kael", "Intro")),
    ("Track 01.flac", ("Unknown Artist", "Track 01"), ("Unknown Artist", "Track 01")),
    ("01 - Side.flac", ("Orbe", ""), ("Orbe", "")),
])
def test_tags_keep_different_songs_apart(tmp_path, report, name, first, second):
    sample.make_flac(tmp_path / "a" / name, *first, 1)
    sample.make_flac(tmp_path / "b" / name, *second, 2)
    _, rows = report(tmp_path)
    assert [r["action"] for r in rows["files"]] == ["KEEP", "KEEP"]


@pytest.mark.parametrize("tag", ["Orbe", "Orbe, Sable Records", "Various Artists"])
def test_a_copy_without_tags_is_still_found(tmp_path, report, tag):
    sample.make_flac(tmp_path / "a" / "CD1 - 01 - Orbe - Hollow.flac", tag, "Hollow", 1)
    sample.make_wav(tmp_path / "b" / "007 - Orbe - Hollow.wav", "Hollow", 2)
    _, rows = report(tmp_path)
    assert sorted(r["action"] for r in rows["files"]) == ["EXTRA", "KEEP"]


def test_another_length_under_the_same_name_is_for_review(tmp_path, report):
    sample.make_wav(tmp_path / "a" / "Orbe - Hollow.wav", "Hollow", 1)
    sample.make_wav(tmp_path / "b" / "Orbe - Hollow.wav", "Hollow long", 2, seconds=50)
    text, rows = report(tmp_path)
    assert sorted(r["action"] for r in rows["files"]) == ["KEEP", "REVIEW"]
    assert [(r["extra_mb"], r["doubtful"]) for r in rows["tracks"]] == [("0.0", "different durations")]
    assert "Extra copies: 0" in text and "Doubtful, to review: 1" in text


def test_a_broken_intro_is_not_saved_by_another_intro(tmp_path, report):
    sample.make_wav(tmp_path / "a" / "01 - Intro.wav", "Intro A", 1)
    sample.save(tmp_path / "b" / "01 - Intro.wav", b"")
    _, rows = report(tmp_path)
    assert [r["playlist"] for r in rows["to_redownload"]] == ["b"]


def test_a_half_finished_aiff_is_truncated(tmp_path, report):
    sample.cut(make_aiff(tmp_path / "Orbe - Hollow.aiff", 1), 0.2)
    _, rows = report(tmp_path)
    assert [r["status"] for r in rows["inventory"]] == ["TRUNCATED"]


def test_aiff_is_lossless(tmp_path, report):
    make_aiff(tmp_path / "a" / "Orbe - Hollow.aiff", 1)
    sample.make_mp3(tmp_path / "b" / "Orbe - Hollow.mp3", "Hollow")
    _, rows = report(tmp_path)
    assert [(r["codec"], r["lossy_only"]) for r in rows["tracks"]] == [("aiff", "")]


def test_a_mistyped_folder_is_an_error(tmp_path, run):
    result = run("inventory.py", tmp_path / "Musci", ok=False)
    assert result.returncode != 0 and "Folder not found" in result.stderr
    assert not (tmp_path / "Musci").exists()


def test_duplicates_without_inventory_explains_itself(tmp_path, run):
    result = run("duplicates.py", tmp_path, ok=False)
    assert result.returncode != 0
    assert "Traceback" not in result.stderr and "inventory.py" in result.stderr


def test_lang_with_equals_sign(tmp_path, run):
    assert "Rotos: 0" in run("inventory.py", tmp_path, "--lang=es").stdout
