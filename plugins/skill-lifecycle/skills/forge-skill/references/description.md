# Name and description

Read this when writing the description (GREEN) and before the trigger tests. Claude sees only `name` and `description` of every installed skill and decides from them whether to read the body. A perfect body behind a weak description is never used.

## The three sources disagree, and how forge-skill settles it

| Source | Rule |
| --- | --- |
| Anthropic `skill-creator` | Say what it does **and** when to use it, and be a little pushy, because Claude tends to under-trigger skills |
| Superpowers `writing-skills` | Say **only** when to use it ("Use when…"). Never summarise the workflow: in their tests an agent followed the summary in the description and skipped the body |
| Addy Osmani `agent-skills` | One line of what it does, in third person, then "Use when…" |

**Rule for this repo (the author's choice): the Anthropic format, with the Superpowers guard.**

1. **What it does,** as capabilities and outcomes (what the user has at the end), in third person.
2. **"Use whenever…"** with situations, symptoms and the user's literal phrases.
3. **A pushy close:** "…even if they do not mention X", because Claude tends not to load skills it would benefit from.
4. **The guard:** the "what" never lists the ordered steps, phases or gates. Superpowers saw agents follow such a summary and skip the body. Capabilities say *what* the skill achieves; the body alone says *how* and *in which order*.

```yaml
# Bad: an ordered list of steps; the agent may follow this instead of the body
description: Checks Linux, runs tests, generates the PDF report and updates the README. Use when a skill is finished.

# Bad: no triggers
description: Helps with skills.

# Good: capabilities + outcome, pushy triggers, no step order
description: Leaves a finished Claude Code skill ready to ship, checked on every operating system and documented with its final report and README. Use whenever the user says a skill is finished, asks to "close the skill" or "cerrar la skill", or before any skill is treated as done or published, even if they do not name this checklist.
```

The trigger tests are what prove the description works: if an agent acts on the description without opening the body, the trigger runs will show it.

## Checklist

- [ ] Third person (it is injected into the system prompt).
- [ ] What it does as capabilities and outcomes; no ordered steps, phases or gates.
- [ ] "Use whenever…" with the situations, the symptoms and the user's literal phrases, in every language the user speaks.
- [ ] A pushy close ("even if…") naming the case where the user would not think to ask for it.
- [ ] Names the moment as well as the topic ("before any SKILL.md is written").
- [ ] Words an agent would search for: error messages, file types, tool names.
- [ ] No technology the skill does not depend on.
- [ ] Short, ideally under ~500 characters, but never at the cost of the user's literal phrases: cutting them broke real activation once (finalize-skill, 6/12 on held-out queries at 491 characters, 6/6 at 652). 1024 is the hard limit for the whole frontmatter field. A shortened description passes real activation before it is merged.

## Name

- Lowercase letters, digits and hyphens only; it must match the folder name.
- An order (verb + object: `forge-skill`, `finalize-skill`, `normalize-names`) or a gerund for processes (`writing-skills`). Pick one style per family of skills so they read as a set.
- Name what it does or its core insight, not its category: `root-cause-tracing`, not `debugging-helpers`.

## Trigger evals

Write at least 16 queries the way a real user types them: with context, paths, typos, Spanish and English mixed.

- **Should trigger (8–10):** different wordings of the same need, including ones that never name the skill, and cases where it competes with a neighbour and should win.
- **Pasted content, always in pairs:** a request with the material in the same message, over several lines (a `SKILL.md`, an error, a job offer), and a second request with the same material that needs something else ("explain this", "use it on my notes"). The pasted text is full of the skill's keywords, so the pair shows whether the description reads the request or the paste. Measure first; change the description only if a pair fails.
- **Should not trigger (8–10):** near-misses. Same keywords, different need. "Write a Fibonacci function" is a useless negative for a skill about skills; "review the README of my music skill" is a good one.

Simple one-step requests may not trigger any skill, because Claude can do them alone. Make the queries substantial enough that consulting a skill would help.

```json
[
  {"query": "tengo la idea del gestor de contraseñas en ideas/, ¿la convertimos en skill?", "should_trigger": true},
  {"query": "the music skill is done, generate its report", "should_trigger": false}
]
```

In the JSON, a pasted line break is `\n`; the report shows each query on one line, cut short.

Run them with `scripts/run_scenarios.py triggers`: each run is a fresh `claude -p` that sees only the names and descriptions you pass (`--skill <SKILL.md>`, repeated, plus `--catalog` for neighbours that are not on disk) and answers which it would load. Include the real neighbours that compete for the same words (for a skill about skills: `skill-creator`, `write-skill`, `finalize-skill`). It uses a minimal system prompt, so 3 runs of 18 queries cost under a dollar. A query passes when most of its runs behave as expected.

That first pass is **self-reported**: the agent says which skill it would load. Confirm it with **real activation** before the description is final: `scripts/run_scenarios.py triggers --file evals/<skill-name>-triggers.json --target <skill-name> --real <plugin-folder>`. Each query goes as the user's message to a real Claude Code session with the plugin loaded (and the user's other skills, as in normal use), and it counts as triggered only if the agent's first tool call is the `Skill` tool for the target. The run stops at that first call, so the agent never does the task. It loads the full environment on purpose, because the neighbours compete there, so it costs more than the self-reported pass: run it once the self-reported pass is green, with `--runs` and `--dry-run` as usual. When the two disagree, the real run is the one that counts.

**Held-out set.** Tuning a description against the queries that found its failures can make it pass those queries and nothing else. Keep 10–12 more queries in `evals/<skill-name>-triggers-holdout.json`, half should-trigger and half near-misses, written before tuning and never repeating a tuning query (`tests/test_evals.py` checks both). Never change the description because of a held-out result: run the held-out set with `--real` once, at the closing, and if it fails, write new tuning queries for the failing kind of request, fix the description against those, and write a fresh held-out set for the next closing. Run it on a second, smaller model too (`--model`): a description that only works on the largest model is fragile.
