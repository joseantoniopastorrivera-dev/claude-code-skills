"""Keeps the list of missed questions and says which ones come back in each round.

A question missed or left blank comes back in the next round. After one right
answer it comes back two rounds later; after a second one in a row it leaves the
list. The file keeps question numbers, never letters: shuffle_bank.py moves them.

Usage (after each round, with the numbers of the questions asked in it):
    python review_missed.py fallos.md --round 2 --right 3,8 --wrong 5 --blank 6

Exit codes: 0 saved, 2 wrong input or a damaged file (nothing is written).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TITLE = "# Preguntas falladas"
LAST = re.compile(r"^Última ronda: (\d+)$")
HEAD = ["| Nº | Aciertos seguidos | Vuelve en la ronda |", "|---|---|---|"]
ROW = re.compile(r"^\| (\d+) \| ([01]) \| (\d+) \|$")
RIGHT_TO_LEAVE = 2


def read(text: str) -> tuple[int, dict[int, tuple[int, int]]]:
    """Last round and {question: (right answers in a row, round it comes back)}."""
    last, missed = None, {}
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line == TITLE or line in HEAD:
            continue
        if last is None and (m := LAST.match(line)):
            last = int(m.group(1))
        elif (m := ROW.match(line)) and int(m.group(1)) not in missed:
            missed[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
        else:
            raise ValueError(f"line {lineno} is not as this script wrote it: {line!r}")
    if last is None:
        raise ValueError("the line with the last round is missing")
    return last, missed


def write(last: int, missed: dict[int, tuple[int, int]]) -> str:
    rows = [f"| {n} | {streak} | {due} |" for n, (streak, due) in sorted(missed.items())]
    return "\n".join([TITLE, "", f"Última ronda: {last}", "", *HEAD, *rows, ""])


def update(missed: dict[int, tuple[int, int]], number: int, right: set[int], failed: set[int]) -> None:
    for n in failed:
        missed[n] = (0, number + 1)
    for n in right & missed.keys():
        streak = missed[n][0] + 1
        if streak == RIGHT_TO_LEAVE:
            del missed[n]
        else:
            missed[n] = (streak, number + 2)


def numbers(text: str) -> set[int]:
    try:
        return {int(x) for x in text.split(",") if x.strip()}
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a list of question numbers: {text!r} (use 3,8)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path, help="Markdown file with the list; created if it does not exist")
    parser.add_argument("--round", type=int, required=True, help="number of the round just finished")
    for name in ("right", "wrong", "blank"):
        parser.add_argument(f"--{name}", type=numbers, default=set(), help="question numbers, e.g. 3,8")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    try:
        twice = args.right & args.wrong | args.right & args.blank | args.wrong & args.blank
        if twice:
            raise ValueError(f"in two lists at once: {', '.join(map(str, sorted(twice)))}")
        last, missed = read(args.file.read_text(encoding="utf-8-sig")) if args.file.exists() else (0, {})
        if args.round <= last:
            raise ValueError(f"round {args.round} is already saved; the last one is round {last}")
    except ValueError as exc:
        print(f"ERROR   {args.file}: {exc}")
        return 2
    update(missed, args.round, args.right, args.wrong | args.blank)
    args.file.write_text(write(args.round, missed), encoding="utf-8", newline="\n")
    due = [str(n) for n, (_, back) in sorted(missed.items()) if back <= args.round + 1]
    print(f"to ask again in round {args.round + 1}: {', '.join(due) or 'none'}")
    print(f"still on the list: {len(missed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
