"""make_header.py writes a valid SVG header: escaped text, pills kept inside the canvas."""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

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
