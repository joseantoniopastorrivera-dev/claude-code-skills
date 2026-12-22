"""Checks the multiple-choice question bank inside a study guide (Markdown).

Expected format (see references/study-guide.md):

    **12.** Question text, maybe over several lines
    a) first option
    b) second option
    ...

    ## Soluciones

    | Nº | Resp. | Por qué |
    |---|---|---|
    | 12 | b | why b is right and the others are not |

Exit codes: 0 all good, 1 only warnings, 2 errors (fix before handing out).

Usage:
    python check_bank.py guide.md --options 4
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

QUESTION = re.compile(r"^\*\*(\d+)\.\*\*\s+\S")
OPTION = re.compile(r"^([a-z])\)\s+(\S.*)$")
SOLUTION = re.compile(r"^\|\s*(\d+)\s*\|\s*\**([a-zA-Z])\**\s*\|(.*)\|\s*$")
HEADING = re.compile(r"^#{1,6}\s")

MAX_RUN = 4          # this many equal answers in a row looks like a pattern
SHARE_SLACK = 0.15   # a letter may exceed its fair share (1/options) by this much
MIN_FOR_SHARE = 12   # too few questions make the share check meaningless


def parse(text: str) -> tuple[dict[int, list[tuple[str, str]]], dict[int, tuple[str, str]], list[str]]:
    questions: dict[int, list[tuple[str, str]]] = {}
    solutions: dict[int, tuple[str, str]] = {}
    errors: list[str] = []
    current: int | None = None
    in_code = False
    in_solutions = False  # solution rows only count under a "Soluciones"/"Solutions" heading
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if m := QUESTION.match(stripped):
            current = int(m.group(1))
            if current in questions:
                errors.append(f"line {lineno}: question {current} appears twice")
            questions[current] = []
            continue
        if in_solutions and (m := SOLUTION.match(stripped)):
            current = None
            number, letter, reason = int(m.group(1)), m.group(2).lower(), m.group(3).strip(" |")
            if number in solutions:
                errors.append(f"line {lineno}: solution {number} appears twice")
            solutions[number] = (letter, reason)
            continue
        if HEADING.match(stripped):
            current = None
            in_solutions = "solu" in stripped.lower()
            continue
        if current is not None and (m := OPTION.match(stripped)):
            questions[current].append((m.group(1), m.group(2).strip()))
    return questions, solutions, errors


def check(text: str, options: int) -> tuple[list[str], list[str], str]:
    questions, solutions, errors = parse(text)
    warnings: list[str] = []
    letters = [chr(ord("a") + i) for i in range(options)]

    if not questions:
        errors.append("no questions found: each one must start with **N.** at the start of a line")
    for number, opts in sorted(questions.items()):
        got = [letter for letter, _ in opts]
        if got != letters:
            errors.append(f"question {number}: options {''.join(got) or 'none'}, expected {''.join(letters)}")
        texts = [t.lower() for _, t in opts]
        if len(set(texts)) != len(texts):
            errors.append(f"question {number}: two options have the same text")
        if number not in solutions:
            errors.append(f"question {number}: no solution row")
    for number, (letter, reason) in sorted(solutions.items()):
        if number not in questions:
            errors.append(f"solution {number}: there is no question {number}")
        if letter not in letters:
            errors.append(f"solution {number}: answer '{letter}' is not one of {''.join(letters)}")
        if not reason:
            errors.append(f"solution {number}: missing the reason why")

    answered = [solutions[n][0] for n in sorted(questions) if n in solutions]
    counts = Counter(answered)
    if len(answered) >= MIN_FOR_SHARE:
        for letter in letters:
            share = counts[letter] / len(answered)
            if share > 1 / options + SHARE_SLACK:
                warnings.append(f"answer '{letter}' is right in {share:.0%} of questions: spread the answers")
            if counts[letter] == 0:
                warnings.append(f"answer '{letter}' is never right: spread the answers")
    run_letter, run, numbers = None, 0, sorted(n for n in questions if n in solutions)
    for n in numbers:
        letter = solutions[n][0]
        run = run + 1 if letter == run_letter else 1
        run_letter = letter
        if run == MAX_RUN:
            warnings.append(f"{MAX_RUN} answers '{letter}' in a row ending at question {n}")

    summary = f"{len(questions)} questions, {len(solutions)} solutions; answers: " + ", ".join(
        f"{letter}={counts[letter]}" for letter in letters)
    return errors, warnings, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("guide", type=Path, help="Markdown file with the question bank and its solutions table")
    parser.add_argument("--options", type=int, default=4, help="options per question (default 4)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    if not args.guide.is_file():
        parser.error(f"file not found: {args.guide}")
    errors, warnings, summary = check(args.guide.read_text(encoding="utf-8"), args.options)
    print(summary)
    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    return 2 if errors else 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
