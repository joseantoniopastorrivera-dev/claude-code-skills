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

## Header generator

```powershell
python skills/github-presentation/scripts/make_header.py docs/assets/header.svg "Data Access" "Files and JDBC with Java 17" "Files,JDBC,Maven"
```

Add `--arrows` when the pills are steps of a flow. On Linux and macOS call `python3`.

## Results

| Test | Without the skill | With the skill |
| --- | --- | --- |
| Showcase README for a subject repo | Spanish, badges, no header (3/3) | Follows the model (3/3) |
| markdownlint failing on the README's HTML | Right fix (3/3) | Right fix (3/3) |
| Diagram in a README | Mermaid (3/3) | Plain ASCII (3/3) |
| Held-out triggers, real activation | -- | Opus 12/12, Sonnet 11/12 |
| `plugin eval`: showcase README, with tools (score) | Opus 0.00, Sonnet 0.13 | Opus 1.00, Sonnet 1.00 |
| `plugin eval`: ASCII diagram, with tools (score) | Opus 0.00, Sonnet 0.00 | Opus 1.00, Sonnet 0.78 |
| `plugin eval`: markdownlint fix, with tools (score) | 1.00 on both | 1.00 on both |

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows | Laptop: scenarios, triggers, pytest and `plugin eval` without Bash | Green |
| Linux | CI: `tests.yml`, and `plugin eval` with Bash (`plugin-eval.yml`) | Green |
| macOS | CI started by hand (`-f macos=true`) | Green |

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
