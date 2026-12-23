"""Every SKILL.md in the repo keeps the three sections forge-skill requires.

An overview under the title, '## When to use' and '## Verification' (see
forge-skill/references/writing.md). Skills written before the rule are listed in
PENDING; one leaves the list when it is brought up to date, and the test fails if
a listed skill already complies, so the list cannot go stale.
"""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]

# Skills older than the rule (2026-11-23). Remove one when it gets the sections.
PENDING = {
    "music-library-organizer/skills/music-library-organizer",
    "job-applications/skills/analyze-job-offer",
    "job-applications/skills/prepare-application",
    "job-applications/skills/tailor-cv-and-cover-letter",
    "organize-files/skills/classify-downloads",
    "organize-files/skills/normalize-names",
    "phased-development/skills/phase-test-plan",
    "phased-development/skills/prepare-phase",
    "styled-docs/skills/styled-docs",
}


def skill_files():
    files = []
    for path in sorted(REPO.rglob("SKILL.md")):
        rel = path.relative_to(REPO).as_posix()
        if rel.startswith((".git/", "ideas/")) or "/templates/" in rel:
            continue
        files.append(path)
    return files


def missing_sections(text: str) -> list[str]:
    """Names of the required sections a SKILL.md lacks."""
    body = re.sub(r"\A---\n.*?\n---\n", "", text.replace("\r\n", "\n"), flags=re.S)
    missing = []
    overview = re.search(r"^# [^\n]+\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    if not overview or not overview.group(1).strip():
        missing.append("overview")
    for name in ("When to use", "Verification"):
        if not re.search(rf"^## {name}\b", body, re.M | re.I):
            missing.append(name)
    return missing


def skill_id(path: Path) -> str:
    return path.parent.relative_to(REPO).as_posix()


@pytest.mark.parametrize("path", skill_files(), ids=skill_id)
def test_required_sections(path):
    missing = missing_sections(path.read_text(encoding="utf-8"))
    if skill_id(path) in PENDING:
        assert missing, f"{skill_id(path)} now has the sections: remove it from PENDING"
    else:
        assert not missing, f"{skill_id(path)} lacks: {', '.join(missing)}"


def test_pending_list_points_to_real_skills():
    real = {skill_id(p) for p in skill_files()}
    assert PENDING <= real, f"not found: {sorted(PENDING - real)}"


@pytest.mark.parametrize("text, missing", [
    ("---\nname: x\n---\n# X\n\nWhat it is.\n\n## When to use\n\n- a\n\n## Verification\n\n- [ ] b\n", []),
    ("# X\n## When to use\n## Verification\n", ["overview"]),
    ("# X\n\nIntro.\n\n## Process\n", ["When to use", "Verification"]),
])
def test_missing_sections(text, missing):
    assert missing_sections(text) == missing


EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿⭐️]")


def emoji_headings(text: str) -> list[str]:
    """Headings that carry an emoji (forge-skill/references/writing.md, Style)."""
    return [line for line in text.splitlines() if line.startswith("#") and EMOJI.search(line)]


@pytest.mark.parametrize("path", skill_files() + [
    REPO / "skill-lifecycle/skills/forge-skill/templates/SKILL.template.md"], ids=skill_id)
def test_no_emoji_in_headings(path):
    found = emoji_headings(path.read_text(encoding="utf-8"))
    assert not found, f"{skill_id(path)}: emoji in headings: {found}"


@pytest.mark.parametrize("text, found", [
    ("# Title\n## RED: without it 🔴\nBody ✅ stays allowed.\n", ["## RED: without it 🔴"]),
    ("# Title\n## Checks\n- mark it 🟡 in the roadmap\n", []),
])
def test_emoji_headings(text, found):
    assert emoji_headings(text) == found
