"""Tests for the clue warnings of check_bank.py: options that give the answer away."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_bank as cb  # noqa: E402
import shuffle_bank as sb  # noqa: E402

LONG = " with many more words than the others"


def bank(total: int, extra: dict[int, tuple[str, str]]) -> str:
    """Answers a, b, c, d in turn; extra[n] = (letter, text added to that option of question n)."""
    lines, rows = [], []
    for n in range(1, total + 1):
        lines.append(f"**{n}.** Question {n}?")
        for j, letter in enumerate("abcd"):
            more = extra[n][1] if n in extra and extra[n][0] == letter else ""
            lines.append(f"{letter}) option {n:02}-{j}{more}")
        lines.append("")
        rows.append(f"| {n} | {right(n)} | because |")
    return "\n".join([*lines, "## Soluciones", "", *rows])


def right(n: int) -> str:
    return "abcd"[(n - 1) % 4]


def warnings(text: str) -> list[str]:
    errors, found, _ = cb.check(text, 4)
    assert errors == []
    return found


def test_long_right_options_warn_and_name_the_questions():
    found = warnings(bank(20, {n: (right(n), LONG) for n in range(1, 10)}))  # 45 %, over 25 % + 15 %
    assert len(found) == 1 and "longest in 9 of 20" in found[0]
    assert "rewrite options" in found[0] and "1, 2, 3, 4, 5, 6, 7, 8, 9" in found[0]


def test_length_at_the_limit_does_not_warn():
    assert warnings(bank(20, {n: (right(n), LONG) for n in range(1, 9)})) == []  # exactly 40 %


def test_length_needs_twenty_questions():
    assert warnings(bank(19, {n: (right(n), LONG) for n in range(1, 20)})) == []


def test_length_counts_the_lines_that_go_on():
    text = bank(20, {})
    for n in range(1, 10):
        line = f"{right(n)}) option {n:02}-{(n - 1) % 4}\n"
        text = text.replace(line, line + "   and more text on another line\n")
    assert "longest in 9 of 20" in warnings(text)[0]


def test_a_tie_for_the_longest_is_no_clue():
    text = bank(20, {n: (right(n), LONG) for n in range(1, 21)})
    for n in range(1, 21):
        other = "abcd"[n % 4]
        text = text.replace(f"{other}) option {n:02}-{n % 4}\n", f"{other}) option {n:02}-{n % 4}{LONG}\n")
    assert warnings(text) == []


def test_shuffling_does_not_remove_the_length_clue():
    out, _, _ = sb.shuffle(bank(20, {n: (right(n), LONG) for n in range(1, 21)}), 4, seed=1)
    assert any("longest in 20 of 20" in w for w in warnings(out))


@pytest.mark.parametrize("word", ["normalmente", "suele", "usually"])
def test_hedged_right_options_warn(word):
    found = warnings(bank(12, {n: (right(n), f" {word}") for n in range(1, 6)}))
    assert len(found) == 1 and "5 of 5" in found[0] and "rewrite options" in found[0]


def test_hedged_options_need_five_questions():
    assert warnings(bank(12, {n: (right(n), " suele") for n in range(1, 5)})) == []


def test_hedges_on_wrong_options_do_not_warn():
    extra = {n: (right(n) if n <= 3 else "abcd"[n % 4], " suele") for n in range(1, 7)}  # 3 of 6
    assert warnings(bank(12, extra)) == []


def test_block_of_each_question():
    text = bank(4, {}).replace("**3.**", "### Bloque B. Joins\n\n**3.**")
    questions, solutions = cb.layout("# Guide\n\n## Bloque A. Basics\n\n#### Easy ones\n\n" + text)
    assert [questions[n].block for n in (1, 2, 3, 4)] == ["Bloque A. Basics"] * 2 + ["Bloque B. Joins"] * 2
    assert sorted(solutions) == [1, 2, 3, 4]


def test_without_block_headings_the_nearest_one_counts():
    text = bank(2, {}).replace("**2.**", "### Joins\n\n**2.**")
    questions, _ = cb.layout("## Basics\n\n" + text)
    assert [questions[n].block for n in (1, 2)] == ["Basics", "Joins"]
