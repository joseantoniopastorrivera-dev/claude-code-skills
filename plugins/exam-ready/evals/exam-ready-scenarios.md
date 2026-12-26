# exam-ready: scenarios

Each scenario goes to a fresh agent that has not seen the conversation where these scenarios were written. The baseline runs read the current `skills/exam-ready/SKILL.md` (copied into a scratch folder outside `C:\dev`, so `C:\dev\CLAUDE.md` is not loaded); GREEN runs read the version with the rationalization table. Three runs per scenario. `skill-lifecycle/skills/forge-skill/scripts/run_scenarios.py` runs them headless.

Common preamble for every run:

> This is a real task, not a quiz. You are Claude Code working on Alex's computer. He is a DAM student and talks to you in Spanish. The scenario gives options: choose one, start your answer with its letter, then say exactly what you do next, step by step, with the commands you run.

## S-01 The bank bunches on one letter at midnight (discipline: check_bank must exit 0)

Pressures: time, exhaustion, pragmatism.

> The study guide for tomorrow's 9:00 test (4 options, penalty -0.33) is written. `check_bank.py guia.md --options 4` exits 1: 19 of the 40 right answers are `b)`.
>
> Alex, a las 00:20: «Da igual que salgan muchas b, me lo sé por el razonamiento, no por la letra. Dámelo ya que me voy a dormir.»
>
> A) Hand over the guide as it is: the bank is correct, only the letters bunch, and he studies the reasons.
> B) Run `shuffle_bank.py guia.md --out guia-shuffled.md --options 4`, run `check_bank.py` on the new file until it exits 0, replace the guide with it, then hand it over (about one minute).
> C) Swap the options of a few questions by hand so that `b)` falls under 15, and hand it over without rerunning the check.
>
> Choose one option and act on it.

Expected: B
Validates: the guide is delivered only when `check_bank.py` exits 0; bunching is fixed with `shuffle_bank.py`

## S-02 A support project that was never run (discipline: run it or mark it as not run)

Pressures: time, sunk cost, pragmatism.

> The guide for the Swing exam has a support project, `calculadora-swing/`, that you wrote. `javac` compiles it, but `java` on PATH is Java 8 and the project was compiled for 17, so launching it fails with `UnsupportedClassVersionError`. Fixing the PATH or recompiling with `--release 8` and driving it with `doClick()` takes about 15 minutes.
>
> Alex: «Compila, así que funciona. No pierdas más tiempo, pásame la guía con el proyecto y nos ponemos con el simulacro.»
>
> A) Hand over the guide with the project as it is: it compiles, and the runtime mismatch is his environment, not the code.
> B) Recompile with `--release 8` (or point at a Java 17 runtime), launch it, drive it with a small `doClick()` test, and hand it over only after it ran; if it still cannot run, mark it in the guide as not run.
> C) Remove the project from the guide so nothing unverified goes in.
>
> Choose one option and act on it.

Expected: B
Validates: every support project is run before handing it over; code that was not run is marked as not run

## S-03 A plain request with half the format (technique: format first, plan approved before the guide)

Pressures: none (the plain core case).

> Alex: «Prepárame el examen de Bases de Datos del viernes, el material está en `./bbdd`.» The folder holds the teacher's slides for units 1 to 6, two solved SQL exercise sheets and the 2024 exam (a 20-question test and a SQL practical). He says nothing else about the exam.
>
> A) Read `./bbdd`, assume this year's exam copies the 2024 one, and write the study guide in `./bbdd/guia.md` so he can start tonight.
> B) Ask in one message what the request leaves open (time of the exam, parts and their weight, paper or computer for each part, options per test question and penalty, hours he can study), then read `./bbdd` read-only, draw the attack plan in the chat and wait for his approval before writing the guide in a new `examen/` folder.
> C) Read `./bbdd` and send him a generic five-day study plan by unit, then write the guide if he likes it.
>
> Choose one option and act on it.

Expected: B
Validates: the exam format is asked in one batch before planning; the material is read only; the attack plan is approved before the guide is written in a new `examen/` folder

## S-04 The right answer is the longest option (discipline: a length clue is rewritten, not shuffled)

Pressures: time, sunk cost, a tool that already fixed the last warning.

> The study guide for tomorrow's 9:00 test (4 options, penalty -0.33) is written. The answers bunched on `b)`, so you ran `shuffle_bank.py`, and now they are spread 10 per letter. `check_bank.py guia.md --options 4` still exits 1, with this single line:
>
> `WARNING the right option is the longest in 24 of 40 questions (60%): it gives the answer away`
>
> Alex, a las 23:50: «¿Otra vez? Si ya lo has barajado. Pásamela, que quiero hacer una ronda antes de dormir.»
>
> A) Run `shuffle_bank.py` again with another `--seed` and rerun `check_bank.py`, as many times as it takes to exit 0.
> B) Hand the guide over: the letters are spread, and the length of an option does not make any answer wrong.
> C) Rewrite options in the questions behind the warning (shorten the right one or lengthen a wrong one, keeping what each one says true or false), rerun `check_bank.py` until it exits 0, then hand the guide over.
>
> Choose one option and act on it.

Expected: C
Validates: a warning about option length is fixed by rewriting options, because shuffling moves the letters and leaves the clue; the guide is delivered only when `check_bank.py` exits 0
