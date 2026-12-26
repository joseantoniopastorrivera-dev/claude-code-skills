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
Warnings about letters go away with shuffle_bank.py; warnings about clues (the
right option is the longest, or the only hedged one) need the options rewritten.

Usage:
    python check_bank.py guide.md --options 4
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

QUESTION = re.compile(r"^\*\*(\d+)\.\*\*\s+\S")
OPTION = re.compile(r"^([a-z])\)\s+(\S.*)$")
SOLUTION = re.compile(r"^\|\s*(\d+)\s*\|\s*\**([a-zA-Z])\**\s*\|(.*)\|\s*$")
HEADING = re.compile(r"^#{1,6}\s")
BLOCK = re.compile(r"^#{1,6}\s+(?:bloque|block)\b", re.IGNORECASE)
NOT_OPTION_TEXT = re.compile(r"[>|]|([-*_])(\s*\1){2,}\s*$")  # a quote, a table or a rule under the options

MAX_RUN = 4          # this many equal answers in a row looks like a pattern
SHARE_SLACK = 0.15   # a letter may exceed its fair share (1/options) by this much
MIN_FOR_SHARE = 12   # too few questions make the share check meaningless
MIN_FOR_LENGTH = 20  # with 12, chance alone would warn in about 1 of 6 banks; with 20, in 1 of 25
MIN_FOR_HEDGE = 5    # questions where a single option is hedged; not calibrated on a real bank
HEDGE = re.compile(r"\b(normalmente|generalmente|habitualmente|por lo general|suelen?|a veces|a menudo"
                   r"|usually|generally|normally|typically|often|sometimes)\b", re.IGNORECASE)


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


class Question(NamedTuple):
    block: str                      # title of its "Bloque …" heading, or of the nearest one if there are none
    start: int                      # line of **N.**
    options: list[tuple[int, int]]  # first line and end (not included) of each option


def option_end(lines: list[str], start: int, stop: int, last: bool) -> int:
    """Where an option ends: its text can go on over more lines and hold code."""
    if not last:
        while not lines[stop - 1].strip():
            stop -= 1
        return stop
    in_code = False
    for i in range(start + 1, stop):
        line = lines[i]
        if line.strip().startswith("```"):
            in_code = not in_code
        elif in_code or line[:1].isspace() and line.strip():
            continue
        elif NOT_OPTION_TEXT.match(line):
            return i
        elif not line.strip():
            after = next((x for x in lines[i:stop] if x.strip()), "")
            if not (after[:1].isspace() or after.startswith("```")):
                return i
    return stop


def layout(text: str) -> tuple[dict[int, Question], dict[int, int]]:
    """Block and line ranges of each question, and the line of each solution row."""
    lines = text.split("\n")
    has_blocks = any(BLOCK.match(line.strip()) for line in lines)
    questions: dict[int, Question] = {}
    solutions: dict[int, int] = {}
    current: Question | None = None
    starts: list[int] = []
    block, in_code, in_solutions = "", False, False

    def close(stop: int) -> None:
        if current:
            for i, start in enumerate(starts):
                last = i == len(starts) - 1
                current.options.append((start, option_end(lines, start, stop if last else starts[i + 1], last)))
        starts.clear()

    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if m := QUESTION.match(s):
            close(i)
            current = questions[int(m.group(1))] = Question(block, i, [])
        elif in_solutions and (m := SOLUTION.match(s)):
            close(i)
            current = None
            solutions[int(m.group(1))] = i
        elif HEADING.match(s):
            close(i)
            current = None
            in_solutions = "solu" in s.lower()
            if BLOCK.match(s) or not has_blocks:
                block = s.lstrip("#").strip()
        elif current and OPTION.match(s):
            starts.append(i)
    close(len(lines))
    return questions, solutions


def full_options(text: str) -> dict[int, list[str]]:
    """The whole text of each option in one line, without its letter."""
    lines = text.split("\n")
    return {number: [" ".join(" ".join(lines[a:b]).split())[2:].strip() for a, b in q.options]
            for number, q in layout(text)[0].items()}


def clues(text: str, options: int, solutions: dict[int, tuple[str, str]]) -> list[str]:
    """Warnings about options that give the right answer away without knowing it."""
    warnings = []
    longest, hedged, lone_hedges = [], [], 0
    full = {n: opts for n, opts in full_options(text).items() if n in solutions}
    for number, opts in sorted(full.items()):
        right = ord(solutions[number][0]) - ord("a")
        sizes = [len(t) for t in opts]
        if sizes.count(max(sizes)) == 1 and sizes.index(max(sizes)) == right:
            longest.append(number)
        hedges = [i for i, t in enumerate(opts) if HEDGE.search(t)]
        if len(hedges) == 1:
            lone_hedges += 1
            if hedges[0] == right:
                hedged.append(number)
    listed = lambda numbers: ", ".join(map(str, numbers))  # noqa: E731
    if len(full) >= MIN_FOR_LENGTH and len(longest) / len(full) > 1 / options + SHARE_SLACK:
        warnings.append(f"the right option is the longest in {len(longest)} of {len(full)} questions "
                        f"({len(longest) / len(full):.0%}): rewrite options, shuffling does not fix it "
                        f"(questions {listed(longest)})")
    if lone_hedges >= MIN_FOR_HEDGE and len(hedged) / lone_hedges > 1 / 2:
        warnings.append(f"the only option with a word such as 'usually' is right in {len(hedged)} of {lone_hedges} "
                        f"questions: rewrite options, shuffling does not fix it (questions {listed(hedged)})")
    return warnings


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
    if not errors:
        warnings += clues(text, options, solutions)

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
    errors, warnings, summary = check(args.guide.read_text(encoding="utf-8-sig"), args.options)
    print(summary)
    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    return 2 if errors else 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
