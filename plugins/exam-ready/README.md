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
- **A checked question bank:** `scripts/check_bank.py` verifies every question has its options and a reasoned solution, and warns when the right answers bunch on one letter or when the right option gives itself away by its length or its wording; `scripts/shuffle_bank.py` spreads the letters.
- **A tutor:** quiz rounds scored like the real exam, guided practice where you write the code, and a timed mock exam drawn from the bank.
- **A list of missed questions:** with your permission, a file remembers what you missed or left blank and says which questions come back in each round, also in a new session (`scripts/review_missed.py`).

It does not write defence guides for graded practicals.

## Use

Ask Claude Code something like "prepare me for the X exam on Friday, the material is in this folder". The skill asks the rest, draws the attack plan for you to approve and only then writes the guide.

## Scripts

| Script | What it does | Exit codes |
| --- | --- | --- |
| `blank_strategy.py --options 4 --penalty 1/3` | Strategy table in Markdown (`--lang es` or `en`) | 0 |
| `check_bank.py guide.md --options 4` | Checks the question bank and warns about bunched letters and about clues | 0 ok, 1 warnings, 2 errors |
| `shuffle_bank.py guide.md --out new.md` | Reorders the options so the right answers spread evenly, and rewrites the solutions to match | 0 ok, 2 broken bank or `--out` already exists |
| `mock_exam.py build guide.md --out mock.md --questions 20` | Draws a mock test from the bank by block (`--weights "A=60,B=40"`) and writes its key in a separate file | 0 ok, 2 wrong input |
| `mock_exam.py score mock-clave.md --answers "1b 2- 3c" --penalty 1/3` | Marks a mock with its key, or a round with the guide | 0 ok, 2 wrong input |
| `review_missed.py fallos.md --round 2 --right 3,8 --wrong 5 --blank 6` | Saves the missed questions and says which ones to ask next | 0 ok, 2 wrong input |

No script writes over a file of yours: `shuffle_bank.py` and `mock_exam.py` stop if the output exists, and `review_missed.py` updates only a list that it wrote itself.

Tests: `python -m pytest tests`.

## Results

Tried on a real subject (Interface Development, 2nd year of DAM):

- A cold test by an agent with no prior context built the inventory, the attack plan, a 15-question bank that passed `check_bank.py` first time, and a Swing calculator that compiles and passes 7 automated tests.
- `check_bank.py` found that the right answer was "b" in 36 of the 60 questions of an existing guide; `shuffle_bank.py` spread them to 15 per letter.
- The guide printed through `styled-docs`: 9 pages, clickable table of contents, no broken links.

Measured for 0.4.0 with Claude Opus 5.6 and Claude Sonnet 5.6. The baseline is 0.3.0, run on the same cases and queries:

| Check | Opus, 0.3.0 | Opus, 0.4.0 | Sonnet, 0.3.0 | Sonnet, 0.4.0 |
| --- | --- | --- | --- | --- |
| Execution eval (4 cases, 1 run each) | 1.00 | 1.00 | 1.00 | 1.00 |
| Same cases without the plugin | 0.53 | 0.43 | 0.34 | 0.43 |
| Activation, tuning set (20 queries, 1 run each) | 20/20 | 20/20 | 19/20 | 20/20 |
| Activation, held-out set (12 queries, run once) | not run | 12/12 | not run | 12/12 |
| Scenarios S-01 to S-04 (3 runs each) | 4/4 | 4/4 | 4/4 | 4/4 |

- These figures show that 0.4.0 breaks nothing. They do not show a better agent, because 0.3.0 already scored almost everything.
- The gain is in the scripts, and their tests prove it: the 16 test cases for the faults of 0.3.0 failed before the fixes. Shuffling 3,000 random banks and drawing mock exams from them changed the text of no right answer.
- A broken grader gave `bank-checked` 0.83 in the first 0.3.0 runs. That case ran again with the grader fixed; the 0.3.0 row uses the new score, and its row without the plugin keeps the old one.
- On the real bank of 60 questions, the right option is the longest in 28. `check_bank.py` now warns about it.
- Activation ran with the full list of skills, not with the shortened one that Claude Code shows when many are installed.
- After these runs, `shuffle_bank.py` learned to stop when `--out` names an existing file. Unit tests cover that change; the evals did not run again.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop: pytest, a real question bank, scenarios and activation; GitHub Actions: pytest | Pass |
| Linux (Ubuntu) | GitHub Actions: pytest and execution evals | Pass |
| macOS | GitHub Actions, launched by hand at the closing | Pass |

One logic for every system: the scripts use only the standard library, and the skill calls `python3` on Linux and macOS. The optional PDF depends on `styled-docs` finding OpenOffice 4, or LibreOffice when `AOO_PYTHON` and `AOO_PROGRAM` point at it.

## Requirements

- Python 3.10 or later (standard library only).
- Optional: `@firecrawl/anydoc` (via `npx`) to read PDFs and office files, and the `styled-docs` skill (or another PDF skill) to print the guide.

## Inside exam-ready

