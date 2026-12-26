"""Tests for review_missed.py: which missed questions come back, and when."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import review_missed as rm  # noqa: E402


@pytest.fixture
def play(tmp_path, capsys):
    """play(round, right=…, wrong=…, blank=…) -> (exit code, output); the file is play.path."""
    def run(number: int, **lists: str):
        args = [str(run.path), "--round", str(number)]
        for name, value in lists.items():
            args += [f"--{name}", value]
        code = rm.main(args)
        return code, capsys.readouterr().out
    run.path = tmp_path / "fallos.md"
    return run


def test_miss_right_right_leaves_the_list(play):
    assert "round 2: 5" in play(1, wrong="5")[1]
    assert "round 3: none" in play(2, right="5")[1]  # first right answer: two rounds later
    assert "round 4: 5" in play(3)[1]
    code, out = play(4, right="5")
    assert code == 0 and "round 5: none" in out and "| 5 |" not in play.path.read_text(encoding="utf-8")


def test_a_miss_between_two_right_answers_starts_again(play):
    play(1, wrong="5")
    play(2, right="5")
    assert "round 5: 5" in play(4, wrong="5")[1]
    play(5, right="5")
    assert "| 5 | 1 | 7 |" in play.path.read_text(encoding="utf-8")


def test_a_blank_counts_as_missed(play):
    assert "round 2: 6" in play(1, blank="6")[1]


def test_a_question_not_asked_in_its_round_stays_due(play):
    play(1, wrong="5,8")
    assert "round 3: 8" in play(2, right="5")[1]
    assert "round 4: 5, 8" in play(3)[1]


def test_right_answers_never_missed_are_ignored(play):
    play(1, wrong="5", right="1,2")
    assert "| 1 |" not in play.path.read_text(encoding="utf-8")


def test_a_number_in_two_lists_is_an_error(play):
    code, out = play(1, wrong="5", right="5")
    assert code == 2 and "5" in out and not play.path.exists()


def test_the_same_round_twice_is_an_error(play):
    play(1, wrong="5")
    play(2, right="5")
    before = play.path.read_bytes()
    code, out = play(2, right="5")
    assert code == 2 and "round 2" in out and play.path.read_bytes() == before


@pytest.mark.parametrize("damage", [
    lambda t: t.replace("| 5 | 0 | 2 |", "| 5 | 0 |"),
    lambda t: t.replace("| 5 | 0 | 2 |", "| 5 | x | 2 |"),
    lambda t: t + "| 5 | 0 | 2 |\n",
    lambda t: t + "a note by the student\n",
    lambda t: "",
])
def test_a_damaged_file_is_left_as_it_is(play, damage):
    play(1, wrong="5")
    play.path.write_text(damage(play.path.read_text(encoding="utf-8")), encoding="utf-8")
    before = play.path.read_bytes()
    code, out = play(2, wrong="7")
    assert code == 2 and "ERROR" in out and play.path.read_bytes() == before


def test_a_list_that_is_not_numbers_is_rejected(play):
    with pytest.raises(SystemExit):
        play(1, wrong="5b")
