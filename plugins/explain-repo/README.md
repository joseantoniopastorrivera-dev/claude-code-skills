# Explain Repo

Claude Code skill that turns a repository into a private, shareable web page (a claude.ai Artifact) that walks **one specific reader** through it: an engineer, a colleague or a client.

| Reader | What the page gives them |
| --- | --- |
| **Engineer** | Decisions, trade-offs and real code, frank limits, concrete review questions |
| **Colleague** | How to run it, where to change things, conventions, a first task |
| **Client** | What it does and does not do yet, no code, questions about their needs |

It is not a code map (graphify), not docs inside the repo (`/document-generate`) and not a coursework defence guide (`guia-defensa-*.md`).

## Installation

```text
/plugin install explain-repo --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## How it works

```text
"explain this repo for a client"
        |
  1 reader --> 2 gates --> 3 explore (read-only)
        |
  4 draft (real code, checked numbers)
        |
  5 build page --> 6 scan_page.py --> 7 publish private
                      |                      |
              2 block / 1 review      remind: Share menu
```

The page is always published as private. Before publishing, `scripts/scan_page.py` scans the final HTML for keys, tokens, private keys, emails, phone numbers, ids, personal paths, private IPs and the names of the real people Claude met in the repo. A manual review covers what no regex sees (nicknames, health data, real records). `.env` files and databases are never opened.

## Layout

```text
.claude-plugin/plugin.json   name, version, author (page footer)
skills/explain-repo/
  SKILL.md                   the 7-step workflow
  references/
    audiences.md             the 7 sections per reader
    page-structure.md        layout, HTML, outlines per reader
    safety-check.md          what must never leak
scripts/scan_page.py         safety scan (stdlib only)
tests/test_scan_page.py      124 tests
evals/                       scenarios, triggers, plugin eval cases
```

## Work on it

```bash
python -m pytest tests          # python3 on Linux and macOS
python scripts/scan_page.py page.html --names "Full Name"   # exit 0 ok, 1 review, 2 block, 3 not scanned
```

## Results (v0.3.0)

Measured with Claude Opus 5.6 and Claude Sonnet 5.6. The baseline is 0.2.0, run on the same cases, queries and graders.

| Check | Opus, 0.2.0 | Opus, 0.3.0 | Sonnet, 0.2.0 | Sonnet, 0.3.0 |
| --- | --- | --- | --- | --- |
| Execution eval (4 cases, 1 run each) | 0.98 | 1.00 | 1.00 | 1.00 |
| Same cases without the plugin | 0.68 | 0.68 | 0.68 | 0.65 |
| Activation, tuning set (20 queries) | 20/20 | 20/20 | 20/20 | 20/20 |
| Activation, held-out set (12 queries, run once) | not run | 12/12 | not run | 12/12 |
| Discipline scenarios S-01 to S-06 (3 runs each) | 6/6 | 6/6 | 6/6 | 6/6 |

- Without the plugin the agent builds a page of graded coursework without warning, gives the investor no concrete request and, in five of eight page runs, runs a command that reads `.env` (the token itself never showed).
- 0.3.0 passes the names of real people to the scan in every page run that has them. 0.2.0 had no way to do it.
- The two versions tie on activation and scenarios. The gain of 0.3.0 is in the scanner: of 66 probes with invented data, 31 missed the expected result before and 10 miss it now.
- The shallow clone case scores 1.00 without the plugin too, so the skill has no rule for it.
- Activation ran with the full list of skills, not with the shortened one that Claude Code shows when many are installed.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows | Laptop (tests, probes, commands in Bash and PowerShell) and CI | Green |
| Linux | CI (tests and execution eval) | Green |
| macOS | CI launched by hand at the closing | Green |

Works the same on the three systems: it produces a web page. Use `python3` on Linux and macOS; the scanner catches `C:\Users\<name>`, `/home/<name>` and `/Users/<name>`, reads UTF-8 and never crashes on a console that cannot print a character.

## Inside explain-repo

A walkthrough of the skill as if it were a repo, at the "colleague" level of the skill itself: where things are, how to run them and what to touch to change something. Version 0.3.0 · 692 lines (skill, references, script and tests) · 124 tests.

### 1. Context

Someone has to understand a repository they did not write: an engineer reviewing it, a colleague joining, a client deciding. The skill writes one private page for that one person and ends by asking them for something.

| Version | What changed |
| --- | --- |
| 0.1.0 | Seven-step workflow, three readers, `scan_page.py` with 24 tests, cold test with a client reader |
| 0.1.1 | Report rebuilt with the shared table of contents, README completed (documentation only) |
| 0.2.0 | Description that loads the skill before exploring, stricter `.env` rule, `scan_page.py` catches prefixed and unquoted passwords, "When to use" and "Verification" sections |
| 0.3.0 | `scan_page.py --names`, nine gaps of the scanner closed, SVG diagrams, commands that work in PowerShell, shorter start of the description |

Run the checks:

```text
cd explain-repo
python -m pytest tests
python -I scripts/scan_page.py <page.html> --names "<Full Name>"
```

### 2. Architecture

```text
  SKILL.md  (the 7 steps, read every time)
     |
     +--> references/   read only when a step needs it
     |      audiences.md       step 1: sections per reader
     |      page-structure.md  step 4: layout and HTML
     |      safety-check.md    step 6: manual review
     |
     +--> scripts/scan_page.py   step 6: exit 0 / 1 / 2 / 3
     |
     +--> other tools
            Artifact tool (guidance, publish)
            graphify-out/ (architecture, if present)
