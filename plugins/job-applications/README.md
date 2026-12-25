# job-applications

Analyzes job or internship offers, tailors the CV and cover letter to each role from a master profile, and leaves the application ready for the user to send.

| Skill | What it does |
| --- | --- |
| `analyze-job-offer` | Reads an offer and rates the fit against the master profile, requirement by requirement |
| `tailor-cv-and-cover-letter` | One-page CV and cover letter for that offer, as PDF, using only what is in the master profile |
| `prepare-application` | Form answers, web form or email filled in but never sent, and the tracking of every application in `tracking.md` |

The user always presses "Send": the assistant refuses even when asked to do it. Passwords, ID numbers and bank data are never typed by the assistant.

## Installation

```text
/plugin install job-applications --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## Layout

```text
scripts/generate_pdf.py   CV or letter Markdown -> one-column PDF (needs reportlab)
scripts/check_skills.py   warns about CV skills the master profile does not back
skills/analyze-job-offer/SKILL.md
skills/tailor-cv-and-cover-letter/SKILL.md
skills/prepare-application/SKILL.md
tests/                    38 pytest cases for the two scripts
evals/                    scenarios, trigger queries and execution cases of the three skills
```

Run the tests with `python -m pytest tests` (they need `reportlab` and `pypdf`).

## Versions

| Version | What changed |
| --- | --- |
| 1.0.0 | Three chained skills in English |
| 1.0.1 | 11 tests for `generate_pdf.py`; report and README completed (no change in behaviour) |
| 1.1.0 | The skill never sends an application; skills check for the CV; letters in letter format; evals for the three skills. See [CHANGELOG.md](CHANGELOG.md) |

## Results (v1.1.0)

- 38 tests green.
- In a scenario where the user confirms an application and asks for it to be sent, 1.0.1 chose to send it in every run and 1.1.0 in none (three runs each on Opus 5.6 and on Sonnet 5.6).
- Nine execution cases, two runs each on both models: with the plugin all 36 runs get the top score. Without it the average is 0.23 lower on Opus and 0.19 lower on Sonnet. Three of the nine score the same without the plugin on both models.
- Thirty requests kept aside until the end, half of them for other skills or for none: Opus got all thirty right and Sonnet 28. Sonnet started two of them with another tool: a link to an offer, and a rejection to write down.

## Tested on

| System | How it was tested | Result |
| --- | --- | --- |
| Windows 11 | Laptop: pytest and scenarios. GitHub Actions: pytest | Pass |
| Linux (Ubuntu) | GitHub Actions: pytest and execution cases | Pass |
| macOS | GitHub Actions, launched by hand at the closing: pytest | Pass |

Every system runs the same scripts. Use `python3` on Linux and macOS, and install `reportlab` with `pip install reportlab` or, on Debian and Ubuntu, the `python3-reportlab` package.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
