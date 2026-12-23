"""Scan a finished explain-repo page for secrets and personal data before publishing.

Usage:
    python -I scan_page.py page.html [--allow TEXT ...]

Exit codes:
    0  nothing found
    1  items to review by hand (emails, phones, ids, personal paths...)
    2  blocking items (keys, tokens, private keys...): remove them before publishing
    3  usage error (file missing or unreadable)

Matches are printed masked, never in full.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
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
    (BLOCK, "Telegram bot token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_\-]{35}\b")),
    (BLOCK, "Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (BLOCK, "JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    (BLOCK, "IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){4,7}\b")),
    (BLOCK, "Hard-coded secret", re.compile(
        r"(?i)(?<![a-z0-9])(?:\w*_)?(?:password|passwd|pwd|secret|token|api[_\-]?key)\b\s*[:=]\s*[\"']([^\"'\s<]{6,})[\"']")),
    (BLOCK, "Secret in .env style", re.compile(
        r"\b[A-Z0-9_]*(?:PASSWORD|PASSWD|SECRET|TOKEN|API_KEY|APIKEY)[A-Z0-9_]*\s*=\s*([^\s\"'<,;]{6,})")),
    # Unquoted lowercase `password=value`: often a real secret, sometimes code (`password = form.data`).
    (REVIEW, "Possible secret", re.compile(
        r"(?<![A-Za-z0-9])(?:[a-z0-9]+_)?(?:password|passwd|pwd|secret|token|api_?key)\s*=\s*([^\s\"'<,;()]{6,})(?=[\s\"'<,;)]|$)")),
    (REVIEW, "Email", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
    (REVIEW, "Phone number", re.compile(r"(?<![\w.])(?:\+\d{1,3}[\s\-]?)?[6789]\d{2}[\s\-]?\d{3}[\s\-]?\d{3}(?![\w.])")),
    (REVIEW, "DNI/NIE", re.compile(r"\b[XYZ]?\d{7,8}[A-HJ-NP-TV-Z]\b")),
    (REVIEW, "Long numeric id", re.compile(r"(?<![\w.#\-])\d{8,}(?![\w.\-])")),
    (REVIEW, "Personal path", re.compile(r"(?i)(?:[A-Z]:\\Users\\|/home/|/Users/)(?!public\b|default\b)[A-Za-z0-9._\-]+")),
    (REVIEW, "Private IP address", re.compile(
        r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b")),
]

# Values that are clearly placeholders, never real secrets.
PLACEHOLDER = re.compile(r"(?i)^(?:x+|\*+|\.+|<.*>|your[_\-].*|changeme|example.*|dummy.*|test.*|fake.*|placeholder)$")
DATE_LIKE = re.compile(r"^(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])")  # 20261119, 20261119103000
SAFE_EMAIL_DOMAINS =("example.com", "example.org", "users.noreply.github.com")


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
        return bool(PLACEHOLDER.match(match.group(1)))
    if label == "Long numeric id":
        return bool(DATE_LIKE.match(value))
    if label == "Email":
        return value.lower().endswith(SAFE_EMAIL_DOMAINS)
    return False


def scan(text: str, allowed: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    for number, raw_line in enumerate(text.splitlines(), start=1):
        line = html.unescape(raw_line)  # catch secrets written as HTML entities too
        taken: list[tuple[int, int]] = []  # spans already reported, so one secret is reported once
        for severity, label, pattern in RULES:
            for match in pattern.finditer(line):
                value = match.group(0)
                start, end = match.span()
                if any(start < e and s < end for s, e in taken):
                    continue
                if any(a in value or value in a for a in allowed) or is_false_positive(label, match):
                    continue
                taken.append((start, end))
                findings.append(Finding(severity, label, number, mask(value, severity)))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan an HTML page for secrets and personal data.")
    parser.add_argument("page", type=Path, help="the HTML file to publish")
    parser.add_argument("--allow", action="append", default=[], metavar="TEXT",
                        help="a reviewed string that may stay on the page (repeatable)")
    args = parser.parse_args(argv)
    # A Windows console may not encode every character of a masked preview; never crash on it.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    try:
        text = args.page.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Cannot read {args.page}: {error}", file=sys.stderr)
        return 3

    findings = scan(text, args.allow)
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
