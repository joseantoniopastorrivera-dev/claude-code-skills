# exam-ready

Claude Code skill that prepares you for **one exam or subject**. It asks how the exam works, reads your course material, plans where to spend the time you have left, writes a study guide and then tutors you until the exam.

```text
   exam format  (weights, test penalty,
        |        paper or computer)
        v
   material folder --> inventory + weights
        |              (past exams first)
        v
   attack plan --------> you approve
        |
        v
   study guide: strategy, theory,
   question bank, practical recipes,
   cheat sheet, study plan
        |
        v
   tutoring: scored quizzes, guided
   practice, timed mock exam
```

## Installation

```text
/plugin install exam-ready --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## What you get

- **Strategy for tests that subtract:** a table of when to answer and when to leave blank, calculated from the number of options and the penalty (`scripts/blank_strategy.py`).
- **A study guide** with theory in tables, "test question" boxes, a question bank with reasoned solutions, step-by-step recipes and runnable support projects for the practical part, a cheat sheet and a study plan fitted to your pace.
- **A checked question bank:** `scripts/check_bank.py` verifies every question has its options and a reasoned solution, and warns when the right answers bunch on one letter; `scripts/shuffle_bank.py` spreads them.
- **A tutor:** quiz rounds scored like the real exam, guided practice where you write the code, and a timed mock exam.

It is not a defence guide for a graded practical: that is a different job.

## Use

Ask Claude Code something like "prepare me for the X exam on Friday, the material is in this folder". The skill asks the rest, draws the attack plan for you to approve and only then writes the guide.

## Scripts

| Script | What it does | Exit codes |
| --- | --- | --- |
| `blank_strategy.py --options 4 --penalty 1/3` | Strategy table in Markdown (`--lang es` or `en`) | 0 |
| `check_bank.py guide.md --options 4` | Checks the question bank | 0 ok, 1 warnings, 2 errors |
| `shuffle_bank.py guide.md --out new.md` | Reorders the options so the right answers spread evenly, and rewrites the solutions to match | 0 ok, 2 broken bank |

Tests: `python -m pytest tests`.

## Results

Tried on a real subject (Interface Development, 2nd year of DAM):

- A cold test by an agent with no prior context built the inventory, the attack plan, a 15-question bank that passed `check_bank.py` first time, and a Swing calculator that compiles and passes 7 automated tests.
- `check_bank.py` found that the right answer was "b" in 36 of the 60 questions of an existing guide; `shuffle_bank.py` spread them to 15 per letter.
- The guide printed through `styled-docs`: 9 pages, clickable table of contents, no broken links.

Forged again with `forge-skill` for 0.3.0:

| Check | Opus | Sonnet |
| --- | --- | --- |
| Execution evals, mean score with the skill (without) | 0.91 (0.08) | 0.97 (0.08) |
| Scenarios S-01 to S-03, three runs each | 9/9 | - |
| Real activation, working set | 18/18 | 18/18 |
| Real activation, held-out set | 12/12 | 12/12 |

Without the skill Claude writes a guide before it knows the format and never checks the bank. A closing rerun of `penalty-strategy` on Opus scored 1.00 in three of three.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop: pytest, real material, cold test and baseline scenarios | Pass |
| Linux (Ubuntu) | Cloud container: evals, scenarios and activation; GitHub Actions: pytest | Pass |
| macOS | GitHub Actions, launched by hand at the closing | Pass |

One logic for every system: the scripts use only the standard library, and the skill calls `python3` on Linux and macOS. The optional PDF depends on `styled-docs` finding OpenOffice 4, or LibreOffice when `AOO_PYTHON` and `AOO_PROGRAM` point at it.

## Requirements

- Python 3.10 or later (standard library only).
- Optional: `@firecrawl/anydoc` (via `npx`) to read PDFs and office files, and the `styled-docs` skill (or another PDF skill) to print the guide.

## Inside exam-ready

A walkthrough of the skill as if it were a repo, at the "colleague" level of the `explain-repo` skill: where things are, how to run them and what to touch to change something. Version 0.3.0 · 836 lines (skill, references, scripts and tests) · 31 tests.

### 1. Context

A student has an exam soon and a folder of messy material. The skill turns that into a plan, a guide and a tutor, aiming at the best mark in the time left.

| Version | What changed |
| --- | --- |
| 0.1.0 | Intake, material analysis, attack plan, study guide, tutoring; `blank_strategy.py`, `check_bank.py`, `shuffle_bank.py` |
| 0.2.0 | PDF through `styled-docs` (not delivered with broken links), final report, README completed |
| 0.3.0 | Forged with `forge-skill`: new description, "When to use" and "Verification" sections, execution evals, core-case scenario |

Run the checks:

```text
cd exam-ready
python -m pytest tests
python -I scripts/blank_strategy.py --options 4 --penalty 1/3
python -I scripts/check_bank.py <guide.md> --options 4
```

### 2. Architecture

```text
  SKILL.md  (6 steps + checklist, read every time)
     |
     +--> references/   read only when a step needs it
     |      intake.md       step 1: exam format
     |      material.md     step 2: inventory, weights
     |      attack-plan.md  step 3: the Unicode plan
     |      study-guide.md  step 4: guide structure
     |      tutor.md        step 5: quizzes, practice
     |
     +--> scripts/      exact calculations
     |      blank_strategy.py   when to leave blank
     |      check_bank.py <---- shuffle_bank.py
     |
     +--> other skills
            anydoc (read PDFs), styled-docs (PDF)
