# phased-development

Starts each phase of a project roadmap (branch, backup, test baseline and approved plan), closes it with a printable test plan and turns the tests that fail into GitHub issues once the user approves their text.

| Skill | What it does |
| --- | --- |
| `prepare-phase` | Opens phase N of a roadmap: branch, backup, dependencies, baseline tests and a step-by-step plan. No code until the plan is approved |
| `phase-test-plan` | Closes the phase with a printable test plan (Markdown and PDF): literal actions and observable results, one case per `feat` and `fix`, also when the phase is already merged. After the test session, turns the failures into GitHub issues |

Each project sets its roadmap, branch, test command, test plan template, tester and PDF author in a "Phase skills" section of its `CLAUDE.md`. The skills ask for a missing tester or author and use defaults for the rest.

## Installation

```text
/plugin install phased-development --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## When it stops and asks

- **The previous phase is not merged, or tracked files have uncommitted changes:** `prepare-phase` creates no branch. It never commits, stashes or discards your changes.
- **A test fails before the phase starts:** it shows the cause and proposes a fix in its own commit. The plan waits until the tests pass.
- **The plan is ready:** no code until you approve it.
- **Nobody has said who tests or who signs the PDF:** it asks, and never takes the git user as the answer. If you want no name, it stores `none` and does not ask again.
- **A test of the plan failed:** `phase-test-plan` shows the repository, whether it is public, and the full text of each issue, without names or real data. It creates them after your yes. Without `gh` or a remote, it gives you the texts to paste.

## Layout

```text
skills/prepare-phase/SKILL.md
skills/phase-test-plan/SKILL.md + template.md
evals/   execution cases, scenarios and activation queries
```

## Results

Measured with Claude Opus 5.6 and Claude Sonnet 5.6. The baseline is 2.1.0:

| Check | Opus, 2.1.0 | Opus, 2.2.0 | Sonnet, 2.2.0 |
| --- | --- | --- | --- |
| S-08, issues are shown before they are created (3 runs) | 0/3 | 3/3 | 3/3 |
| S-09 and S-10, a declined name and unfinished work (3 runs each) | 6/6 | 6/6 | 6/6 |
| S-01, a test fails before the phase starts | not run | 6/6 | 3/3 |
| The other six scenarios (3 runs each) | not run | 18/18 | 18/18 |
| Activation, tuning set (18 and 20 queries, 1 run each) | not run | not run | 18/18 and 20/20 |
| Activation, held-out set (12 queries per skill, run once) | not run | 12/12 both | not run |

Execution eval in CI, on Sonnet, cases passed:

| Text measured | Cases | With the plugin | Without it |
| --- | --- | --- | --- |
| First 2.2.0 text, 1 run | all 8 | 8/8 | 3/8 |
| Final text, 1 run | the 3 of `prepare-phase` | 2/3 | 1/3 |
| Final text, `declined-author-stored` alone, 3 runs | 1 | 2/3 | 0/3 |
| The same case with its final grader, 1 run | 1 | 1/1 | 0/1 |

- These figures prove one improvement over 2.1.0: asked to file the failures, the agent with 2.1.0 chose to create the issues without showing them in 3 of 3 answers, and with 2.2.0 it waits for a yes. The scenarios are text answers: the agent ran nothing, and no real issue has been created.
- The first 2.2.0 text failed S-01 in 1 of 3 answers on Opus, because it did not say what to do when a test fails. The final text passes 6 of 6. S-01 was not measured on 2.1.0.
- 2.1.0 already passed S-09 and S-10, so those rules prove no improvement.
- An agent finds the commits of a merged phase with 2.1.0, and also without the plugin. The new steps were checked by running the git commands in sample repositories.
- Activation was not measured on 2.1.0, so nothing shows that the new descriptions load more often.
- S-02, S-09 and S-10 ran before the last change to `prepare-phase`, which does not touch them.

## Known limits

- In a new conversation that starts with the plan already approved ("I approve the plan, start with step 1"), Sonnet sometimes works without loading `prepare-phase`. Then the names are not stored in `CLAUDE.md`. In normal use the skill is already loaded, because it presented the plan.
- Both skills expect the main branch to be called `main`.
- `prepare-phase` does not explain how to tell that a squashed phase is merged.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop: scenarios and activation; GitHub Actions: repository tests | Pass |
| Linux (Ubuntu) | GitHub Actions: repository tests and execution evals (see Results) | Pass |
| macOS | GitHub Actions: repository tests, launched by hand at the closing | Pass |

The repository tests check the structure of the plugin and its evals. The PDF has not been generated on Linux or macOS.

## Linux and macOS

No code of its own: the commands come from each project. The PDF needs gstack's `make-pdf`, and the review page is served with `python3 -m http.server`.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