A walkthrough of the skill as if it were a repo, at the "colleague" level of the `explain-repo` skill: where things are, how to run them and what to touch to change something. Version 0.4.0 · 1,708 lines (skill, references, scripts and tests) · 142 tests.

### 1. Context

A student has an exam soon and a folder of messy material. The skill turns that into a plan, a guide and a tutor, aiming at the best mark in the time left.

| Version | What changed |
| --- | --- |
| 0.1.0 | Intake, material analysis, attack plan, study guide, tutoring; `blank_strategy.py`, `check_bank.py`, `shuffle_bank.py` |
| 0.2.0 | PDF through `styled-docs` (not delivered with broken links), final report, README completed |
| 0.3.0 | Forged with `forge-skill`: new description, "When to use" and "Verification" sections, execution evals, core-case scenario |
| 0.4.0 | `mock_exam.py` and `review_missed.py`, warnings about clues, seven faults of 0.3.0 fixed, no script overwrites an existing file, new description |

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
     |            ^---------- mock_exam.py
     |      review_missed.py    what to ask again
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
| When a clue is reported | `MIN_FOR_LENGTH`, `MIN_FOR_HEDGE` and `HEDGE`, in the same place |
| When a missed question comes back | `update()` in `review_missed.py` |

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
   |                  mock_exam -> timed mock
   v 6. PDF ......... styled-docs, 0 broken links
```

### 4. Module by module

**`scripts/blank_strategy.py`** computes the whole strategy with one formula:

```python
def gain(options, ruled_out, penalty):
    p = Fraction(1, options - ruled_out)
    return p, p - (1 - p) * penalty
```

`Fraction` keeps 1/3 exact, so a pure guess with 4 options and a 1/3 penalty gives exactly 0, not −0.0001. "0.33" and "33%" are read as 1/3, because that is what teachers mean.

**`scripts/check_bank.py`** reads `**N.**` questions, `a)` options and the solutions table. Solution rows only count under a "Soluciones"/"Solutions" heading, so theory tables are not mistaken for answers. Exit 0 / 1 (letter bias or clues) / 2 (broken bank). `layout()` gives the block and the lines of each question, and the other scripts use it to move or copy a question whole.

**`scripts/shuffle_bank.py`** picks, for each question, the least used letter that would not make three in a row, then moves the right option there:

```python
pool = [p for p in allowed
        if not (len(recent) >= MAX_RUN
                and all(r == p for r in recent[-MAX_RUN:]))] or allowed
low = min(counts[p] for p in pool)
return rng.choice([p for p in pool if counts[p] == low])
```

It also rewrites every `x)` and "option x" inside the reasons, moves the extra lines and code of an option with it, keeps "all of the above" in place, and always writes a new file. With `--seed` the result is repeatable.

**`scripts/mock_exam.py`** shares the questions out among the blocks by largest remainder, shuffles them with `shuffle_bank.py` and writes two files: the test and its key. The key keeps the number that each question has in the bank, so `score` prints the numbers `review_missed.py` needs. With a key, a missing answer is a blank; with the guide, only the answered questions count.

**`scripts/review_missed.py`** brings a missed or blank question back in the next round, and again two rounds after the first right answer. Two right answers in a row take it off the list. It stores numbers and no letters, because shuffling moves the letters.

Conventions: code and `SKILL.md` in English, the skill talks in the student's language; scripts run with `python -I` (`python3` on Linux) and force UTF-8 output for the Windows console.

### 5. Tests

142 tests (70 functions, some parametrised) in four files: `test_scripts.py` (strategy, bank checks and shuffling), `test_clues.py`, `test_mock_exam.py` and `test_review_missed.py`. They build banks in memory and use `tmp_path` for files. Add new ones to the file of their script.

The `SKILL.md` and references are checked by behaviour instead: four `claude plugin eval` cases in `evals/exam-ready/` (format first, penalty strategy, checked bank, scored tutoring round), four scenarios in `evals/exam-ready-scenarios.md` and the activation queries in `evals/exam-ready-triggers*.json`.

### 6. Known limits

1. **The PDF needs `styled-docs`**, and that needs OpenOffice. Without it, another PDF skill is used.
2. **No eval case checks that the agent runs `mock_exam.py` or `review_missed.py`.** The tutoring case grades the mark and the missed questions, however the agent gets them.
3. **The warning about words such as "usually" is not calibrated.** The real bank has only two cases.
4. **A bare letter in a reason may stay old after shuffling.** The script updates `b)` and forms such as "option b" or "la b"; write `b)`, as `references/study-guide.md` asks.
5. **`fallos.md` and the `-clave.md` suffix are in Spanish** in any language.
6. **`review_missed.py` rejects a list written by hand** and leaves it as it was.
7. **`score` with a key does not notice an option that does not exist.** "1z" counts as wrong.

### 7. What to look at next

- Is the "colleague" pace right in `references/tutor.md`, or should the fast pace be the default for you?
- Should a past-exam question that appears in the bank be marked as such, so you know which ones are "real"?

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
