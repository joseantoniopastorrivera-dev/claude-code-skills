# skill-lifecycle

Plugin with the two skills that every new skill goes through, in this order. Version 0.8.1.

| Skill | What it does |
| --- | --- |
| `forge-skill` | Creates and improves Claude Code skills test-first: it checks what Claude does without the skill (RED), writes only what fixes the observed failures (GREEN), hardens it against pressure (REFACTOR) and tests that the description loads it. Version 0.7.3 |
| `finalize-skill` | Closes the skill: operating system review, checks with CI on Linux, Windows and macOS, final report in Spanish and English, README, licence, manifest, version and, on request, a GitHub release. Version 0.4.1 |

```text
idea ──> forge-skill ──> <skill>-log.md ──> finalize-skill ──> report
         (RED, GREEN,    (raw evidence)     (systems, PDF,
          REFACTOR,                          README)
          triggers)
```

`forge-skill` is a synthesis of three public skill repositories (Anthropic, Superpowers, Addy Osmani); see `skills/forge-skill/references/sources.md`.

## Installation

```text
/plugin install skill-lifecycle --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## How to use it

Ask for a new skill or a change to one («crea una skill…», «mejora exam-ready…») and `forge-skill` loads on its own; say the skill is finished («cierra la skill…») and `finalize-skill` takes over.

To run scenarios and trigger queries headless, each in a fresh `claude -p`:

```text
python skills/forge-skill/scripts/run_scenarios.py scenarios \
  --file evals/<skill>-scenarios.md --label RED --dry-run
python skills/forge-skill/scripts/run_scenarios.py triggers \
  --file evals/<skill>-triggers.json --target <skill> \
  --skill skills/<skill>/SKILL.md --catalog <neighbours>.json
```

Drop `--dry-run` to run them and add `--log docs/forge/<skill>-log.md` to record the answers. Runs start in an empty folder and leave out your own `CLAUDE.md`, memory, skills, plugins, hooks and MCP servers (`triggers --real` loads them on purpose). Pass `--model` with a full model ID, so results can be compared, and `--max-cost <USD>` to stop starting runs past that amount. A scenario with options can carry an `Expected: C` line; the report then opens with a pass/fail table.

## Results of forge-skill 0.8.1

- RED verdict: partly needed. It fixes two failures of Claude without it: writing the skill before testing it, and descriptions that list the steps in order.
- GREEN and two REFACTOR rounds: the 12 scenarios of the suite show the expected behaviour, with no new excuses.
- Triggers: 18 of 18 queries (54 of 54 runs) against `skill-creator`, `write-skill` and seven more neighbours, both self-reported and with real activation in a Claude Code session.
- Version 0.3.0: expected answers per scenario, prompt through standard input, multi-line frontmatter and the on-demand `Scenarios` workflow.
- Version 0.4.0: required sections, three runs per scenario with stability and a mandatory meta-test, the rule each scenario validates, licence, synced manifest and no-emoji headings; 46 tests.
- Version 0.5.0: real activation in trigger runs (`--real`), an execution eval per skill with `claude plugin eval` (1.0 with the plugin, 0.0 without it), frontmatter and layout checks for every skill, and reports moved out of the installed plugin; 60 tests.
- Version 0.6.0: a held-out set of trigger queries run only at the closing (12 of 12 with real activation), three execution cases per skill (with the plugin 1.0, 1.0 and 0.33, the last held back by a broken grader since fixed; without it 0.0, 0.25 and 0.0) and the closing on two models, waived this time; the 0.5.0 description restored.
- Version 0.7.0: the second model run (the three execution cases hold on Sonnet, the held-out set scored 10 of 12 there), a description that also names "whether Claude already does it well" and changing another skill's description (I-19; pilot 1/4 to 2/4 on Sonnet, 4/4 on Opus), a fresh held-out set at 12 of 12 on both models, tests that every red flag has a scenario and that no two skills quote the same user phrase, and guidance on optional frontmatter fields and blind comparison.
- Version 0.7.1: a second I-19 fix, with "Load it first, before reading or searching the skill's files" moved up the description (pilot on Sonnet 3/4 before and after: the English request to rewrite another description now passes, the UML question swings between runs; 4/4 on Opus), a fresh held-out set written and deferred to the next closing, and the `file_exists` lesson from `finalize-skill`'s I-12 in `references/testing.md`.
- Version 0.7.3: the `scenarios` command, and the `Scenarios` workflow with it, fails when a call to `claude` fails, and the report gives the reason.
- Version 0.8.0: runs without the author's setup (0 of 6 personal markers reach them, 6 of 6 before), model and version in every report, `--max-cost`, and evals required of every skill in the repository. Measured on Opus 5.6 and Sonnet 5.6: 15 of 15 scenarios with an expected answer, 24 of 24 trigger queries, the three execution cases at 1.0 with the plugin and from 0.0 to 0.33 without it, and a fresh held-out set at 12 of 12 on Opus and 9 of 12 on Sonnet (I-25).
- Version 0.8.1: a description that recognises a skill by its name when the user asks it to behave differently. On Sonnet it loads before the first edit in 6 of 6 runs of two tuning queries (1 of 6 before). With real activation, 33 tuning queries pass on Opus and 32 on Sonnet, and a fresh held-out set scores 12 of 12 and 10 of 12 (I-25, partly resolved). About 30 more tokens in every session.

finalize-skill 0.5.0, forged with forge-skill: see [its README](skills/finalize-skill/README.md).

## Layout

```text
skills/forge-skill/SKILL.md + references/ + templates/ + scripts/
skills/finalize-skill/SKILL.md + references/ + templates/ + scripts/
evals/          scenarios, trigger queries and execution eval
                cases per skill
tests/          tests for run_scenarios.py, manifests, frontmatter,
                evals and releases
```

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop: the repository's 517 tests and real `claude -p` runs | Pass |
| Linux (Ubuntu) | GitHub Actions | Pass |
| macOS | GitHub Actions, launched by hand at the closing | Pass |

For `finalize-skill`, see its own README.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
