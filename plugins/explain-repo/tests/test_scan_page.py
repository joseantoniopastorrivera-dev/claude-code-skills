"""Tests for scripts/scan_page.py.

Fake secrets are built at run time (pieces joined together), so this file never holds
a string that looks like a real key and push protection on GitHub never flags it.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scan_page  # noqa: E402

ALNUM = "aB3dE5gH7jK9mN1pQ2rS4tU6vW8xY0zC"


def fake(prefix: str, length: int) -> str:
    return prefix + (ALNUM * 3)[:length]


def labels(text: str, allowed: list[str] | None = None) -> set[str]:
    return {f.label for f in scan_page.scan(text, allowed or [])}


@pytest.mark.parametrize("text, label", [
    (fake("AIza", 35), "Google API key"),
    ("1234567890:" + fake("", 35), "Telegram bot token"),
    ("-----BEGIN RSA " + "PRIVATE KEY-----", "Private key"),
    ('token = "' + fake("", 20) + '"', "Hard-coded secret"),
    ('db_pass' + 'word: "' + fake("", 10) + '"', "Hard-coded secret"),
    ("pass" + "word=" + fake("", 10), "Possible secret"),
    ("TELEGRAM_BOT_" + "TOKEN=" + fake("", 12), "Secret in .env style"),
    ("pepe.lopez@gmail.com", "Email"),
    ("+34 612 345 678", "Phone number"),
    ("user id 12345678", "Long numeric id"),
    ("C:\\Users\\Pepe\\Desktop", "Personal path"),
    ("192.168.1.20", "Private IP address"),
])
def test_detects(text, label):
    assert label in labels(text)


@pytest.mark.parametrize("text", [
    'api_key = "your_key_here"',
    "GEMINI_API_KEY=your_key_here",
    "cp .env.example .env  # TELEGRAM_BOT_TOKEN, GEMINI_API_KEY",
    "dev@example.com",
    "fecha 20261119 y 20261119103000",
    "version 1794084262-361e",
    "24 tests, Python 3.13, 70-180 mg/dL",
    "token = os.getenv('TELEGRAM_BOT_TOKEN')",
    "Password: provided by the admin",
])
def test_ignores_placeholders_and_ordinary_text(text):
    assert labels(text) == set()


def test_one_secret_is_reported_once():
    findings = scan_page.scan("1234567890:" + fake("", 35), [])
    assert [f.label for f in findings] == ["Telegram bot token"]


def test_blocking_preview_shows_no_characters():
    secret = fake("AIza", 35)
    (finding,) = scan_page.scan(secret, [])
    assert finding.preview == f"({len(secret)} chars)"


def test_allow_list_skips_reviewed_text():
    assert labels("pepe.lopez@gmail.com", ["pepe.lopez@gmail.com"]) == set()


@pytest.mark.parametrize("content, code", [
    ("<p>clean</p>", 0),
    ("<p>mail pepe.lopez@gmail.com</p>", 1),
    ("<p>" + fake("AIza", 35) + "</p>", 2),
])
def test_exit_codes(tmp_path, content, code):
    page = tmp_path / "page.html"
    page.write_text(content, encoding="utf-8")
    assert scan_page.main([str(page)]) == code


def test_missing_file_is_a_usage_error(tmp_path):
    assert scan_page.main([str(tmp_path / "missing.html")]) == 3


SECRET = fake("", 12)
BOT = "7342918805:" + fake("", 35)


@pytest.mark.parametrize("text", [
    "https://api.telegram.org/bot" + BOT + "/getMe",
    '<span class="k">API_TOKEN</span>=<span class="s">' + SECRET + "</span>",
    "<span>7342918805</span>:<span>" + fake("", 35) + "</span>",
    "<span>AIza</span>" + fake("", 35),
    '<i>pass</i>word = <b>"' + SECRET + '"</b>',
    '"pass' + 'word": "' + SECRET + '"',
    "&quot;pass" + "word&quot;: &quot;" + SECRET + "&quot;",
    'contraseña = "' + SECRET + '"',
    "CONTRASEÑA=" + SECRET,
    'clave: "' + SECRET + '"',
    'accessTo' + 'ken: "' + SECRET + '"',
    'pass' + 'word = "test' + SECRET + '"',
    "API_" + "TOKEN=example" + SECRET,
    "API_" + "TOKEN=fake" + SECRET,
    'pass' + 'word = "dummy' + SECRET + '"',
])
def test_a_secret_blocks_however_it_is_written(text):
    assert "BLOCK" in {f.severity for f in scan_page.scan(text, [])}


@pytest.mark.parametrize("text, label", [
    ("ana@notexample.com", "Email"),
    ("lucía@correo.es", "Email"),
    ("612 34 56 78", "Phone number"),
    ("612.345.678", "Phone number"),
    ("Llama al 612345678.", "Phone number"),
    ("12345678z", "DNI/NIE"),
    ("12345678-Z", "DNI/NIE"),
    ("12.345.678-Z", "DNI/NIE"),
    ("x1234567l", "DNI/NIE"),
    ("chat_id=-1001234567890", "Long numeric id"),
    ("The id is 12345678.", "Long numeric id"),
    ("C:\\Users\\Álvaro\\x", "Personal path"),
    ("C:\\\\Users\\\\pepe\\\\x", "Personal path"),
])
def test_detects_personal_data_in_other_formats(text, label):
    assert label in labels(text)


@pytest.mark.parametrize("text", [
    'TOKEN = os.getenv("BOT_TOKEN")',
    '<span>TOKEN</span> = <span>os</span>.<span>getenv</span>(<span>"BOT_TOKEN"</span>)',
    'pass' + 'word = "test"',
    'pass' + 'word = "test_password_123"',
    "API_" + "TOKEN=fake-token",
    '{"username": "string", "pass' + 'word": "string"}',
    '{"pass' + 'word": "Contraseña"}',
    "La clave: probar antes de publicar. La contraseña: la pone cada usuario.",
    "dev@mail.example.com",
    '<path d="M612 34 56 78 L712,345,678"/>',
    '<polyline points="0,0 612 34\n 712 34 56 78"/>',
    "<tr><td>612</td><td>345</td><td>678</td></tr>",
    "<td>12345</td><td>67890</td>",
    "<span>612345</span><span>678</span>",
    "series 612 34 56 78 90 12",
    "commit 4f2a1c9, 1,250 lines, 3.13.2",
])
def test_ordinary_pages_stay_clean(text):
    assert labels(text) == set()


def test_a_secret_inside_a_tag_pair_is_reported_once():
    assert len(scan_page.scan("<code>" + BOT + "</code>", [])) == 1


@pytest.mark.parametrize("allowed", ["A", "", " ", "AIza"])
def test_allowing_a_fragment_hides_nothing(allowed):
    assert "Google API key" in labels(fake("AIza", 35), [allowed])


def test_allowing_a_reviewed_value_covers_its_assignment():
    assert labels("API_" + "TOKEN=" + SECRET, [SECRET]) == set()


def test_a_page_that_is_not_utf8_is_a_usage_error(tmp_path):
    page = tmp_path / "page.html"
    page.write_bytes("<p>año</p>".encode("latin-1"))
    assert scan_page.main([str(page)]) == 3


@pytest.mark.parametrize("args", [[], ["page.html", "Clara", "Montes"]])
def test_a_wrong_command_line_exits_3_and_never_prints_a_name(capsys, args):
    try:
        code = scan_page.main(args)
    except SystemExit as stop:
        code = stop.code
    assert code == 3
    captured = capsys.readouterr()
    assert not {"clara", "montes"} & set((captured.out + captured.err).lower().replace(":", " ").split())
