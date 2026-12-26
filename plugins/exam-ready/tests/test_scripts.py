"""Tests for blank_strategy.py and check_bank.py."""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import blank_strategy as bs  # noqa: E402
import check_bank as cb  # noqa: E402


# ---------- blank_strategy ----------

@pytest.mark.parametrize("text, expected", [
    ("0.33", Fraction(1, 3)), ("0,33", Fraction(1, 3)), ("1/3", Fraction(1, 3)),
    ("33%", Fraction(1, 3)), ("0.25", Fraction(1, 4)), ("25%", Fraction(1, 4)), ("0", Fraction(0)),
])
def test_parse_number(text, expected):
    assert bs.parse_number(text) == expected


@pytest.mark.parametrize("text", ["abc", "-0.5", "1/0"])
def test_parse_number_rejects(text):
    with pytest.raises(Exception):
        bs.parse_number(text)


def test_classic_penalty_makes_pure_guess_neutral():
    p, g = bs.gain(4, 0, Fraction(1, 3))
    assert p == Fraction(1, 4) and g == 0


def test_rule_one_discard_with_one_third():
    table = bs.build_table(4, Fraction(1, 3), Fraction(0), "es")
    assert "al menos 1 opción con" in table
    assert "Cada 3 fallos" in table


def test_rule_two_discards_with_half_penalty():
    assert "at least 2 options" in bs.build_table(4, Fraction(1, 2), Fraction(0), "en")


def test_rule_always_when_penalty_low():
    assert "always answer" in bs.build_table(4, Fraction(1, 4), Fraction(0), "en")


def test_rule_never_when_penalty_huge():
    assert "never pays" in bs.build_table(3, Fraction(2), Fraction(0), "en")


def test_blank_penalty_pushes_towards_answering():
    # With 1/3 per wrong answer a pure guess is 0; if a blank costs 0.1, guessing wins.
    assert "always answer" in bs.build_table(4, Fraction(1, 3), Fraction(1, 10), "en")


def test_cli_rejects_one_option(capsys):
    with pytest.raises(SystemExit):
        bs.main(["--options", "1", "--penalty", "0"])


# ---------- check_bank ----------

def bank(answers: str, options: int = 4) -> str:
    """A well formed bank with one question per answer letter."""
    lines = []
    for i, _ in enumerate(answers, 1):
        lines.append(f"**{i}.** Question {i}?")
        lines += [f"{chr(97 + j)}) option {i}-{j}" for j in range(options)]
        lines.append("")
    lines += ["## Soluciones", "", "| Nº | Resp. | Por qué |", "|---|---|---|"]
    lines += [f"| {i} | {a} | reason {i} |" for i, a in enumerate(answers, 1)]
    return "\n".join(lines)


def test_clean_bank_has_no_findings():
    errors, warnings, summary = cb.check(bank("abcdbadcabcd"), 4)
    assert errors == [] and warnings == []
    assert summary.startswith("12 questions, 12 solutions")


def test_missing_solution_and_wrong_letter():
    text = bank("abc").replace("| 2 | b | reason 2 |\n", "").replace("| 3 | c |", "| 3 | e |")
    errors, _, _ = cb.check(text, 4)
    assert any("question 2: no solution" in e for e in errors)
    assert any("answer 'e'" in e for e in errors)


def test_wrong_option_count():
    text = bank("ab").replace("d) option 1-3\n", "")
    errors, _, _ = cb.check(text, 4)
    assert any("question 1: options abc" in e for e in errors)


def test_missing_reason():
    errors, _, _ = cb.check(bank("ab").replace("reason 2", ""), 4)
    assert any("missing the reason" in e for e in errors)


def test_skewed_answers_warn():
    _, warnings, _ = cb.check(bank("bbbbabcbbdbbab"), 4)
    assert any("'b' is right in" in w for w in warnings)
    assert any("in a row" in w for w in warnings)


def test_code_blocks_are_ignored():
    text = bank("abcd").replace("**2.** Question 2?", "**2.** Question 2?\n```\n**9.** not a question\n```")
    errors, _, summary = cb.check(text, 4)
    assert errors == [] and summary.startswith("4 questions")


