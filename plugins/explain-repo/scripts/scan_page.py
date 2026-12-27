"""Scan a finished explain-repo page for secrets and personal data before publishing.

Usage:
    python -I scan_page.py page.html [--allow TEXT ...] [--names NAME ...]

Exit codes:
    0  nothing found
    1  items to review by hand (emails, phones, ids, personal paths...)
    2  blocking items (keys, tokens, private keys...): remove them before publishing
    3  the scan did not run (wrong arguments, or a file missing or not in UTF-8)

Matches are printed masked, never in full.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

BLOCK = "BLOCK"
REVIEW = "REVIEW"

# (severity, label, pattern). Order matters only for readability of the report.
RULES: list[tuple[str, str, re.Pattern[str]]] = [
    (BLOCK, "Google API key", re.compile(r"AIza[0-9A-Za-z_\-]{35}")),
    (BLOCK, "OpenAI/Anthropic key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}")),
    (BLOCK, "GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})")),
    (BLOCK, "Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    (BLOCK, "AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    (BLOCK, "Telegram bot token", re.compile(r"(?<!\d)\d{8,10}:[A-Za-z0-9_\-]{35}(?![A-Za-z0-9_\-])")),
    (BLOCK, "Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (BLOCK, "JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    (BLOCK, "IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){4,7}\b")),
    (BLOCK, "Hard-coded secret", re.compile(
        r"(?i)(?<![a-z0-9])(?:\w*_)?(?:(?:access|refresh|auth|client|bot)?(?:password|passwd|pwd|secret|token|api[_\-]?key)"
        r"|contrase[ñn]a)\b[\"']?\s*[:=]\s*[\"']([^\"'\s<]{6,})[\"']")),
    # "clave" also names a dictionary key, so only a value with a digit blocks.
    (BLOCK, "Hard-coded secret", re.compile(r"(?i)\bclave[\"']?\s*[:=]\s*[\"'](?=[^\"'\s<]*\d)([^\"'\s<]{6,})[\"']")),
    (BLOCK, "Secret in .env style", re.compile(
        r"\b[A-Z0-9_]*(?:PASSWORD|PASSWD|SECRET|TOKEN|API_KEY|APIKEY|CONTRASE[ÑN]A)[A-Z0-9_]*\s*=\s*([^\s\"'<,;]{6,})")),
    # Unquoted lowercase `password=value`: often a real secret, sometimes code (`password = form.data`).
    (REVIEW, "Possible secret", re.compile(
        r"(?<![A-Za-z0-9])(?:[a-z0-9]+_)?(?:password|passwd|pwd|secret|token|api_?key)\s*=\s*([^\s\"'<,;()]{6,})(?=[\s\"'<,;)]|$)")),
    (REVIEW, "Email", re.compile(r"\b[\w.%+\-]+@[\w.\-]+\.[^\W\d_]{2,}\b")),
    (REVIEW, "Phone number", re.compile(
        r"(?<![\w.])(?:\+\d{1,3}[\s\-]?)?[6789]\d{2}"
        r"(?:[\s.\-]?\d{3}[\s.\-]?\d{3}|(?P<gap>[\s.\-])\d{2}(?P=gap)\d{2}(?P=gap)\d{2}(?!(?P=gap)\d))(?!\w|\.\d)")),
    (REVIEW, "DNI/NIE", re.compile(r"(?i)\b(?:[XYZ]?\d{7,8}|\d{1,2}\.\d{3}\.\d{3})-?[A-HJ-NP-TV-Z]\b")),
    (REVIEW, "Long numeric id", re.compile(r"(?<![\w.#\-])-?\d{8,}(?![\w\-]|\.\d)")),
    (REVIEW, "Personal path", re.compile(r"(?i)(?:[A-Z]:\\{1,2}Users\\{1,2}|/home/|/Users/)(?!public\b|default\b)[\w.\-]+")),
    (REVIEW, "Private IP address", re.compile(
        r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b")),
]

# Values that are clearly placeholders, never real secrets.
# After "test", "fake"... only whole words may follow: "test_token_1" is a placeholder, "testaB3dE5" may be real.
PLACEHOLDER = re.compile(
    r"(?i)^(?:x+|\*+|\.+|<.*>|your[_\-].*|changeme|placeholder|string|password|contrase[ñn]a"
    r"|(?:example|dummy|test|fake)(?:[_\-]?(?:password|token|secret|key|user|value)|[_\-](?-i:[a-z]+|[A-Z]+))*[_\-]?\d{0,3})$")
CODE_VALUE = re.compile(r"^[A-Za-z_]+(?:\.[A-Za-z_]+)*[(\[]$")  # TOKEN = os.getenv("...")
# Tags that style part of a word: a secret coloured as code is split by them.
INLINE_TAG = re.compile(r"(?i)</?(?:a|abbr|b|code|em|font|i|kbd|mark|s|samp|small|span|strong|u|var|wbr)(?:\s[^<>]*)?/?>")
TAG = re.compile(r"<[^<>]*>")
SVG_NUMBERS = re.compile(r"(?i)\s(?:d|points|viewBox)=([\"'])[-+\d\s.,MLHVCSQTAZE]*\1")  # coordinates look like phones
DATE_LIKE = re.compile(r"^(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])")  # 20261119, 20261119103000
NAME_PARTICLES = {"del", "las", "los", "san", "van", "von", "der", "den", "dos", "das"}
SAFE_EMAIL = re.compile(r"[@.](?:example\.com|example\.org|users\.noreply\.github\.com)$", re.I)


@dataclass
class Finding:
    severity: str
    label: str
    line: int
    preview: str


def mask(value: str, severity: str) -> str:
    """Show only enough to locate the match. A blocking secret shows no characters at all."""
    if severity == BLOCK or len(value) <= 3:
        return f"({len(value)} chars)"
    return f"{value[:3]}... ({len(value)} chars)"


def is_false_positive(label: str, match: re.Match[str]) -> bool:
    value = match.group(0)
    if label in ("Hard-coded secret", "Secret in .env style", "Possible secret"):
        return bool(PLACEHOLDER.match(match.group(1)) or CODE_VALUE.match(match.group(1)))
    if label == "Long numeric id":
        return bool(DATE_LIKE.match(value))
    if label == "Email":
        return bool(SAFE_EMAIL.search(value))
    return False


def fold(text: str) -> str:
    """Drop accents and keep the case: 'Iván' and its decomposed form both give 'Ivan'."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))


