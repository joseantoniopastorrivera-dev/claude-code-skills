"""Shuffles the options of a question bank so the right answers spread evenly.

Reads a study guide in the format of check_bank.py, reorders each question's
options so every letter is right about equally often with no long runs, and
rewrites the solutions table to match: the answer letter and every "x)" or
"la x", "option x"… mentioned in the reason. An option moves whole, with its
extra lines and code. Options such as "all of the above" or "todas las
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
# "a", "e" and "o" are also words: alone they only count before punctuation or a few verbs
LETTER = r"[*`\"'«“]*(?:[b-df-np-z]\b|[aeo]\b(?=[*`\"'»”]*\s*(?:[.,;:)!?]|$|(?:es|era|no|is|was|y|o|and|or)\b)))[*`\"'»”]*"
LETTER_REF = re.compile(r"\b[a-z]\)|\b(?i:la|opción|letra|respuesta|option|letter|answer)\s+"
                        rf"{LETTER}(?:(?:,\s*|\s+(?:y|o|and|or)\s+){LETTER})*")
SOLUTION_CELL = re.compile(r"^(\s*\|\s*\d+\s*\|\s*\**)([a-zA-Z])")
MAX_RUN = 2  # never put the same right letter more than twice in a row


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
    questions, solutions = cb.layout(text)
    rng = random.Random(seed)
    letters = [chr(97 + i) for i in range(n_options)]
    before, after, recent = Counter(), Counter(), []

    for number in sorted(questions):
        spans = questions[number].options
        texts = [cb.OPTION.match(lines[a].strip()).group(2) for a, _ in spans]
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

        moved: list[str] = []
        for new_pos, (start, end) in enumerate(spans):
            old_start, old_end = spans[order[new_pos]]
            indent = lines[start][: len(lines[start]) - len(lines[start].lstrip())]
            gap_end = spans[new_pos + 1][0] if new_pos + 1 < len(spans) else end
            moved += [f"{indent}{letters[new_pos]}) {texts[order[new_pos]]}", *lines[old_start + 1:old_end],
                      *lines[end:gap_end]]
        lines[spans[0][0]:spans[-1][1]] = moved  # same number of lines, so the other ranges still hold
        new_letter = {letters[old]: letters[new] for new, old in enumerate(order)}
        row = SOLUTION_CELL.sub(lambda m: m.group(1) + letters[target], sol_line, count=1)
        cells = row.split("|")
        # cells: ['', ' N ', ' x ', ' reason ', ''] -> remap the letters only inside the reason
        cells[3] = LETTER_REF.sub(lambda ref: re.sub(r"\b[a-z]\b", lambda m: new_letter.get(m[0], m[0]), ref[0]), cells[3])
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
        if args.out.exists():
            raise ValueError(f"{args.out} already exists: choose another --out")
        result, before, after = shuffle(args.guide.read_text(encoding="utf-8-sig"), args.options, args.seed)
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