def test_tables_outside_solutions_are_ignored():
    text = "## Teoria\n\n| 1 | a | not a solution |\n\n" + bank("abcd")
    errors, _, summary = cb.check(text, 4)
    assert errors == [] and summary.startswith("4 questions, 4 solutions")


def test_solutions_need_their_heading():
    errors, _, _ = cb.check(bank("ab").replace("## Soluciones", "## Otra cosa"), 4)
    assert any("no solution row" in e for e in errors)


def test_empty_file_is_an_error():
    errors, _, _ = cb.check("# Nothing here", 4)
    assert errors


def test_exit_codes(tmp_path):
    good = tmp_path / "good.md"
    good.write_text(bank("abcd"), encoding="utf-8")
    bad = tmp_path / "bad.md"
    bad.write_text(bank("abcd").replace("| 4 | d | reason 4 |", ""), encoding="utf-8")
    assert cb.main([str(good)]) == 0
    assert cb.main([str(bad)]) == 2


# ---------- shuffle_bank ----------

import shuffle_bank as sb  # noqa: E402


def test_shuffle_spreads_answers_and_keeps_meaning():
    text = bank("b" * 12).replace("| 1 | b | reason 1 |", "| 1 | b | b) right, a) wrong |")
    out, before, after = sb.shuffle(text, 4, seed=3)
    assert before[1] == 12
    assert max(after.values()) - min(after.values()) <= 1
    errors, warnings, _ = cb.check(out, 4)
    assert errors == [] and warnings == []
    # every right answer still points at the text that was right before
    questions, solutions, _ = cb.parse(out)
    for n, opts in questions.items():
        right = dict(opts)[solutions[n][0]]
        assert right == f"option {n}-1"
    # the "x)" references in the reason follow their options
    q1 = dict(questions[1])
    reason = solutions[1][1]
    right_letter = solutions[1][0]
    wrong_letter = next(letter for letter, t in q1.items() if t == "option 1-0")
    assert reason == f"{right_letter}) right, {wrong_letter}) wrong"


def test_shuffle_keeps_all_of_the_above_last():
    text = bank("dd").replace("d) option 1-3", "d) Todas las anteriores")
    out, _, _ = sb.shuffle(text, 4, seed=1)
    questions, solutions, _ = cb.parse(out)
    assert dict(questions[1])["d"] == "Todas las anteriores" and solutions[1][0] == "d"


def test_shuffle_refuses_broken_bank():
    with pytest.raises(ValueError):
        sb.shuffle(bank("ab").replace("| 2 | b | reason 2 |", ""), 4, seed=1)


def test_shuffle_never_overwrites_input(tmp_path):
    guide = tmp_path / "g.md"
    guide.write_text(bank("abcd"), encoding="utf-8")
    with pytest.raises(SystemExit):
        sb.main([str(guide), "--out", str(guide)])


# ---------- faults found in 0.3.0 ----------

PLUGIN = Path(__file__).resolve().parents[1]


def answers_by_text(text: str) -> dict[int, str]:
    """The full text of the right option of each question, continuation lines included."""
    questions, solutions, _ = cb.parse(text)
    return {n: cb.full_options(text)[n][ord(solutions[n][0]) - 97] for n in questions}


def test_shuffle_never_overwrites_another_file(tmp_path, capsys):
    guide, notes = tmp_path / "guide.md", tmp_path / "notes.md"
    guide.write_text(bank(["b"] * 4), encoding="utf-8")
    notes.write_text("my notes", encoding="utf-8")
    assert sb.main([str(guide), "--out", str(notes)]) == 2
    assert notes.read_text(encoding="utf-8") == "my notes"
    assert "already exists" in capsys.readouterr().out


def test_shuffle_moves_the_whole_option():
    text = bank("cccc")
    for i in range(1, 5):
        text = text.replace(f"c) option {i}-2\n", f"c) option {i}-2\n   goes on in {i}-2\n")
    for seed in range(5):
        out, _, _ = sb.shuffle(text, 4, seed)
        assert answers_by_text(out) == {i: f"option {i}-2 goes on in {i}-2" for i in range(1, 5)}
        assert len(out.split("\n")) == len(text.split("\n"))


