"""Expected score of answering a multiple-choice question versus leaving it blank.

For each number of options the student can rule out with certainty, prints the
chance of a right answer, the average gain of answering and what to do. The
result is a Markdown table ready to paste into a study guide.

Usage:
    python blank_strategy.py --options 4 --penalty 1/3
    python blank_strategy.py --options 5 --penalty 0.25 --blank-penalty 0 --lang en
"""
from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction

TEXT = {
    "es": {
        "head": "| Opciones descartadas | Probabilidad de acertar | Ganancia media al contestar | Qué hacer |",
        "known": "La sabes",
        "answer": "Contesta",
        "blank": "En blanco",
        "tie": "Da igual de media; mejor en blanco",
        "rule": "Regla: contesta si puedes descartar al menos {k} {word} con seguridad.",
        "word": ("opción", "opciones"),
        "rule_all": "Regla: contesta siempre, incluso sin descartar ninguna.",
        "rule_none": "Regla: contesta solo si la sabes; adivinar nunca compensa.",
        "eat": "Cada {n} fallos se comen un acierto.",
    },
    "en": {
        "head": "| Options ruled out | Chance of being right | Average gain if you answer | What to do |",
        "known": "You know it",
        "answer": "Answer",
        "blank": "Leave blank",
        "tie": "Even on average; leave blank",
        "rule": "Rule: answer if you can rule out at least {k} {word} for sure.",
        "word": ("option", "options"),
        "rule_all": "Rule: always answer, even without ruling anything out.",
        "rule_none": "Rule: answer only when you know it; guessing never pays.",
        "eat": "Every {n} wrong answers cancel one right answer.",
    },
}


def parse_number(text: str) -> Fraction:
    """Accept 0.33, 0,33, 1/3 or 33%. 0.33, 0.3333 or 33.3% are read as 1/3 (how teachers write it)."""
    raw = text.strip().replace(",", ".")
    try:
        if raw.endswith("%"):
            value = Fraction(raw[:-1]) / 100
        else:
            value = Fraction(raw)
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(f"not a number: {text!r} (use 0.33, 1/3 or 33%)")
    if value < 0:
        raise argparse.ArgumentTypeError(f"must be zero or positive: {text!r}")
    if re.fullmatch(r"0?\.33+|33(\.3+)?\s*%", raw):
        value = Fraction(1, 3)
    return value


def gain(options: int, ruled_out: int, penalty: Fraction) -> tuple[Fraction, Fraction]:
    """Chance of being right and average gain of answering, in question points."""
    p = Fraction(1, options - ruled_out)
    return p, p - (1 - p) * penalty


def fmt(value: Fraction, lang: str) -> str:
    text = f"{float(value):+.2f}" if value else "0"
    return text.replace(".", ",") if lang == "es" else text


def build_table(options: int, penalty: Fraction, blank_penalty: Fraction, lang: str) -> str:
    t = TEXT[lang]
    rows = [t["head"], "|---|---|---|---|"]
    min_answer = None
    for k in range(options - 1):
        p, g = gain(options, k, penalty)
        edge = g + blank_penalty  # compared with leaving it blank
        if edge > 0:
            verdict = t["answer"]
            min_answer = k if min_answer is None else min_answer
        elif edge == 0:
            verdict = t["tie"]
        else:
            verdict = t["blank"]
        rows.append(f"| {k} | 1/{options - k} | **{fmt(g, lang)}** | {verdict} |")
    rows.append(f"| {t['known']} | 1 | **+1** | {t['answer']} |")
    if min_answer == 0:
        rule = t["rule_all"]
    elif min_answer is None:
        rule = t["rule_none"]
    else:
        rule = t["rule"].format(k=min_answer, word=t["word"][min_answer != 1])
    lines = ["\n".join(rows), "", rule]
    if penalty > 0:
        n = 1 / penalty
        lines.append(t["eat"].format(n=n.numerator if n.denominator == 1 else f"{float(n):.1f}"))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--options", type=int, required=True, help="options per question (2 or more)")
    parser.add_argument("--penalty", type=parse_number, required=True,
                        help="points lost per wrong answer, as a share of the question: 0.33, 1/3, 25%%")
    parser.add_argument("--blank-penalty", type=parse_number, default=Fraction(0),
                        help="points lost for a blank answer (default 0)")
    parser.add_argument("--lang", choices=sorted(TEXT), default="es", help="language of the table")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    if args.options < 2:
        parser.error("--options must be 2 or more")
    print(build_table(args.options, args.penalty, args.blank_penalty, args.lang))
    return 0


if __name__ == "__main__":
    sys.exit(main())
