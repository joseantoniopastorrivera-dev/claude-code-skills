"""The evals every skill in the repository needs, and the form they must have.

Each skill has scenarios, at least 16 trigger queries, a held-out set of at least 10 that
never repeats them, and at least three execution cases. Skills written before the
rule are listed in PENDING; the test fails if a listed skill already complies, so
the list cannot go stale.
"""
import json
import re
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1]
REPO = PLUGIN.parent                # the plugins/ folder
SKILLS = sorted(d.name for d in (PLUGIN / "skills").iterdir() if (d / "SKILL.md").exists())
ALL_SKILLS = sorted(p for p in REPO.glob("*/skills/**/SKILL.md") if "evals" not in p.parts)

# Skills older than the rule (2026-12-23), one per line. Remove a skill when it complies.
PENDING = {
    "job-applications/analyze-job-offer",
    "job-applications/prepare-application",
    "job-applications/tailor-cv-and-cover-letter",
    "music-library-organizer/music-library-organizer",
    "organize-files/normalize-names",
    "phased-development/phase-test-plan",
    "phased-development/prepare-phase",
    "styled-docs/styled-docs",
}


def skill_id(path: Path) -> str:
    """'<plugin>/<skill>' of a SKILL.md."""
    return f"{path.relative_to(REPO).parts[0]}/{path.parent.name}"


def queries(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def balanced(found: list[dict]) -> bool:
    """About half of the queries should trigger; the other half are near-misses."""
    return bool(found) and 0.4 <= sum(q["should_trigger"] for q in found) / len(found) <= 0.6


def missing_evals(evals: Path, plugin: str, skill: str) -> list[str]:
    """What a skill lacks in its plugin's evals/ folder; empty when it complies."""
    missing = []
    # A plugin with several skills may keep one scenarios file, which names each skill.
    texts = [f.read_text(encoding="utf-8") for f in
             (evals / f"{skill}-scenarios.md", evals / f"{plugin}-scenarios.md") if f.is_file()]
    if not any(skill in t and re.search(r"^## S-\d", t, re.M) for t in texts):
        missing.append("scenarios")
    tuning = queries(evals / f"{skill}-triggers.json")
    if not (len(tuning) >= 16 and balanced(tuning)):
        missing.append("16 or more trigger queries, half of them near-misses")
    held = queries(evals / f"{skill}-triggers-holdout.json")
    asked = [q["query"].casefold() for q in held]
    if not (len(held) >= 10 and balanced(held)):
        missing.append("a held-out set of 10 or more queries, half of them near-misses")
    elif len(asked) != len(set(asked)) or {q["query"].casefold() for q in tuning} & set(asked):
        missing.append("a held-out set that never repeats a query")
    cases = [f.parent for f in (evals / skill).glob("*/prompt.md")]
    if len([c for c in cases if list((c / "graders").glob("*.md"))]) < 3:
        missing.append("3 execution cases with graders")
    return missing


@pytest.mark.parametrize("path", ALL_SKILLS, ids=skill_id)
def test_every_skill_has_its_evals(path):
    plugin = path.relative_to(REPO).parts[0]
    missing = missing_evals(REPO / plugin / "evals", plugin, path.parent.name)
    if skill_id(path) in PENDING:
        assert missing, f"{skill_id(path)} now has its evals: remove it from PENDING"
    else:
        assert not missing, f"{skill_id(path)} lacks: {'; '.join(missing)}"


def test_pending_list_points_to_real_skills():
    real = {skill_id(p) for p in ALL_SKILLS}
    assert PENDING <= real, f"not found: {sorted(PENDING - real)}"


def complete_evals(evals: Path) -> None:
    """Write the smallest set of evals that complies, for a skill called 'demo'."""
    def write(name, count, word):
        (evals / name).write_text(json.dumps(
            [{"query": f"{word} {i}", "should_trigger": i % 2 == 0} for i in range(count)]),
            encoding="utf-8")
    (evals / "demo-scenarios.md").write_text("# demo\n\n## S-01 X\n\n> Y\n", encoding="utf-8")
    write("demo-triggers.json", 16, "tuning")
    write("demo-triggers-holdout.json", 10, "held")
    for case in ("a", "b", "c"):
        (evals / "demo" / case / "graders").mkdir(parents=True)
        (evals / "demo" / case / "prompt.md").write_text("x", encoding="utf-8")
        (evals / "demo" / case / "graders" / "g.md").write_text("x", encoding="utf-8")


def test_a_complete_set_lacks_nothing(tmp_path):
    complete_evals(tmp_path)
    assert missing_evals(tmp_path, "kit", "demo") == []


@pytest.mark.parametrize("break_it, lacks", [
    (lambda e: (e / "demo-scenarios.md").unlink(), "scenarios"),
    (lambda e: (e / "demo-triggers.json").write_text("[]"), "16 or more trigger"),
    (lambda e: (e / "demo-triggers-holdout.json").unlink(), "10 or more"),
    (lambda e: (e / "demo-triggers-holdout.json").write_text(
        (e / "demo-triggers.json").read_text()), "never repeats"),
    (lambda e: (e / "demo" / "c" / "graders" / "g.md").unlink(), "3 execution cases"),
], ids=["scenarios", "triggers", "held-out", "repeated", "cases"])
def test_each_missing_piece_is_reported(tmp_path, break_it, lacks):
    complete_evals(tmp_path)
    break_it(tmp_path)
    missing, = missing_evals(tmp_path, "kit", "demo")
    assert lacks in missing


GRADERS = sorted(REPO.glob("*/evals/*/*/graders/*.md"))


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: f"{g.parents[2].name}/{g.parents[1].name}/{g.stem}")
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
    scenarios = (PLUGIN / "evals" / f"{skill}-scenarios.md").read_text(encoding="utf-8")
    named = {m.strip() for m in re.findall(r"^Red flag:\s*(.+)$", scenarios, re.M)}
    assert not set(flags) - named, f"red flags with no scenario: {sorted(set(flags) - named)}"
    assert not named - set(flags), f"'Red flag:' lines that match no red flag: {sorted(named - set(flags))}"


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