def test_shuffle_moves_the_code_of_an_option():
    text = bank("bb").replace("b) option 1-1\n", "b) option 1-1\n```java\na) not an option\n```\n")
    for seed in range(5):
        out, _, _ = sb.shuffle(text, 4, seed)
        assert answers_by_text(out)[1] == "option 1-1 ```java a) not an option ```"
        assert cb.check(out, 4)[0] == []


def test_shuffle_leaves_what_follows_the_options_in_place():
    text = bank("ab").replace("d) option 1-3\n\n", "d) option 1-3\n\n> A note after question 1.\n\n")
    out, _, _ = sb.shuffle(text, 4, seed=2)
    assert "\n\n> A note after question 1.\n\n**2.**" in out


@pytest.mark.parametrize("text", ["0.33333", "0,3333", "33.33%", "33,333 %", ".33"])
def test_any_run_of_threes_is_one_third(text):
    assert bs.parse_number(text) == Fraction(1, 3)


@pytest.mark.parametrize("text, expected", [("0.3", Fraction(3, 10)), ("3%", Fraction(3, 100)),
                                            ("0.333334", Fraction(333334, 10**6))])
def test_other_numbers_stay_as_written(text, expected):
    assert bs.parse_number(text) == expected


def reason_after_shuffle(reason: str) -> tuple[str, dict[str, str]]:
    """The reason of question 1 after a shuffle that moves b, and where each letter went."""
    text = bank("bbbb").replace("| reason 1 |", f"| {reason} |")
    for seed in range(50):
        out, _, _ = sb.shuffle(text, 4, seed)
        questions, solutions, _ = cb.parse(out)
        moved = {chr(97 + int(t[-1])): letter for letter, t in questions[1]}
        if moved["a"] != "a" and moved["b"] != "b" and moved["b"] != "a":
            return solutions[1][1], moved
    raise AssertionError("no seed moved a and b")


@pytest.mark.parametrize("reason", [
    "la {b} es la buena", "la **{b}** es la buena; la {a}, no", "la opción {b} gana a la {c}", "option {b} is right",
    "answer {a} is the trap", "la {b}) es la buena y {a}) no", "la `{b}` es la buena", "la {b} y {c} engañan", "la {a} o la {d}, da igual",
])
def test_letters_without_parenthesis_follow_their_option(reason):
    same = {x: x for x in "abcd"}
    got, moved = reason_after_shuffle(reason.format(**same))
    assert got == reason.format(**moved)


@pytest.mark.parametrize("reason", [
    "la respuesta a la pregunta", "la opción a elegir", "the answer a student gives", "SELECT b FROM t",
    "answer a question", "va a la cola", "la a tiene tilde en árbol", "the option a user picks",
])
def test_words_that_look_like_letters_stay(reason):
    assert reason_after_shuffle(reason)[0] == reason


def test_skill_header_is_strict_yaml():
    header = (PLUGIN / "skills/exam-ready/SKILL.md").read_text(encoding="utf-8").split("---")[1]
    line = next(x for x in header.splitlines() if x.startswith("description: "))
    value = line.removeprefix("description: ")
    quoted = value[0] == value[-1] == "'" and "'" not in value[1:-1].replace("''", "")
    assert quoted or (": " not in value and " #" not in value)


def test_the_example_bank_passes_its_own_check():
    guide = (PLUGIN / "skills/exam-ready/references/study-guide.md").read_text(encoding="utf-8")
    blocks = [b.split("```")[0] for b in guide.split("```text\n")[1:]]
    errors, _, summary = cb.check("\n".join(blocks), 4)
    assert errors == [] and summary.startswith("1 questions, 1 solutions")


def test_bom_does_not_hide_the_first_question(tmp_path, capsys):
    guide = tmp_path / "bom.md"
    guide.write_text(bank("abcd"), encoding="utf-8-sig")
    assert cb.main([str(guide)]) == 0
    assert sb.main([str(guide), "--out", str(tmp_path / "out.md")]) == 0
