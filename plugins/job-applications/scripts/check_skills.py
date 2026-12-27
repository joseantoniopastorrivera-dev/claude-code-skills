"""Warns about words in the skills of a tailored CV that the master profile does not back.

Usage:
    python -X utf8 check_skills.py master-profile.md cv.md

It reads the skills section of the CV (a "## " heading with "Skills",
"Habilidades", "Competencias", "Languages" or "Idiomas") line by line, and prints:

    MISSING  <words>  words of that line the profile never uses
    CHECK    <name>   a name the profile uses only outside its own skills
                      section, with that line: it may be a project that proves
                      the skill or a plan to learn it

Exit code: 0 nothing to report, 1 something to review, 2 a file has no skills
section. It compares words, so a group label ("Tools") or a translation
("English" for "Inglés") is reported too: a warning is a question, not a verdict.
"""

import re
import sys
import unicodedata
from pathlib import Path

HEADING = re.compile(r"^(#{2,6})\s+(.*)")
SKILLS = re.compile(r"skill|habilidad|competencia|language|idioma")
WORD = re.compile(r"\.?\w[\w#+.]*")  # keeps C#, C++, .NET and Node.js whole
# Words that name no skill. "Advanced" is not here: raising a level is worth a warning.
FILLER = set("""a al con de del e el en la las los nivel o para por un una y
and at for from in level of on or the to using with basic basics basico basica""".split())


def plain(word: str) -> str:
    """Lowercase and without accents or a final full stop."""
    decomposed = unicodedata.normalize("NFKD", word.rstrip(".").casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def words(line: str) -> dict[str, str]:
    """The words of a line that may name a skill, as {plain form: as written}."""
    found = {plain(w): w.rstrip(".") for w in WORD.findall(line)}
    return {key: w for key, w in found.items() if key not in FILLER}


def skills_section(markdown: str) -> list[str]:
    """The lines under every skills heading, up to the next heading of its level."""
    lines, level = [], 0
    for line in markdown.splitlines():
        heading = HEADING.match(line)
        if heading and (not level or len(heading[1]) <= level):
            level = len(heading[1]) if SKILLS.search(plain(heading[2])) else 0
        elif level and not heading and line.strip():
            lines.append(line.strip())
    return lines


def compare(profile: str, cv: str) -> list[str]:
    """The warnings for a CV, one per line to review."""
    listed = {w for line in skills_section(profile) for w in words(line)}
    used: dict[str, str] = {}  # word -> first line of the profile with it
    for line in profile.splitlines():
        for word in words(line):
            used.setdefault(word, line.strip())
    warnings = []
    for line in skills_section(cv):
        found = words(line)
        missing = [w for key, w in found.items() if key not in used]
        if missing:
            warnings.append(f"MISSING  {', '.join(missing)}  <- {line}")
        # Only what looks like a name: the profile also shares plain words with the CV.
        warnings += [f"CHECK    {w}  <- profile: {used[key]}" for key, w in found.items()
                     if key in used and key not in listed and w != w.lower()]
    return warnings


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    texts = [Path(a).read_text(encoding="utf-8-sig") for a in sys.argv[1:]]
    for path, text in zip(sys.argv[1:], texts):
        if not skills_section(text):
            print(f"{path}: no skills section to compare", file=sys.stderr)
            return 2
    warnings = compare(*texts)
    print("\n".join(warnings) or "The profile backs every skill in the CV.")
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
