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

## Linux

Works the same with `python3` and `reportlab` (`pip install reportlab` or the `python3-reportlab` package).

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
