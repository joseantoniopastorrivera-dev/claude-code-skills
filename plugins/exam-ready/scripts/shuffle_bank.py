"""Shuffles the options of a question bank so the right answers spread evenly.

Reads a study guide in the format of check_bank.py, reorders each question's
options so every letter is right about equally often with no long runs, and
rewrites the solutions table to match: the answer letter and every "x)"
mentioned in the reason. Options such as "all of the above" or "todas las
anteriores" keep their place. Writes a NEW file; the input is never touched.

Usage:
    python shuffle_bank.py guide.md --out guide-shuffled.md --options 4 [--seed 1]
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script folder out
import check_bank as cb  # noqa: E402

FIXED = re.compile(r"\b(todas|ninguna|ambas|all|none|both)\b.*\b(anteriores|above|correctas|correct)\b"
                   r"|^(todas|ninguna|ambas) (son|las)|^(all|none|both) of", re.IGNORECASE)
LETTER_REF = re.compile(r"\b([a-z])\)")
SOLUTION_CELL = re.compile(r"^(\s*\|\s*\d+\s*\|\s*\**)([a-zA-Z])")
MAX_RUN = 2  # never put the same right letter more than twice in a row


def locate(lines: list[str]) -> tuple[dict[int, list[int]], dict[int, int]]:
    """Line indexes of each question's options and of each solution row."""
    options: dict[int, list[int]] = {}
    solutions: dict[int, int] = {}
    current, in_code, in_solutions = None, False, False
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if m := cb.QUESTION.match(s):
            current = int(m.group(1))
            options[current] = []
        elif in_solutions and (m := cb.SOLUTION.match(s)):
            solutions[int(m.group(1))] = i
            current = None
        elif cb.HEADING.match(s):
            current = None
            in_solutions = "solu" in s.lower()
        elif current is not None and cb.OPTION.match(s):
            options[current].append(i)
    return options, solutions


def pick_target(allowed: list[int], counts: Counter, recent: list[int], rng: random.Random) -> int:
    """The least used allowed position, avoiding a run; ties broken at random."""
    pool = [p for p in allowed if not (len(recent) >= MAX_RUN and all(r == p for r in recent[-MAX_RUN:]))] or allowed
    low = min(counts[p] for p in pool)
    return rng.choice([p for p in pool if counts[p] == low])


def shuffle(text: str, n_options: int, seed: int) -> tuple[str, Counter, Counter]:
    errors, _, _ = cb.check(text, n_options)
    if errors:
        raise ValueError("the bank has errors; fix them first:\n" + "\n".join(errors))
    lines = text.split("\n")
    options, solutions = locate(lines)
    rng = random.Random(seed)
    letters = [chr(97 + i) for i in range(n_options)]
    before, after, recent = Counter(), Counter(), []

    for number in sorted(options):
        idx = options[number]
        texts = [cb.OPTION.match(lines[i].strip()).group(2) for i in idx]
        sol_line = lines[solutions[number]]
        right = letters.index(cb.SOLUTION.match(sol_line.strip()).group(2).lower())
        before[right] += 1
        fixed = [p for p, t in enumerate(texts) if FIXED.search(t)]
        movable = [p for p in range(n_options) if p not in fixed]
        if right in fixed:  # "all of the above" is the answer: leave the question as it is
            order = list(range(n_options))
            target = right
        else:
            target = pick_target(movable, after, recent, rng)
            rest = [p for p in movable if p != right]
            rng.shuffle(rest)
            slots = [p for p in movable if p != target]
            order = list(range(n_options))  # order[new position] = old position
            order[target] = right
            for slot, old in zip(slots, rest):
                order[slot] = old
        after[target] += 1
        recent.append(target)

        for new_pos, line_i in enumerate(idx):
            indent = lines[line_i][: len(lines[line_i]) - len(lines[line_i].lstrip())]
            lines[line_i] = f"{indent}{letters[new_pos]}) {texts[order[new_pos]]}"
        new_letter = {letters[old]: letters[new] for new, old in enumerate(order)}
        row = SOLUTION_CELL.sub(lambda m: m.group(1) + letters[target], sol_line, count=1)
        cells = row.split("|")
        # cells: ['', ' N ', ' x ', ' reason ', ''] -> remap "x)" only inside the reason
        cells[3] = LETTER_REF.sub(lambda m: new_letter.get(m.group(1), m.group(1)) + ")", cells[3])
        lines[solutions[number]] = "|".join(cells)
    return "\n".join(lines), before, after


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("guide", type=Path, help="Markdown file with the question bank")
    parser.add_argument("--out", type=Path, required=True, help="new file to write (never the input)")
    parser.add_argument("--options", type=int, default=4, help="options per question (default 4)")
    parser.add_argument("--seed", type=int, default=1, help="random seed, for a repeatable result")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    if not args.guide.is_file():
        parser.error(f"file not found: {args.guide}")
    if args.out.resolve() == args.guide.resolve():
        parser.error("--out must be a different file: the input is never overwritten")
    try:
        result, before, after = shuffle(args.guide.read_text(encoding="utf-8"), args.options, args.seed)
    except ValueError as exc:
        print(f"ERROR   {exc}")
        return 2
    args.out.write_text(result, encoding="utf-8", newline="\n")
    letters = [chr(97 + i) for i in range(args.options)]
    show = lambda c: ", ".join(f"{letter}={c[i]}" for i, letter in enumerate(letters))  # noqa: E731
    print(f"before: {show(before)}")
    print(f"after:  {show(after)}")
    print(f"written: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
