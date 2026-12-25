"""make_header.py writes a valid SVG header: escaped text, pills kept inside the canvas."""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "github-presentation" / "scripts" / "make_header.py"
SVG = "{http://www.w3.org/2000/svg}"


def make(tmp_path, *args):
    out = tmp_path / "docs" / "assets" / "header.svg"
    out.parent.mkdir(parents=True)
    subprocess.run([sys.executable, str(SCRIPT), str(out), *args], check=True, capture_output=True)
    return ET.parse(out).getroot(), out


def test_title_subtitle_and_one_pill_per_item(tmp_path):
    root, _ = make(tmp_path, "Data Access", "Files and JDBC with Java 17", "Files,JDBC,Maven")
    assert root.get("viewBox") == "0 0 1280 400"
    assert root.find(f"{SVG}title").text == "Data Access"
    texts = [t.text for t in root.iter(f"{SVG}text")]
    assert "Files and JDBC with Java 17" in texts
    assert [t for t in texts if t in ("Files", "JDBC", "Maven")] == ["Files", "JDBC", "Maven"]


def test_special_characters_are_escaped(tmp_path):
    root, _ = make(tmp_path, "R&D <lab>", "A & B", "C&D")
    assert root.find(f"{SVG}title").text == "R&D <lab>"


def test_many_pills_are_scaled_inside_the_canvas(tmp_path):
    pills = ",".join(f"Long pill number {i}" for i in range(8))
    root, _ = make(tmp_path, "Title", "Subtitle", pills)
    for rect in root.iter(f"{SVG}rect"):
        if rect.get("rx") == "32":
            assert float(rect.get("x")) + float(rect.get("width")) <= 1216 + 1


def test_arrows_go_between_pills_only(tmp_path):
    _, out = make(tmp_path, "Flow", "Steps", "Plan,Build,Ship", "--arrows")
    assert len(re.findall("→", out.read_text(encoding="utf-8"))) == 2


def test_output_uses_unix_line_endings(tmp_path):
    _, out = make(tmp_path, "Title", "Subtitle", "One,Two")
    assert b"\r\n" not in out.read_bytes()


def test_missing_output_folder_is_created(tmp_path):
    out = tmp_path / "docs" / "assets" / "header.svg"
    subprocess.run([sys.executable, str(SCRIPT), str(out), "Title", "Subtitle", "A,B,C"], check=True, capture_output=True)
    assert ET.parse(out).getroot().get("viewBox") == "0 0 1280 400"


# Widths in em measured in Segoe UI (Black for titles and pills), the first font of
# the header. They are fixed here so that the test does not trust the script's own estimate.
@pytest.mark.parametrize("title, ems", [
    ("Digitalization of Productive Sectors and Services Handbook", 29.32),
    ("SERVICES AND PROCESSES PROGRAMMING", 21.44),
    ("MWMWMWMWMWMWMWMWMWMW", 20.4),
    ("データアクセス" * 4, 28),
])
def test_title_ends_before_the_dots(tmp_path, title, ems):
    root, _ = make(tmp_path, title, "Subtitle", "A,B")
    text = next(t for t in root.iter(f"{SVG}text") if t.text == title)
    letter_spacing = -2 * len(title)
    assert 64 + ems * float(text.get("font-size")) + letter_spacing <= 1154


def test_long_subtitle_ends_inside_the_canvas(tmp_path):
    subtitle = ("Exercises, notes and graded projects on processes, threads, sockets and secure services, "
                "written in Java and tested with JUnit and Maven")
    root, _ = make(tmp_path, "Title", subtitle, "A,B")
    text = next(t for t in root.iter(f"{SVG}text") if t.text == subtitle)
    assert 68 + 59.8 * float(text.get("font-size")) <= 1216


def test_ordinary_header_keeps_its_sizes(tmp_path):
    root, _ = make(tmp_path, "Data Access", "Files and JDBC with Java 17", "Files,JDBC,Maven")
    sizes = [t.get("font-size") for t in root.iter(f"{SVG}text")]
    assert sizes == ["92", "30", "30", "30", "30"]


def test_pill_is_wider_than_its_wide_letters(tmp_path):
    root, _ = make(tmp_path, "Title", "Subtitle", "WWWWWW,B")
    pill = next(r for r in root.iter(f"{SVG}rect") if r.get("rx") == "32")
    assert float(pill.get("width")) >= 6.32 * 30


def test_blank_pills_are_left_out(tmp_path):
    root, _ = make(tmp_path, "Title", "Subtitle", "A,B, ,")
    assert len([r for r in root.iter(f"{SVG}rect") if r.get("rx") == "32"]) == 2


@pytest.mark.parametrize("args", [["Title", "Subtitle"], ["Title", "Subtitle", " , "], []])
def test_wrong_arguments_show_the_usage(tmp_path, args):
    out = tmp_path / "header.svg"
    done = subprocess.run([sys.executable, str(SCRIPT), str(out), *args], capture_output=True, text=True)
    assert done.returncode == 2
    assert "usage:" in done.stderr and "Traceback" not in done.stderr
    assert not out.exists()


def test_dark_is_an_option_in_any_position(tmp_path):
    root, _ = make(tmp_path, "--dark", "Data Access", "Subtitle", "A,B")
    assert root.find(f"{SVG}title").text == "Data Access"
    assert root.find(f"{SVG}rect").get("fill") == "#0d1117"
