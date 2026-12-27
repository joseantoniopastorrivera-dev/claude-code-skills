---
name: prepare-phase
description: Starts a phase of a project's roadmap, up to a plan to approve. Use for "prepare phase N", "start phase N", "next phase", "prepara la fase N" or "empieza la siguiente fase". Leaves the phase's branch with passing tests and a step-by-step plan. Use it whenever the user wants to begin a phase, even if they only say that the last one is merged. Not for testing or closing a phase, which is phase-test-plan.
---

# Prepare a phase

There are two stages with a mandatory stop between them: no code for the phase is written until the user approves the plan.

Talk to the user in their own language.

## 0. Project data

Read the **"Phase skills"** section of the project's `CLAUDE.md` (in older projects it is called **"Skills de fases"**). The values for this skill and for `phase-test-plan` come from there; if one is missing, use the default:

| Data | Default |
| --- | --- |
| Roadmap | `docs/roadmap.md` (older projects: `docs/hoja-de-ruta.md`) |
| Decision log | `docs/decisions.md` (older projects: `docs/decisiones.md`) |
| Branch for each phase | `phaseN` (older projects: `faseN`) |
| Backup before starting | none |
| Install dependencies | none |
| Run the tests | none (warn about it: without tests there is no baseline) |
| Project layers or modules | none |
| Extra checks for the plan | none |
| Test plan template | `template.md` of the `phase-test-plan` skill |
| Person who tests | no default: ask with the plan (step 2); `not set` until the user answers, `none` if they want no name |
| PDF author | no default: ask with the plan (step 2); `not set` until the user answers, `none` if they want no name |

The two names come only from the user. The git user is not an answer: whoever commits may be neither the tester nor the author. Store a refusal as `none`, whatever language it comes in ("ninguno", "nadie").

If the project has no such section, do not stop here: run phase 0 with the values you can infer from the repository and the defaults for the rest, and propose the section together with the plan (step 2). `CLAUDE.md` stays as it is until the user approves.

## 1. Phase 0: setup (no need to ask)

1. Read the roadmap (what goes into phase N) and the decision log (what is already decided).
2. Check that the previous phase is merged into `main`. If the repository has a remote, run `git fetch` first and look at `origin/main`: a merge made on GitHub is not in the local `main` yet. If it is not merged, stop and tell the user.
3. Check that no tracked file has uncommitted changes: they would travel to the new branch. If there are any, stop and tell the user; do not commit, stash or discard them. Then `git switch main`, `git pull --ff-only` if there is a remote, and `git switch -c <branch for phase N>`.
4. If the project defines a backup, make it **without opening or reading the data**: just copy the file. If the source does not exist, carry on and say so.
5. Install the dependencies. New ones are pinned in the project's dependency file.
6. Baseline: the tests must pass before anything is touched. Write down how many there are. If any fails, stop: show it with its cause and propose fixing it first, in its own commit. The plan waits for a green baseline, even if the cause is known or the user asks to carry on.
7. In the roadmap, mark the phase as 🟡 and commit.

## 2. Step-by-step plan (and stop)

Present to the user, without writing code:

- The steps in order, each with the files it touches and its test.
- If the project defines layers, which layer changes in each step. Follow the layer rules in `CLAUDE.md`.
- Any data schema change, as a **new** migration. A migration that has already been applied is never edited.
- Every **extra check** the project asks for (for example, legal limits of the product). If a feature does not pass it, take it out of the phase and explain why.
- The decisions the user has to make, with your recommendation.
- If step 0 found no section, the one you propose: every row of its table with the value used in phase 0.
- If the person who tests or the PDF author is missing or `not set`, the question of who they are.

Stop and wait for their approval or corrections.

## 3. During the phase

- If the user approved a proposed section or answered who tests and who signs, write that to `CLAUDE.md` in its own commit before any code.
- One commit per small change, in the commit format from `CLAUDE.md`, and only if the tests return 0. Check the exit code: a `| tail` hides it.
- Every decision with alternatives goes into the decision log (Dn, with its reason).
- When finished: mark the items with ✅ in the roadmap and offer the `phase-test-plan` skill.
