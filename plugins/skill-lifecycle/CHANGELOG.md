# Changelog

## 0.8.1

`forge-skill` now steps in when you name one of your skills and ask it to behave differently, even if you never say "skill".

- "repo-curator keeps skipping my private repos, make it cover them too" loads it before Claude edits the skill, and does so more often on smaller models. Asking a skill to do its job still loads that skill.
- Changes to a skill's scripts and references count as changes to the skill, not only those to its `SKILL.md`.
- The longer description adds about 30 tokens to every session.

## 0.8.0

Your skill tests now measure the skill alone: runs no longer read your own `CLAUDE.md`, memory, skills, plugins, hooks or MCP servers.

- Results you logged before this version may change when you repeat them. Run the baseline again before comparing.
- Every report opens with the model, the Claude Code version and the environment, so you can tell which results are comparable.
- `--max-cost` stops a batch of runs once it has spent the amount you set.
- When a run fails, the report shows the real reason, such as a usage limit, even if Claude Code also printed a warning.
- Queries with pasted content stay on one row of the report.
- Runs start in an empty folder. If your scenarios need the files of a project, pass `--cwd <folder>`.
- Release notes come from the plugin's `CHANGELOG.md`: a sentence on what the user gains, then the effect of each change. A version without that entry cannot be released.
- `finalize-skill` keeps the numbering of reports: an empty section stays with one line, each skill of a plugin counts its own versions while the plugin's rises at every closing, and archived reports are never rewritten, not even for a typo.
