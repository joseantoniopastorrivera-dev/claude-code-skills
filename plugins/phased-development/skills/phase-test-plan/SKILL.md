---
name: phase-test-plan
description: Writes the printable test plan of a roadmap phase and files its failures as issues. Use for "the test plan for phase N", "the test PDF", "el plan de pruebas de la fase N", a finished phase that a real user will try, or failed tests of the plan to turn into issues of the repository, even if they only ask for a sheet with the cases to check by hand. Leaves a Markdown and a PDF. Not for starting a phase, which is prepare-phase.
---

# Test plan for a phase

Result: `docs/phase-N-test-plan.md` and `docs/phase-N-test-plan.pdf` (older projects: `docs/plan-pruebas-faseN.*`), with one commit each.

Talk to the user in their own language. The plan is written in the project's language.

## 0. Project data

Read the **"Phase skills"** section of the project's `CLAUDE.md` (older projects: **"Skills de fases"**): roadmap, phase branch, test command, **test plan template**, **person who tests**, PDF author and the project's own rules (for example, what no test case may ask for or expect). If the project names no template, use `template.md` in this folder.

If the person who tests or the PDF author is missing or `not set`, ask the user before writing the plan. If they do not give a name, leave it blank; if they say they want none, also offer to store `none` in the section, so that no later phase asks again. `none`, or the same word in another language ("ninguno"), means the user has already chosen no name: leave it blank without asking. The git user is not an answer: whoever commits may be neither the tester nor the author.

## 1. Gather what is tested

- The roadmap: the items of phase N (that is the goal, section 1).
- `git log --oneline main..<phase N branch>`: every `feat` commit gets at least one test case; every `fix`, a case showing it does not happen again.
- The test command: the number of tests for the preparation section.
- If the project versions its data schema, the expected version is read **from the code**, never from the real data.

### If the phase is already merged

`git log main..<branch>` prints nothing once the phase is merged, and fails with `unknown revision` once its branch is deleted. Neither means there is nothing to test:

1. List the merges: `git log --merges --first-parent --oneline main`. A phase may have more than one.
2. List the commits of each candidate: `git log --oneline <merge>^1..<merge>^2`. Choose by those commits, which must match the roadmap items of phase N; the merge message may not name the phase.
3. No merge matches (squash or fast-forward): take the phase's commits from `git log --oneline main`. A squash leaves a single commit: `git show <commit>` tells what it adds and fixes.
4. Still unclear: ask the user which commits belong to the phase. Never write a plan with no cases.

The plan is then tested on `main`: `{BRANCH}` is `main`, and the decision in section 8 reads "☐ Accept phase N ☐ Fix failures and repeat", because there is nothing left to merge.

## 2. Write the Markdown

Copy the template and fill in every `{…}`. A tester or author the user has not named becomes a blank line to fill in by hand (`____`), and you tell the user. Delete the instruction lines in braces.

Rules for the cases:

- **Literal action**: the exact text the tester types, says or taps, in quotes or `code`. Never "test the sign-up".
- **Observable result**: what is seen on screen or in the log, with the concrete numbers.
- For every new feature, cover: the normal case, an empty or absurd input, the user's mistake (double tap, cancel) and persistence after a restart.
- Absurd or test data only in round 1 (test data). In round 2, only checks that do not dirty the real data.
- Apply the project's own rules from `CLAUDE.md`.
- Numbering P01, P02… continuous to the end; the total goes in the result section.

## 3. Generate the PDF and review it

With gstack's `make-pdf` skill, if installed:

```bash
P="$HOME/.claude/skills/gstack/make-pdf/dist/pdf"
"$P" generate --page-size a4 --margins 0.75in --no-confidential --no-chapter-breaks \
  --author "<PDF author>" docs/phase-N-test-plan.md docs/phase-N-test-plan.pdf
```

If there is no author, leave out `--author`.

If `make-pdf` is not installed, ask the user which tool to use before installing anything.

To review it, **do not open the PDF in the built-in browser** (it triggers a download dialog). Generate the same view with `--to html` in the scratchpad, serve it with `python -m http.server` (`python3` on Linux) on 127.0.0.1 and take screenshots: header, one table of cases and the end. Fix the `.md` and regenerate until it looks right.

## 4. Close

- Commit the `.md` and then the `.pdf`, in the commit format from `CLAUDE.md`. If the phase is already merged and the project does not commit on `main`, use a new branch.
- Hand the PDF to the user and remind them of the preparation in section 3 of the plan.
- Tell them that, after the session, you can turn the failures into issues of the repository (section 5).

## 5. After the session: failures to issues

Only when the user asks for it or accepts the offer. The plan is filled in on paper, so the failures come from the user or from the "Issues" table of the `.md`: ask which tests failed and what happened, and never invent a detail.

1. **Where they would go.** Run `gh repo view --json nameWithOwner,visibility,hasIssuesEnabled`. If `gh` is missing or not signed in, there is no remote or issues are disabled, do steps 2 and 3, give the user the texts to paste and stop there: do not install anything, sign in or create a remote.
2. **Draft one issue per failure:** a title that says what goes wrong and a body with the test number, branch or version, action, expected result, what happened and severity. Write it from the notes, never paste them: leave out the names of the tester and of anyone else, real data (all of round 2 uses it), personal paths and screenshots. Do so in a private repository too, because it may become public.
3. **Show it and ask.** Give the repository, whether it is public or private, and the full title and body of every issue, and wait for a yes. A request made before seeing the texts ("file them as issues") is not that yes. If a text changes, show it again.
4. **Create only what was approved.** Look for duplicates first (`gh issue list -R <owner/repo> --state all --search "<words of the title>"`) and tell the user if there is one. Write each body to a file in the scratchpad and run `gh issue create -R <owner/repo> --title "<title>" --body-file <file>`. Add no labels unless the user asks: one that does not exist makes the command fail.
5. Give the user the link to each issue.
