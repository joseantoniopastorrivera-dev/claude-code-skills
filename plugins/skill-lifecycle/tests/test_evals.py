"""The eval sets every skill in this plugin needs: a tuning set of trigger queries,
a held-out set that never overlaps it, and at least three execution cases."""
import json
import re
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1]
EVALS = PLUGIN / "evals"
SKILLS = sorted(d.name for d in (PLUGIN / "skills").iterdir() if (d / "SKILL.md").exists())


def queries(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("skill", SKILLS)
def test_held_out_triggers_exist_and_are_balanced(skill):
    held = queries(EVALS / f"{skill}-triggers-holdout.json")
    should = [q for q in held if q["should_trigger"]]
    assert len(held) >= 10, "a held-out set needs at least 10 queries"
    assert 0.4 <= len(should) / len(held) <= 0.6, "about half should trigger, half near-misses"


@pytest.mark.parametrize("skill", SKILLS)
def test_held_out_triggers_never_repeat_the_tuning_set(skill):
    tuning = {q["query"].casefold() for q in queries(EVALS / f"{skill}-triggers.json")}
    held = [q["query"].casefold() for q in queries(EVALS / f"{skill}-triggers-holdout.json")]
    assert not tuning & set(held), "a held-out query must never be used to tune the description"
    assert len(held) == len(set(held)), "duplicate held-out query"


@pytest.mark.parametrize("skill", SKILLS)
def test_every_skill_has_three_execution_cases(skill):
    cases = [d for d in (EVALS / skill).iterdir() if (d / "prompt.md").exists()]
    assert len(cases) >= 3, f"{skill} has {len(cases)} execution case(s), needs 3"
    for case in cases:
        assert list((case / "graders").glob("*.md")), f"{case.name} has no graders"

GRADERS = sorted(EVALS.glob("*/*/graders/*.md"))


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: f"{g.parents[1].name}/{g.stem}")
def test_regex_graders_use_flags_not_inline_modifiers(grader):
    """claude plugin eval compiles patterns as JavaScript, which rejects (?i) and the like."""
    text = grader.read_text(encoding="utf-8")
    assert "pattern: '(?" not in text and 'pattern: "(?' not in text, (
        "inline modifier in a regex grader: drop it and add a `flags: i` line")


def red_flags(skill: str) -> list[str]:
    """The bullets of a SKILL.md's '## Red flags' section."""
    text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    section = re.search(r"^## Red flags.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not section:
        return []
    return [ln[2:].strip() for ln in section.group(1).splitlines() if ln.startswith("- ")]


@pytest.mark.parametrize("skill", SKILLS)
def test_every_red_flag_has_a_scenario(skill):
    flags = red_flags(skill)
    if not flags:
        pytest.skip(f"{skill} has no red flags section")
    scenarios = (EVALS / f"{skill}-scenarios.md").read_text(encoding="utf-8")
    named = {m.strip() for m in re.findall(r"^Red flag:\s*(.+)$", scenarios, re.M)}
    assert not set(flags) - named, f"red flags with no scenario: {sorted(set(flags) - named)}"
    assert not named - set(flags), f"'Red flag:' lines that match no red flag: {sorted(named - set(flags))}"


REPO = PLUGIN.parent
ALL_SKILLS = sorted(p for p in REPO.glob("*/skills/**/SKILL.md") if "evals" not in p.parts)


def description(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^description:\s*(.+?)(?=^\w[\w-]*:|^---)", text, re.M | re.S)
    return " ".join(match.group(1).split()).strip("'\"") if match else ""


def literal_phrases(text: str) -> set[str]:
    """Quoted user phrases in a description, the strongest trigger words it has."""
    return {q.casefold() for q in re.findall(r'"([^"]{6,})"', text)}


def test_no_two_skills_claim_the_same_literal_phrase():
    """Free collision check: a quoted user phrase belongs to one skill only."""
    owners: dict[str, set[str]] = {}
    for path in ALL_SKILLS:
        for phrase in literal_phrases(description(path)):
            owners.setdefault(phrase, set()).add(path.parent.name)
    shared = {p: sorted(o) for p, o in owners.items() if len(o) > 1}
    assert not shared, f"phrases quoted by more than one skill: {shared}"