```

| To change… | Edit |
| --- | --- |
| What is asked about the exam | `references/intake.md` |
| How material is weighted | `references/material.md` (table "Classify each file") |
| How the plan looks | `references/attack-plan.md` |
| Sections of the guide or the bank format | `references/study-guide.md`, and `check_bank.py` if the format changes |
| How the tutor behaves | `references/tutor.md` |
| When a letter bias is reported | `MAX_RUN` and `SHARE_SLACK` at the top of `check_bank.py` |

Rule: the `SKILL.md` only holds what every exam needs; everything else goes down a level.

### 3. Walkthrough of a real case

The Interface Development exam: 40 % test (4 options, −0.33 per wrong answer) and 60 % Swing practical, 5 hours left.

```text
 student: "prepare me for DI, material in ./di"
   |
   | 1. intake ...... weights, penalty, PC, fast pace
   | 2. material .... 3 past exams (other format:
   |                  topics only), class exercises
   | 3. plan ........ 3 drawings --> student approves
   | 4. guide ....... blank_strategy -> strategy table
   |                  bank written -> check_bank = 0
   |                  calculator compiled and tested
   | 5. tutor ....... rounds of 10, missed ones again
   v 6. PDF ......... styled-docs, 0 broken links
```

### 4. Module by module

**`scripts/blank_strategy.py`** — the whole strategy is one formula:

```python
def gain(options, ruled_out, penalty):
    p = Fraction(1, options - ruled_out)
    return p, p - (1 - p) * penalty
```

`Fraction` keeps 1/3 exact, so a pure guess with 4 options and a 1/3 penalty gives exactly 0, not −0.0001. "0.33" and "33%" are read as 1/3, because that is what teachers mean.

**`scripts/check_bank.py`** — reads `**N.**` questions, `a)` options and the solutions table. Solution rows only count under a "Soluciones"/"Solutions" heading, so theory tables are not mistaken for answers. Exit 0 / 1 (letter bias) / 2 (broken bank).

**`scripts/shuffle_bank.py`** — picks, for each question, the least used letter that would not make three in a row, then moves the right option there:

```python
pool = [p for p in allowed
        if not (len(recent) >= MAX_RUN
                and all(r == p for r in recent[-MAX_RUN:]))] or allowed
low = min(counts[p] for p in pool)
return rng.choice([p for p in pool if counts[p] == low])
```

It also rewrites every `x)` inside the reasons, keeps "all of the above" in place, and always writes a new file. With `--seed` the result is repeatable.

Conventions: code and `SKILL.md` in English, the skill talks in the student's language; scripts run with `python -I` (`python3` on Linux) and force UTF-8 output for the Windows console.

### 5. Tests

`tests/test_scripts.py`: 31 tests (23 functions, some parametrised) for the three scripts — penalty parsing, strategy rules, bank errors and warnings, ignored code blocks, shuffling that keeps each answer's meaning. They build banks in memory and use `tmp_path` for files. Add new ones in the same file, one section per script.

The `SKILL.md` and references are checked by behaviour instead: three `claude plugin eval` cases in `evals/exam-ready/` (format first, penalty strategy, checked bank), three pressure scenarios in `evals/exam-ready-scenarios.md` and the activation queries in `evals/exam-ready-triggers*.json`.

### 6. Known limits

1. **The tutor's memory is the conversation.** Missed questions are kept by hand; a new session starts from zero. Fix: a script that stores them.
2. **Mock exams are written by hand.** Fix: a script that draws questions by topic weight and marks them.
3. **The PDF needs `styled-docs`**, and that needs OpenOffice. Without it, another PDF skill is used.
4. **Tutoring has no eval case.** Steps 1 to 4 are graded; the quiz rounds and the mock exam are not.

### 7. What to look at next

- Is the "colleague" pace right in `references/tutor.md`, or should the fast pace be the default for you?
- Should a past-exam question that appears in the bank be marked as such, so you know which ones are "real"?

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
