# repo-curator

Claude Code skill that keeps the **name** and **About** of your GitHub repos consistent: English kebab-case names, an English-only description and topics taken from what each repo contains. School subjects also get `fp` and the year tag (`dam1` or `dam2`).

```text
   gh repo list
        |
        v
   classify -----> left alone (forks, archived)
        |
        v
   read README + files
        |
        v
   proposal table --> user approves
        |
        v
   gh repo edit + topics API
        |
        v
   verify (matching / different)
```

## Installation

```text
/plugin install repo-curator --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## Modes

- **Audit:** "review the About of all my repos". It reads each repo, from your local copy or from GitHub, proposes a table and applies it after approval.
- **New repo:** "I just created repo X". It writes the description and topics.

Nothing changes on GitHub without your yes, and every rename gets its own yes after its impact is explained: a yes to the whole table does not cover it. Forks of someone else's repo and archived repos are left alone; a fork you name and ask to rename is your call.

## Rules

The defaults live in `skills/repo-curator/SKILL.md`. If your workspace's root `CLAUDE.md` has a section on the GitHub About, the skill follows it instead.

## Results

- Real audit on 19 November 2026: every repo of the author reviewed, the Spanish-named ones renamed to English, and a new description and topics on all of them. The final check reported every repo as matching.
- The next day the local folders with no open sessions were renamed, as a separate step, so no running session lost its path.
- Left alone on purpose: the teacher's repo, forks and archived repos.
- Forge to 0.3.0 (12 December 2026): nine pressure scenarios pass in three of three runs each; triggers 18/18 with real activation, 12/12 on a held-out set on Opus and Sonnet, and execution evals score 1.00 with the plugin on both models (mean delta +0.94 on Opus, +0.83 on Sonnet).
- Version 0.3.1 (26 December 2026), on Opus 5.6 and Sonnet 5.6: eight of eight pressure scenarios with a set answer, three runs each; triggers 20/20 and 12/12 on the held-out set, on each model. With a simulated `gh`, the skill applied an approved table and left its rename waiting for a separate yes in four of four runs; without it, the agent renamed the repo in all four.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows | Author's laptop: real audit, 19 November 2026; scenarios and triggers of 0.3.1; CI | All repos matching; all pass; CI green |
| Linux | Cloud session: scenarios, triggers and execution evals of 0.3.0; execution evals of 0.3.1 in CI; CI | All green, except three gradings of 0.3.1 in which the model judge failed English descriptions |
| macOS | CI, run by hand | Green |

## Requirements

- GitHub CLI (`gh`) logged in with the `repo` scope.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