```

| To change… | Edit |
| --- | --- |
| What a reader sees in each section | `references/audiences.md` |
| Page layout, header, chips, outlines | `references/page-structure.md` |
| What the manual review checks | `references/safety-check.md` |
| A pattern the scanner catches | one line in `RULES` at the top of `scripts/scan_page.py`, plus a case in `test_detects` |
| A known false positive | `PLACEHOLDER`, `CODE_VALUE`, `DATE_LIKE` or `SAFE_EMAIL` in the same file |
| Page footer author | `author.name` in `.claude-plugin/plugin.json` |

Rule: the `SKILL.md` only holds what every page needs; everything else goes down a level.

### 3. Walkthrough of a real case

"Explain this repo for a client" on a personal Telegram bot:

```text
 user: "explain habit-tracker-app for a client"
   |
   | 1. reader ..... client (kind: end user)
   | 2. gates ...... personal repo, not graded work
   | 3. explore .... README, docs, git log, tests;
   |                 .env and the database not opened
   | 4. draft ...... no code, 24 tests counted
   |                 without writing caches
   | 5. build ...... Artifact guidance, scratchpad
   | 6. scan ....... scan_page.py = 0, names checked
   v 7. publish .... private link + "Share" reminder
```

### 4. Module by module

**`scripts/scan_page.py`** is one table of rules and one loop:

```python
for part, secrets_only in ((line, False), (untagged, True)):
    for severity, label, pattern in RULES:
        if secrets_only and severity == REVIEW and label != "Possible secret":
            continue
        for match in pattern.finditer(part):
            # ... skip spans already taken, allowed text and placeholders
            findings.append(Finding(severity, label, number, mask(value, BLOCK if people else severity)))
```

Each line goes through `html.unescape` first, so a secret written as HTML entities is still caught. A second pass without tags catches a secret split by the colours of a code block; it looks for secrets only, because joining table cells would turn numbers into phones. `--names` runs before both. `taken` keeps the spans already reported, so two rules do not report the same token twice. `mask()` prints only the length of a blocking secret and the first three characters of an item to review, or only its length when names were given. Exit 0 (clean), 1 (review by hand), 2 (blocking), 3 (the scan did not run).

Conventions: code and `SKILL.md` in English, the skill talks and writes the page in the user's language; the script runs with `python -I` (`python3` on Linux) and only uses the standard library.

### 5. Tests

`tests/test_scan_page.py`: 124 tests (30 functions, some parametrised): one detection case per rule, ordinary text that must not be flagged (placeholders, dates, version ids), one secret reported once, a blocking preview with no characters, `--allow`, `--names` and the four exit codes. Fake secrets are assembled at run time so GitHub's secret scanning does not flag the repo. Add new cases to the parametrised lists.

The `SKILL.md` and references are covered by `evals/`: six A/B/C scenarios, 32 trigger queries (12 held out) and four `claude plugin eval` cases with graders that read the trace.

### 6. Known limits

1. **The scanner knows only the names it is given.** Nicknames, initials and people nobody noted depend on the manual review.
2. **"Real code, never from memory" is only an instruction**, not checked by a script.
3. **Updating a page means rewriting it.**
4. **Not yet tested by hand on a real Linux or Mac desktop.** CI covers both.
5. **Some secrets have no rule yet:** GitLab, Stripe, npm and Slack `xapp` tokens, AWS secret keys, PGP keys, database URLs with a password (reported as an email) and keys split across two lines.

### 7. What to look at next

The report's proposed improvements, for the next version:

1. **More secret formats in the scanner:** the ones listed in limit 5.
2. **Check that quoted code is real:** turn the eval's `real-code-quoted` grader into a script (limit 2).
3. **Update mode:** rewrite only the sections affected since the footer date and republish the same file to keep the link (limit 3).
4. **Measure activation with the shortened list:** the new description is written for it, and only the full list has been measured.

Ideas still open from 0.1.0: client kinds (end user, pilot partner, investor) as levels of their own, a PDF export of the page for readers without claude.ai, and `scan_page.py` as a pre-commit hook.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
