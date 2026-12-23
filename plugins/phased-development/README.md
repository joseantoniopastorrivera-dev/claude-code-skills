# phased-development

Starts each phase of a project roadmap (branch, backup, test baseline and approved plan) and closes it with a printable test plan.

| Skill | What it does |
| --- | --- |
| `prepare-phase` | Opens phase N of a roadmap: branch, backup, dependencies, baseline tests and a step-by-step plan. No code until the plan is approved |
| `phase-test-plan` | Closes the phase with a printable test plan (Markdown and PDF): literal actions and observable results, one case per `feat` and `fix` |

Each project sets its roadmap, branch, test command, test plan template, tester and PDF author in a "Phase skills" section of its `CLAUDE.md`. The skills ask for a missing tester or author and use defaults for the rest.

## Installation

```text
/plugin install phased-development --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## Layout

```text
skills/prepare-phase/SKILL.md
skills/phase-test-plan/SKILL.md + template.md
```

## Linux

No code of its own: the commands come from each project. The PDF needs gstack's `make-pdf`, and the review page is served with `python3 -m http.server`.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