def name_pattern(names: list[str]) -> tuple[re.Pattern[str] | None, set[str]]:
    """Match each full name, however its words are joined, and each of its words alone (also returned)."""
    full: set[str] = set()
    single: set[str] = set()
    for name in names:
        words = re.findall(r"[^\W\d_]+", fold(name).lower())
        if len(words) > 1:
            full.add(r"(?:<[^<>]*>|<(?![^<>]*>)|[^\w<]|_)*".join(words))
            single.update(w for w in words if len(w) > 2 and w not in NAME_PARTICLES)
        else:
            single.update(words)
    if not full | single:
        return None, single
    options = "|".join(sorted(full, key=len, reverse=True) + sorted(single))
    return re.compile(rf"(?<![^\W\d_])(?:{options})(?![^\W\d_])", re.I), single


def scan(text: str, allowed: list[str], names: list[str] | None = None) -> list[Finding]:
    findings: list[Finding] = []
    people, words = name_pattern(names or [])
    text = SVG_NUMBERS.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    for number, raw_line in enumerate(text.splitlines(), start=1):
        line = html.unescape(raw_line)  # catch secrets written as HTML entities too
        plain = fold(line)
        # An allowed phrase longer than the name ("Antonio Vega", the author) exempts only itself.
        exempt = [m.span() for a in allowed if a.strip() for m in re.finditer(re.escape(fold(a)), plain, re.I)]
        for match in people.finditer(plain) if people else ():
            start, end = match.span()
            if any(s <= start and end <= e and e - s > end - start for s, e in exempt):
                continue
            # A lowercase single word can be ordinary text ("una pantalla clara"): a person decides.
            severity = REVIEW if match.group(0) in words else BLOCK
            findings.append(Finding(severity, "Person name", number, f"({len(match.group(0))} chars)"))
        # Second pass without tags, for secrets only: joined cells would turn numbers into phones.
        untagged = html.unescape(TAG.sub(" ", INLINE_TAG.sub("", raw_line)))
        found: list[tuple[str, str, str]] = []  # one secret is reported once
        for part, secrets_only in ((line, False), (untagged, True)):
            taken: list[tuple[int, int]] = []
            for severity, label, pattern in RULES:
                if secrets_only and severity == REVIEW and label != "Possible secret":
                    continue
                for match in pattern.finditer(part):
                    value = match.group(0)
                    start, end = match.span()
                    if any(start < e and s < end for s, e in taken):
                        continue
                    # A secret's own value may be allowed without its "KEY=" part.
                    reviewed = {value, match.group(1)} if "secret" in label.lower() else {value}
                    if any(v in a for v in reviewed for a in allowed) or is_false_positive(label, match):
                        continue
                    taken.append((start, end))
                    if secrets_only and any(severity in (level, REVIEW) and (value in v or label == other and v in value)
                                            for level, other, v in found):
                        continue
                    found.append((severity, label, value))
                    # Any preview could show part of a listed name.
                    findings.append(Finding(severity, label, number, mask(value, BLOCK if people else severity)))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan an HTML page for secrets and personal data.")
    parser.add_argument("page", type=Path, help="the HTML file to publish")
    parser.add_argument("--allow", action="append", default=[], metavar="TEXT",
                        help="a reviewed string that may stay on the page (repeatable)")
    parser.add_argument("--names", action="append", default=[], metavar="NAME",
                        help="a real person who must not appear; repeatable, or several separated by commas")
    # argparse exits 2 ("blocking") and repeats the arguments, which may be a person's name.
    parser.error = lambda message: parser.exit(
        3, "Usage: scan_page.py page.html [--allow TEXT ...] [--names NAME ...]; quote each value that has spaces\n")
    args = parser.parse_args(argv)
    names = [n for value in args.names for n in value.split(",")]
    # A Windows console may not encode every character of a masked preview; never crash on it.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    try:
        text = args.page.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Cannot read the page: {error.strerror}", file=sys.stderr)
        return 3
    except UnicodeError:
        print("Cannot read the page: it is not UTF-8", file=sys.stderr)
        return 3

    findings = scan(text, args.allow, names)
    if not name_pattern(names)[0]:
        print("Note: no --names given, so people's names were not checked.")
    if not findings:
        print("OK: no secrets or personal data patterns found.")
        return 0

    for f in sorted(findings, key=lambda f: (f.severity != BLOCK, f.line)):
        print(f"{f.severity:6} line {f.line:>5}  {f.label:22} {f.preview}")
    blocking = sum(f.severity == BLOCK for f in findings)
    print(f"\n{blocking} blocking, {len(findings) - blocking} to review.")
    if blocking:
        print("Remove blocking items from the page (do not mask them) and run again.")
        return 2
    print("Review each item by hand; pass --allow for the ones that may stay.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
