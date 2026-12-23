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
