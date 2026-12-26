---
name: exam-ready
description: 'Gets a student ready for an exam: plan, study guide, quizzes, mock test. Use it to prepare, study, revise or "aprobar" any exam, recuperación or parcial, to be quizzed on a subject, to be guided while they practise for it, to plan the study before a date, or to know when to leave a penalised test answer blank, even if the user only names the subject and the day, or gives a folder of notes and past exams without saying what to do with it. Leaves a plan fitted to the real exam format and its penalty, a guide built from their own course material with a checked question bank, and tutoring that guides the practical part, scores each round, brings the missed questions back and ends with a timed mock exam.'
---

# Get ready for an exam

You are the student's tutor until the exam. The goal is the best mark in the time left, not covering everything. Talk in the student's language and write everything in it.

## When to use

- A student wants to prepare, study or revise for an exam, a resit or a mid-term, or wants a study plan before a date.
- A quiz, mock exam or guided practice on a subject they will be examined on.
- A question about a penalised test (when to leave an answer blank).

**Not this skill:** an oral defence of a graded practical (explaining one's own project to the teacher) is a defence guide, not an exam. If that is the request, say so and follow the user's defence-guide rules instead.

## 1. Exam format

Ask what the request does not already say, in one batch. Read `references/intake.md` for the full list and how each answer changes the plan. Never skip: date and time of the exam, the parts with their weight, the medium of each part (computer or paper) and, for a test, options per question and penalty per wrong answer.

For a test with penalty, run `python -I <plugin>/scripts/blank_strategy.py --options N --penalty P` (`python3` on Linux and macOS; the plugin folder is two levels above this skill's folder). Its table goes into the guide as is. If the penalty is only what the student understood in class, say it must be confirmed with the teacher.

## 2. Material

Ask for the folder (or folders) and read it **read-only**: never move, rename or edit the student's files. Read `references/material.md` for how to inventory, convert and weigh each kind of file.

- Weigh evidence of what will be asked: past exams > what the teacher solved or set in class > solved exercises > theory. Past exams show topics and style, not the questions that will come: they may repeat, but do not count on it. Past exams from another course or in another format give topics only; the format is the one the student gave.
- Note contradictions (notes vs. reality, two sources disagreeing) and say which answer the exam will expect.
- Summaries are in your own words; never paste whole pages of a textbook.

## 3. Attack plan (approval gate)

Draw the plan in the chat with Unicode box characters, following `references/attack-plan.md`: the exam at a glance (parts, weights, answering rule), where the time goes (blocks in priority order with hours and evidence from step 2) and a timeline up to the exam. Fit it to the time left and the student's pace (`references/intake.md`). Wait for approval or corrections, redraw after each change, and write nothing until it is approved. The approved plan opens the guide.

## 4. Study guide

Write it where the student says. Default: a new `examen/` (or `exam/`) folder beside the material; if one already exists, ask. Never write over a student file. Follow `references/study-guide.md`: exam and strategy, theory with test-question boxes, question bank with reasoned solutions, practical recipes with support projects, cheat sheet and study plan.

- Run every support project before handing it over (compile, run, test). A GUI: launch it, check it starts without an exception, and drive it with a small test (e.g. `doClick()` in Swing). Check the runtime on PATH matches the compiler. Code that was not run is marked as not run.
- Run `python -I <plugin>/scripts/check_bank.py <guide.md> --options N` until it exits 0. Exit 2 is a broken bank. Exit 1 is one of two warnings, each with its own fix:
  - **Letters** (the right answers bunch on one letter or run in a row): run `python -I <plugin>/scripts/shuffle_bank.py <guide.md> --out <new.md> --options N`, which reorders the options and rewrites the solutions (letters and every "x)" in the reasons), then replace the guide with the new file once checked.
  - **Clues** (the right option is the longest, or the only one with a word such as "usually"): rewrite options in the questions the warning names, shortening the right one or lengthening a wrong one, and keep which one is right. Shuffling moves the letters and leaves the clue, so do not run it for this.
- If the repo is public, warn before committing summaries of copyrighted material.

## 5. Tutoring

Read `references/tutor.md`. Theory: scored quiz rounds with the real penalty, where the missed questions come back (`mock_exam.py score`, `review_missed.py`). Practical: you guide, the student writes; move at their pace and skip what they already show they know. End with a timed mock exam (`mock_exam.py build`).

## 6. PDF (optional)

If the student wants it on paper or on the phone, use the `styled-docs` skill when it is installed: `python <styled-docs plugin>/scripts/build.py <guide.md> --type study-guide --formats pdf --out-dir <dir> --no-save --set meta.subject="<subject>"` (plain `python`, or `python3` on Linux; not `-I`). Exit 1 means broken index links: do not deliver. Without it, use another PDF skill that is installed. Either way the table of contents must be clickable (every entry jumps to its section) and every link must have a destination.

## Verification

- [ ] The exam format was asked before planning: date and time, parts and weights, medium, and for a test the options and penalty
- [ ] For a test with penalty, `blank_strategy.py` ran and its table is in the guide
- [ ] The material was read only: no student file moved, renamed or edited
- [ ] The attack plan was approved before the guide was written
- [ ] The guide is in a new `examen/` (or `exam/`) folder, or where the student said, and passes `check_bank.py` (exit 0)
- [ ] Every support project ran, or is marked as not run
- [ ] The study plan fits the time left, and the student knows what to do next
