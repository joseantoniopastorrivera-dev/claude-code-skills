"""Tests for mock_exam.py: building a mock exam from the bank and marking it."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_bank as cb  # noqa: E402
import mock_exam as me  # noqa: E402

SIZES = {"Bloque A. Consultas": 14, "Bloque B. Joins": 7, "Bloque C. Vistas": 9}


def guide_text() -> str:
    lines, rows, n = ["# Guía", ""], [], 0
    for block, size in SIZES.items():
        lines += [f"## {block}", ""]
        for _ in range(size):
            n += 1
            lines += [f"**{n}.** Pregunta {n}?", *(f"{x}) texto {n}-{x}" for x in "abcd"), ""]
            rows.append(f"| {n} | {'abcd'[n % 4]} | motivo secreto {n} |")
    return "\n".join([*lines, "## Soluciones", "", "| Nº | Resp. | Por qué |", "|---|---|---|", *rows, ""])


@pytest.fixture
def guide(tmp_path):
    path = tmp_path / "guia.md"
    path.write_text(guide_text(), encoding="utf-8")
    return path


def build(guide: Path, name: str = "simulacro.md", *args: str) -> tuple[int, Path, Path]:
    out = guide.with_name(name)
    code = me.main(["build", str(guide), "--out", str(out), "--questions", "20", *args])
    return code, out, out.with_name(f"{out.stem}-clave.md")


def key_rows(key: Path) -> dict[int, tuple[str, int, str]]:
    """number -> (letter, number in the bank, block)"""
    _, solutions, _ = cb.parse(key.read_text(encoding="utf-8"))
    return {n: (letter, int(rest.split("|")[0]), rest.split("|")[1].strip()) for n, (letter, rest) in solutions.items()}


# ---------- build ----------

@pytest.mark.parametrize("total", range(1, 31))
def test_shares_always_add_up(total):
    shares = me.share_out(total, {b: s for b, s in SIZES.items()}, SIZES)
    assert sum(shares.values()) == total and all(shares[b] <= SIZES[b] for b in SIZES)


def test_weights_split_the_questions(guide):
    code, _, key = build(guide, "s.md", "--weights", "A=60,B=30,C=10")
    blocks = [block for _, _, block in key_rows(key).values()]
    assert code == 0 and [blocks.count(b) for b in SIZES] == [12, 6, 2]


def test_the_mock_has_no_solutions(guide):
    _, out, _ = build(guide)
    text = out.read_text(encoding="utf-8")
    assert "secreto" not in text and "solu" not in text.lower()
    questions, solutions, _ = cb.parse(text)
    assert list(questions) == list(range(1, 21)) and solutions == {}


def test_the_key_points_at_the_right_text_and_bank_number(guide):
    _, out, key = build(guide)
    questions, _, _ = cb.parse(out.read_text(encoding="utf-8"))
    rows = key_rows(key)
    assert len({number for _, number, _ in rows.values()}) == 20
    for n, (letter, number, _) in rows.items():
        assert dict(questions[n])[letter] == f"texto {number}-{'abcd'[number % 4]}"


def test_same_seed_same_exam(guide):
    first, second, other = (build(guide, f"{i}.md", "--seed", s)[1].read_text(encoding="utf-8")
                            for i, s in (("x", "7"), ("y", "7"), ("z", "8")))
    assert first == second != other


def test_a_block_that_is_too_small_says_how_many_are_missing(guide, capsys):
    code, out, key = build(guide, "s.md", "--weights", "A=50,B=50")
    assert code == 2 and "Bloque B. Joins" in (text := capsys.readouterr().out) and "3 more" in text
    assert not out.exists() and not key.exists()


def test_an_unknown_block_is_an_error(guide, capsys):
    code, _, _ = build(guide, "s.md", "--weights", "A=50,Z=50")
    assert code == 2 and "'Z'" in capsys.readouterr().out


@pytest.mark.parametrize("taken", ["simulacro.md", "simulacro-clave.md"])
def test_build_never_overwrites(guide, taken, capsys):
    guide.with_name(taken).write_text("mine", encoding="utf-8")
    code, out, key = build(guide)
    assert code == 2 and guide.with_name(taken).read_text(encoding="utf-8") == "mine"
    assert not (key if taken == "simulacro.md" else out).exists()


def test_build_refuses_a_broken_bank(guide, capsys):
    guide.write_text(guide_text().replace("| 3 | d | motivo secreto 3 |\n", ""), encoding="utf-8")
    assert build(guide)[0] == 2 and "question 3" in capsys.readouterr().out


# ---------- score ----------

def score(path: Path, capsys, answers: str, *args: str) -> tuple[int, str]:
    code = me.main(["score", str(path), "--answers", answers, "--penalty", "1/3", *args])
    return code, capsys.readouterr().out


def wrong(letter: str) -> str:
    return "abcd"["abcd".index(letter) - 1]


def sheet(rows: dict[int, str], miss: set[int], blank: set[int]) -> str:
    return " ".join(f"{n}{'-' if n in blank else wrong(x) if n in miss else x}" for n, x in rows.items())


def test_a_round_of_the_guide_counts_only_what_was_asked(guide, capsys):
    rows = {n: "abcd"[n % 4] for n in range(1, 11)}
    code, out = score(guide, capsys, sheet(rows, {3, 8}, {6}))
    assert code == 0 and "7 right, 2 wrong, 1 blank" in out and "6.33 out of 10" in out
    assert "--right 1,2,4,5,7,9,10 --wrong 3,8 --blank 6" in out


def test_a_mock_counts_every_question_and_gives_bank_numbers(guide, capsys):
    _, _, key = build(guide)
    rows = key_rows(key)
    capsys.readouterr()
    code, out = score(key, capsys, sheet({n: rows[n][0] for n in range(1, 11)}, {2}, set()))
    assert code == 0 and "9 right, 1 wrong, 10 blank" in out and "4.33 out of 10" in out  # (9 - 1/3) / 20
    assert f"--wrong {rows[2][1]} " in out
    blanks = ",".join(str(x) for x in sorted(rows[n][1] for n in range(11, 21)))
    assert f"--blank {blanks}" in out


def test_results_by_block(guide, capsys):
    _, out = score(guide, capsys, sheet({1: "b", 2: "c", 15: "d"}, {15}, set()))
    assert re.search(r"Bloque A\. Consultas: 2 right, 0 wrong, 0 blank", out)
    assert re.search(r"Bloque B\. Joins: 0 right, 1 wrong, 0 blank", out)


def test_the_mark_can_be_negative(guide, capsys):
    assert "-3.33 out of 10" in score(guide, capsys, sheet({1: "b", 2: "c"}, {1, 2}, set()))[1]


def test_blank_penalty(guide, capsys):
    assert "4.00 out of 10" in score(guide, capsys, "1b 2-", "--blank-penalty", "0.2")[1]


@pytest.mark.parametrize("answers, hint", [
    ("1b 99c", "99"), ("1b 1c", "question 1"), ("1z", "'z'"), ("1b hello", "hello"), ("", "no answers"),
])
def test_wrong_answer_sheets_are_errors(guide, capsys, answers, hint):
    code, out = score(guide, capsys, answers)
    assert code == 2 and hint in out


@pytest.mark.parametrize("answers", ["1b,2C;3-", "1) b\n2) c\n3) -", "1. B  2. C  3. -", "1:b 2:c 3:-"])
def test_answers_can_be_written_in_several_ways(guide, capsys, answers):
    assert "2 right, 0 wrong, 1 blank" in score(guide, capsys, answers)[1]
