# github-presentation

Claude Code skill that brings every GitHub repo's README to one showcase model: an English README that opens with a generated SVG header (big title and coloured pills), principle tables, collapsible blocks, plain-ASCII diagrams and a Maintainer table, with markdownlint set to accept that HTML.

```text
  read the repo --> header.svg --> README (9 parts)
                                        |
                                        v
  show, wait    <-- markdownlint <-- ASCII diagrams
```

## Installation

```text
/plugin install github-presentation --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## Usage

Ask in your own words; the skill loads by itself:

- "ponle un README como los demás a data-access"
- "add a banner to the README", "añade un diagrama al README"
- "markdownlint falla por MD033 y MD041 en el README"

It never commits: it shows the README and waits for your word.

If the header script cannot run, for example in a session without a shell, the README leaves the header out, and you get the command to generate it and the line to paste afterwards.

## Header generator

```powershell
python skills/github-presentation/scripts/make_header.py docs/assets/header.svg "Data Access" "Files and JDBC with Java 17" "Files,JDBC,Maven"
```

Add `--arrows` when the pills are steps of a flow. On Linux and macOS call `python3`. Long titles and subtitles shrink to fit.

## Results (v0.2.0)

`claude plugin eval` runs each task with real tools, twice per model and version. The table gives the mean score, Opus 5.6 / Sonnet 5.6:

| Task | Without the skill | With 0.1.1 | With 0.2.0 |
| --- | --- | --- | --- |
| Showcase README | 0.36 / 0.39 | 1.00 / 1.00 | 1.00 / 1.00 |
| Showcase README, no shell to run the header script | 0.80 / 0.80 | 0.20 / 0.20 | 1.00 / 1.00 |
| Diagram in a README | 0.00 / 0.08 | 1.00 / 0.67 | 1.00 / 1.00 |
| markdownlint failing on the README's HTML | 1.00 / 0.75 | 1.00 / 1.00 | 1.00 / 1.00 |

Without a shell, 0.1.1 drew the header by hand in every run, and 0.2.0 in none.

| Other test | Opus 5.6 | Sonnet 5.6 |
| --- | --- | --- |
| Pressure scenarios with a right answer, 3 runs each | 8/8 | 8/8 |
| Held-out requests, run once: loads the skill only when it should | 12/12 | 11/12 |

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows | Laptop: scenarios, triggers, pytest and `plugin eval` without a shell | Green |
| Linux | CI: `tests.yml`, and `plugin eval` with Bash (`plugin-eval.yml`) | Green |
| macOS | CI started by hand (`-f macos=true`) | Green |

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
