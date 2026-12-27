"""Builds a mock test from the question bank of a study guide, and marks one.

build draws questions by block, in proportion to --weights (or to the size of
each block), shuffles questions and options, and writes two NEW files: the test
without solutions and, beside it, its key ("<name>-clave.md") with the number
each question has in the bank.

score marks the answers of a mock (give it the key) or of a round of the bank
(give it the guide). With a key, questions without an answer count as blank;
with a guide, only the questions answered or marked blank count.

Usage:
    python mock_exam.py build guide.md --out simulacro.md --questions 20 --weights "A=60,B=40" --options 4 --seed 1
    python mock_exam.py score simulacro-clave.md --answers "1b 2- 3c" --penalty 1/3

Exit codes: 0 done, 2 wrong input (nothing is written).
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script folder out
import check_bank as cb  # noqa: E402
from blank_strategy import parse_number  # noqa: E402
from shuffle_bank import shuffle  # noqa: E402

ANSWER = re.compile(r"(\d+)\s*[.):]?\s*([a-z]|-)(?![a-z0-9])[\s,;]*", re.IGNORECASE)
BLOCK_LABEL = re.compile(r"(?:bloque|block)\s+([^\s.:]+)", re.IGNORECASE)


def share_out(total: int, weights: dict[str, Fraction | int], sizes: dict[str, int]) -> dict[str, int]:
    """Questions per block by largest remainder; an error if a block does not have enough."""
    whole = sum(weights.values())
    exact = {b: Fraction(total) * w / whole for b, w in weights.items()}
    shares = {b: int(x) for b, x in exact.items()}
    by_remainder = sorted(exact, key=lambda b: shares[b] - exact[b])
    for b in by_remainder[: total - sum(shares.values())]:
        shares[b] += 1
    short = [f"{b or 'the bank'}: {n} questions needed, {sizes[b]} in the bank, write {n - sizes[b]} more"
             for b, n in shares.items() if n > sizes[b]]
    if short:
        raise ValueError("not enough questions:\n" + "\n".join(short))
    return shares


def read_weights(text: str, blocks: list[str]) -> dict[str, Fraction]:
    """'A=60,B=40' -> weight of each block, named by its letter or by its whole title."""
    names = {b.casefold(): b for b in blocks}
    names |= {m.group(1).casefold(): b for b in blocks if (m := BLOCK_LABEL.match(b))}
    weights: dict[str, Fraction] = {}
    for part in text.split(","):
        name, _, value = part.rpartition("=")
        block = names.get(name.strip().casefold())
        if block is None:
            raise ValueError(f"--weights: no block '{name.strip()}'; the bank has: {'; '.join(blocks)}")
        if block in weights:
            raise ValueError(f"--weights: '{name.strip()}' appears twice")
        try:
            weights[block] = Fraction(value.strip().rstrip("%"))
        except (ValueError, ZeroDivisionError):
            raise ValueError(f"--weights: not a number: {value!r}")
        if weights[block] <= 0:
            raise ValueError(f"--weights: must be above zero: {part.strip()!r}")
    return weights


def build(text: str, total: int, weights: str | None, options: int, seed: int) -> tuple[str, str]:
    """The mock test and its key, both in Markdown."""
    errors, _, _ = cb.check(text, options)
    if errors:
        raise ValueError("the bank has errors; fix them first:\n" + "\n".join(errors))
    lines = text.split("\n")
    questions, _ = cb.layout(text)
    _, solutions, _ = cb.parse(text)
    by_block: dict[str, list[int]] = {}
    for number, q in sorted(questions.items()):
        by_block.setdefault(q.block, []).append(number)
    sizes = {b: len(ns) for b, ns in by_block.items()}
    shares = share_out(total, read_weights(weights, list(sizes)) if weights else sizes, sizes)
    rng = random.Random(seed)
    drawn = [n for b, count in shares.items() for n in rng.sample(by_block[b], count)]
    rng.shuffle(drawn)

    part, rows = [], []
    for new, number in enumerate(drawn, 1):
        q = questions[number]
        first = re.sub(r"\*\*\d+\.\*\*", f"**{new}.**", lines[q.start], count=1)
        part += [first, *lines[q.start + 1:q.options[-1][1]], ""]
        rows.append(f"| {new} | {solutions[number][0]} | {solutions[number][1]} |")
    spanish = re.search(r"^#{1,6}\s.*soluci", text, re.IGNORECASE | re.MULTILINE)
    shuffled, _, _ = shuffle("\n".join([*part, "# Soluciones", *rows]), options, seed)
    test, _, _ = shuffled.rpartition("\n# Soluciones\n")
    _, new_solutions, _ = cb.parse(shuffled)
    key = ["# Soluciones del simulacro" if spanish else "# Solutions of the mock exam", "",
           "| Nº | Resp. | En el banco | Bloque | Por qué |" if spanish else "| No. | Answer | In the bank | Block | Why |",
           "|---|---|---|---|---|"]
    for new, number in enumerate(drawn, 1):
        letter, reason = new_solutions[new]
        key.append(f"| {new} | {letter} | {number} | {questions[number].block.replace('|', '/')} | {reason} |")
    return f"# {'Simulacro' if spanish else 'Mock exam'}\n\n{test.rstrip()}\n", "\n".join(key) + "\n"


def read_answers(text: str) -> dict[int, str]:
    answers: dict[int, str] = {}
    text, pos = text.strip().lower(), 0
    while pos < len(text):
        m = ANSWER.match(text, pos)
        if not m:
            raise ValueError(f"cannot read the answers from {text[pos:pos + 20]!r}: use \"1b 2- 3c\", with - for a blank")
        if int(m.group(1)) in answers:
            raise ValueError(f"question {int(m.group(1))} has two answers")
        answers[int(m.group(1))] = m.group(2)
        pos = m.end()
    if not answers:
        raise ValueError("no answers given")
    return answers


def score(text: str, answers: dict[int, str], penalty: Fraction, blank_penalty: Fraction) -> str:
    questions, solutions, errors = cb.parse(text)
    if errors or not solutions:
        raise ValueError("\n".join(errors) or "no solutions found: give the key of a mock or a guide with its bank")
    if questions:  # a guide: the number is the bank's own
        blocks = {n: q.block for n, q in cb.layout(text)[0].items()}
        rows = {n: (letter, n, blocks.get(n, "")) for n, (letter, _) in solutions.items()}
    else:
        rows = {}
        for n, (letter, rest) in solutions.items():
            bank, _, rest = rest.partition("|")
            if not bank.strip().isdigit():
                raise ValueError(f"solution {n} has no bank number: this is not a key written by build")
            rows[n] = (letter, int(bank), rest.partition("|")[0].strip())
        answers = {n: "-" for n in rows} | answers
    if unknown := sorted(answers.keys() - rows.keys()):
        raise ValueError(f"no question {', '.join(map(str, unknown))} in the file")
    results: dict[str, dict[str, list[int]]] = {}
    for n, answer in sorted(answers.items()):
        letter, bank, block = rows[n]
        if questions and answer != "-" and answer not in dict(questions[n]):
            raise ValueError(f"question {n} has no option '{answer}'")
        kind = "blank" if answer == "-" else "right" if answer == letter else "wrong"
        results.setdefault(block, {"right": [], "wrong": [], "blank": []})[kind].append(bank)

    def count(groups: list[dict[str, list[int]]]) -> str:
        return ", ".join(f"{sum(len(g[kind]) for g in groups)} {kind}" for kind in ("right", "wrong", "blank"))

    everything = list(results.values())
    totals = {kind: sorted(n for g in everything for n in g[kind]) for kind in ("right", "wrong", "blank")}
    points = len(totals["right"]) - len(totals["wrong"]) * penalty - len(totals["blank"]) * blank_penalty
    lines = [f"{count(everything)}: {float(points * 10 / len(answers)):.2f} out of 10"]
    lines += [f"  {block or 'no block'}: {count([group])}" for block, group in results.items()]
    lists = " ".join(f"--{kind} {','.join(map(str, ns))}" for kind, ns in totals.items() if ns)
    lines.append(f"bank numbers for review_missed.py: {lists}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    b = commands.add_parser("build", help="write a mock test and its key")
    b.add_argument("guide", type=Path, help="Markdown file with the question bank")
    b.add_argument("--out", type=Path, required=True, help="new file for the test")
    b.add_argument("--questions", type=int, required=True, help="number of questions")
    b.add_argument("--weights", help='weight of each block, e.g. "A=60,B=40" (default: its size)')
    b.add_argument("--options", type=int, default=4, help="options per question (default 4)")
    b.add_argument("--seed", type=int, default=1, help="another seed gives another test")
    s = commands.add_parser("score", help="mark the answers to a mock or to a round of the bank")
    s.add_argument("file", type=Path, help="key of the mock, or the guide with the bank")
    s.add_argument("--answers", required=True, help='"1b 2- 3c", with - for a blank')
    s.add_argument("--penalty", type=parse_number, required=True, help="points lost per wrong answer: 1/3, 0.25, 0")
    s.add_argument("--blank-penalty", type=parse_number, default=Fraction(0), help="points lost per blank (default 0)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    source = args.guide if args.command == "build" else args.file
    if not source.is_file():
        parser.error(f"file not found: {source}")
    text = source.read_text(encoding="utf-8-sig")
    try:
        if args.command == "score":
            print(score(text, read_answers(args.answers), args.penalty, args.blank_penalty))
            return 0
        if args.questions < 1:
            raise ValueError("--questions must be 1 or more")
        key_path = args.out.with_name(f"{args.out.stem}-clave.md")
        for path in (args.out, key_path):
            if path.exists():
                raise ValueError(f"{path} already exists: choose another --out")
        test, key = build(text, args.questions, args.weights, args.options, args.seed)
    except ValueError as exc:
        print(f"ERROR   {exc}")
        return 2
    args.out.write_text(test, encoding="utf-8", newline="\n")
    key_path.write_text(key, encoding="utf-8", newline="\n")
    print(f"written: {args.out} ({args.questions} questions, no solutions)")
    print(f"written: {key_path} (the key: do not show it before the student answers)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
