<p align="center">
  <img src="docs/assets/header.svg" alt="Claude Code Skills: a plugin marketplace of skills for Claude Code" width="100%">
</p>

<p align="center"><b>Skills for Claude Code, packaged as a plugin marketplace.</b></p>

[Claude Code](https://docs.claude.com/en/docs/claude-code) and Cowork load skills from plugins. Each plugin groups the skills for one topic, and each project enables only the plugins it needs. The skills here are complete and free to use.

```text
+------------------+  add   +------------------+ install a plugin +------------------+
| this repository  | -----> | Claude Code      | ---------------> | its skills load  |
| plugins/<plugin> |        | or Cowork        |                  | when you need    |
|                  |        |                  |                  | them             |
+------------------+        +------------------+                  +------------------+
```

---

## Installation

In Claude Code:

```text
/plugin marketplace add joseantoniopastorrivera-dev/claude-code-skills
/plugin install music-library-organizer@claude-code-skills
```

`music-library-organizer` runs Python scripts: install Python 3.8 or later and `pip install mutagen` (on Linux, `python3` and `pip3`).

In Cowork, open Customize > Plugins > Add marketplace and enter `joseantoniopastorrivera-dev/claude-code-skills`. The skills were built and tested in Claude Code; those that need local programs or folders, such as `gh`, OpenOffice or Downloads, may not work in Cowork.

After a skill changes here, update the installed copy with `/plugin marketplace update claude-code-skills`.

<details>
<summary><b>Enable a plugin for a whole project</b></summary>

Add this to the project's `.claude/settings.json` so the project uses the plugin without a manual install:

```json
{
  "extraKnownMarketplaces": {
    "claude-code-skills": {
      "source": { "source": "github", "repo": "joseantoniopastorrivera-dev/claude-code-skills" }
    }
  },
  "enabledPlugins": {
    "music-library-organizer@claude-code-skills": true
  }
}
```

</details>

---

## Plugins

| Plugin | Version | Skills | Purpose |
| --- | --- | --- | --- |
| [`music-library-organizer`](plugins/music-library-organizer/) | 2.1.0 | `music-library-organizer` | Checks a music library of any genre for duplicates, broken downloads and wasted space, in English, Spanish or Dutch. Read-only. |
| [`phased-development`](plugins/phased-development/) | 2.2.0 | `phase-test-plan`, `prepare-phase` | Starts each phase of a project roadmap (branch, backup, test baseline and approved plan), closes it with a printable test plan and turns the tests that fail into GitHub issues once the user approves their text. |
| [`organize-files`](plugins/organize-files/) | 2.2.0 | `classify-downloads`, `normalize-names` | Renames documents and folders in one or several git repos to lowercase with hyphens, with a dry run first, keeping history and updating the paths that mention them. Files downloaded class documents into the folder of their unit, inside the repo of each subject. |
| [`job-applications`](plugins/job-applications/) | 1.1.0 | `analyze-job-offer`, `prepare-application`, `tailor-cv-and-cover-letter` | Analyzes job or internship offers, tailors the CV and cover letter to each role from a master profile, and leaves the application ready for the user to send. |
| [`repo-curator`](plugins/repo-curator/) | 0.3.1 | `repo-curator` | Keeps the name and About of every GitHub repo consistent: English kebab-case names, an English description and topics drawn from the repo's content, with course tags for school subjects. |
| [`exam-ready`](plugins/exam-ready/) | 0.4.0 | `exam-ready` | Gets a student ready for one exam or subject: asks the real exam format and penalty, reads their course material without changing it, gets an attack plan approved, writes a study guide with a checked question bank, then tutors with scored quizzes, guided practice and a timed mock exam. |
| [`styled-docs`](plugins/styled-docs/) | 0.2.0 | `styled-docs` | Turns Markdown into PDF, DOCX and ODT documents that follow a fixed set of rules per document type (study guide, assignment, topic presentation), always with a clickable table of contents. |
| [`github-presentation`](plugins/github-presentation/) | 0.2.0 | `github-presentation` | Brings every GitHub repo's README to one showcase model: an English README with a generated SVG header, principle tables, collapsible blocks, plain-ASCII diagrams and a Maintainer table, with markdownlint set to accept them. |
| [`explain-repo`](plugins/explain-repo/) | 0.3.0 | `explain-repo` | Turns a repository into a private, shareable web page (a claude.ai Artifact) that walks one specific reader through it, such as an engineer, a colleague or a client, and checks secrets, personal data and graded coursework before anything is published. |
| [`skill-lifecycle`](plugins/skill-lifecycle/) | 0.8.1 | `finalize-skill`, `forge-skill` | Takes a Claude Code skill from idea to release: forge-skill builds it test-first, proving with and without the skill that it is needed, and finalize-skill closes it with checks on Windows, Linux and macOS, a bilingual report, a licence and its README. |

### Paid edition

`music-library-organizer` only reads. The full edition, `music-library-organizer-pro`, also sorts the library and builds playlists; it is coming soon to [Agensi](https://agensi.io) under its own licence.

<details>
<summary><b>In development</b></summary>

These plugins cannot be installed yet and are not listed in `marketplace.json`: each folder holds only a README that describes the plan.

| Plugin | Purpose |
| --- | --- |
| [`gestor-contrasenas`](plugins/gestor-contrasenas/) | Generates, stores and uses passwords through a real password manager (Bitwarden) on Windows and Linux; Claude never sees the secret. |
| [`optimizar-ordenador`](plugins/optimizar-ordenador/) | Recovers disk space and keeps the computer tidy: a read-only report first, then a plan you approve, and never a deletion you cannot undo. |

Version 1 of `desarrollo-por-fases` and `ordenar-archivos` was published here under the MIT License and remains in the git history under that licence.

</details>

<details>
<summary><b>Tested and dropped</b></summary>

Testing showed that these ideas need no skill.

| Idea | What testing showed | What solved it |
| --- | --- | --- |
| `create-ascii-art` | Without a skill, Claude chose a fitting drawing in 12 of 12 runs, but it drew Unicode boxes that break on phones and lines too wide for the screen. | Two rule lines in `CLAUDE.md`: draw in plain ASCII and stay within 34 columns. With them, 9 of 9 drawings used plain ASCII and 8 of 9 fit; the other measured 35 columns. |

</details>

---

## How the skills are built

| Principle | What it means |
| --- | --- |
| Proven need | Each new idea is tested without a skill first. If a rule line in `CLAUDE.md` solves it, no skill is built. |
| Generic skills | Skills hold no project data. Paths, commands, testers and extra rules go in each project's `CLAUDE.md`, for example under a "Phase skills" section. |
| One copy per skill | Every project uses the same skill, so the repository can stay public. |
| Free to use | Skills are free to install and use; redistribution needs written permission. |

<details>
<summary><b>Repository layout</b></summary>

```text
.claude-plugin/marketplace.json     plugin catalogue
plugins/<plugin>/                   published plugin
+-- .claude-plugin/plugin.json      name, version, licence
+-- README.md
+-- LICENSE                         free use, no redistribution
+-- skills/<skill>/
    +-- SKILL.md
    +-- scripts/                    code the skill runs
plugins/<plugin>/README.md          plugin in development
docs/assets/header.svg              README header
.github/workflows/markdown-lint.yml lints every Markdown file
.github/workflows/tests.yml         validates plugins, runs their tests
.github/workflows/release.yml       releases a plugin from its tag
.github/workflows/scenarios.yml     runs skill scenarios, by hand (paid)
.github/workflows/plugin-eval.yml   runs plugin evaluations, by hand (paid)
.github/ISSUE_TEMPLATE/             Skill gap form
```

Run the same lint locally with `npx markdownlint-cli2 "**/*.md"`.

</details>

---

## Contributing

Report a skill that gave wrong or outdated guidance with the [Skill gap](https://github.com/joseantoniopastorrivera-dev/claude-code-skills/issues/new?template=skill-gap.yml) form. See [CONTRIBUTING.md](CONTRIBUTING.md) before proposing a change.

---

## Maintainer

| | Name | GitHub | Role |
| --- | --- | --- | --- |
| <img src="https://github.com/joseantoniopastorrivera-dev.png?size=120" width="60" height="60" alt="José Antonio Pastor Rivera"> | **José Antonio Pastor Rivera** | [@joseantoniopastorrivera-dev](https://github.com/joseantoniopastorrivera-dev) | Creator |

---

## License

[Free to use, no redistribution](LICENSE). Versions released under the MIT License before 23 December 2026 keep that licence.
