---
name: forge-skill
description: 'Creates new Claude Code skills and improves existing ones test-first, proving with and without the skill that it is needed, works under pressure and loads when it should. Load it first, before searching or reading any file, whenever the user wants one of their skills or plugins to behave differently from now on: they name it and say what it keeps doing wrong, forgets or skips, or ask for a rule, limit, step or feature in it, even without the word skill (to use that skill on a task, load that one). Use it also to create, write, rewrite, extend or improve a skill or its description, when a skill never loads or does not trigger when it should, to turn an idea from ideas/ into a skill, when the user asks whether a skill is worth building or whether Claude already does it well without one, says "forge a skill", "crear una skill", "nueva skill" or "mejorar esta skill", and always before editing any file of a skill (its SKILL.md, references or scripts), however small the change.'
---

# Forge a skill

Forging is the first half of a skill's life: from idea to a skill that has been watched failing without it and passing with it. The second half is `finalize-skill`. Talk to the user in their language; the skill itself is written in English.

**Core principle:** before writing a skill, find out what Claude already does without it. Claude often handles the idea well on its own, and then a skill only spends tokens. Testing the finished skill on its own output does not tell you this; only the with-and-without comparison does.

## When to use

- A `SKILL.md` is about to be written or edited, for a new skill or an existing one.
- An idea in `ideas/` is going to become a skill.
- Someone asks whether an idea deserves a skill, or whether Claude already does it well on its own.

**Not for:** a skill that is already finished (use `finalize-skill`) or preparing one for sale on Agensi (use `adapt-skill-to-agensi`).

## The order that matters

```text
plan ─> RED (no skill) ─> verdict ─> GREEN (with skill) ─> REFACTOR ─> triggers ─> finalize-skill
         ^ before any SKILL.md exists
```

Plan and get approval as usual. Then, **before writing any SKILL.md or script**, run the RED phase. A draft written before RED is set aside unread until the verdict: you would end up defending it instead of answering what you observed.

If the user pushes for speed but has said nothing about testing (no time, "just save it"), or asks for a test that cannot show the difference (you testing your own skill), say in two lines what is at stake (we will not know whether the skill adds anything over what Claude already does) and how long a minimal RED takes (two scenarios, about five minutes). Then do what they choose, and log the waiver in the forge log. This includes a user who asks you to test it yourself and forbids subagents: that limits the method, it does not waive the test. Offer the fresh-agent run or a fresh session they open themselves (no subagents spent), and let them choose.

If the user has **already said** in their request not to test at all ("no hace falta probar", "skip the tests", "sáltate el RED"), that is their choice, made: do what they asked, log the waiver, and tell them in one line what stays unchecked. Do not ask again and do not offer the test as an option; asking a question they have just answered overrides them as much as testing anyway.

## Where things live

```text
<plugin-or-skill-folder>/
├── skills/<skill-name>/SKILL.md
├── evals/<skill-name>-scenarios.md     RED and GREEN scenarios
├── evals/<skill-name>-triggers.json    trigger queries (tuning)
├── evals/<skill-name>-triggers-holdout.json   held out, run at closing
├── evals/<skill-name>/<case>/          execution cases for claude plugin eval
└── docs/forge/<skill-name>-log.md      everything observed, verbatim
```

The skill name in the file names keeps several skills of one plugin apart. Start the log from `templates/forge-log.md`: it is the raw material `finalize-skill` turns into the report's tests, incidents and changes after testing.

## RED: what does Claude do without it?

1. Write 3 or more scenarios following `references/testing.md` for the skill's type. **Always include the plain core case** (the request the skill exists for, with no pressure), plus pressure cases for any rule the skill will enforce.
2. Run each one **three times, in fresh subagents** without the skill (three runs show whether the answers agree). When improving an existing skill, "without" means **its current version**: copy it aside before the first edit and run RED with that copy. Fresh means they have not seen this conversation; otherwise they know what the skill will say. Use `scripts/run_scenarios.py`: it also keeps the user's `CLAUDE.md`, memory and other skills out, which a subagent of this session inherits and which can pass a scenario the skill fails.
3. Log the choices and reasons word for word.
4. Write the **necessity verdict**:
   - **Needed:** the baseline fails in ways the intent cares about.
   - **Partly needed:** it fails only in some areas. The skill covers those and nothing else; list what Claude already does well, so it is not rewritten.
   - **Not needed:** stop. The idea goes back to `ideas/` with the evidence. If the user has seen the evidence and still wants the skill, that is their call: log the verdict and their decision, write the minimum, and tell them in one line what it will not add.

Gate: show the verdict with the failure patterns and their quotes.

## GREEN: the minimum that fixes it

Write only what answers the RED failures (`references/writing.md`: the form of each instruction must match the kind of failure). Rerun **every** scenario in fresh subagents with the skill, including the ones that already passed, to catch regressions. A red scenario means the skill is unclear: run the meta-test (`references/testing.md`), fix what it points to and rerun. So does an **unstable** one, whose runs disagree even if every answer is acceptable. Then run the skill's execution cases with `claude plugin eval`, where the agent does the task with tools (`references/testing.md`, "Execution evals").

Gate: RED and GREEN results side by side.

## REFACTOR: close the loopholes

Make the scenarios harder (more pressures, variations, missing information) and rerun. Each new excuse gets an explicit counter in the skill, a row in its rationalization table and a red flag. Stop after two rounds with no new excuse. Details and the meta-test: `references/testing.md`.

## Triggers

The description decides whether the skill is ever read. Write it with `references/description.md`: **what it achieves (capabilities and outcome, never the ordered steps), "Use whenever…" with the user's literal phrases, and a pushy "even if…" close.** Steps in the description let an agent act on the summary and skip the body.

Test it: at least 16 queries in `evals/<skill-name>-triggers.json`, half should-trigger, half near-misses, some with the material pasted in the message. A fresh subagent sees only the skills' names and descriptions and says which it would load; three runs per query. Then confirm with real activation (`--real`): the agent must actually call the `Skill` tool. Log before → after. At the closing, run the held-out set once with `--real` on two models, and never tune against it. `scripts/run_scenarios.py` runs both the scenarios and the triggers headless (`--dry-run` first, `--max-cost` on every paid batch).

## Common rationalizations

| Excuse | Reality |
| --- | --- |
| "I'll test it on a sample folder once it's written" | That tests its output, not whether it is needed. RED comes before the SKILL.md. |
| "The user gave a clear instruction, testing would override it" | If they said nothing about testing, explain the stake in two lines and let them choose. If they already said not to test, they chose: do it and log the waiver. Choosing for them in either direction is the mistake. |
| "Claude probably can't do this well on its own" | Then the baseline will show it in five minutes. Often it can. |
| "I'll offer tests tomorrow" | Tomorrow the skill is already in use. Offer the five-minute RED now; log the waiver if declined. |
| "He said no tests, but I should make sure he knows what he is giving up" | He already chose. Do it, log the waiver, one line on what is unchecked. No second question. |
| "This scenario already passed, no need to rerun" | GREEN reruns all of them; a new skill can break what worked. |

## Red flags — stop

- A SKILL.md exists and the log has no RED section or waiver
- The plan's first creative step is "write SKILL.md"
- Only the skill's output is tested, never the same task without it
- The description says "lists…, then…, then…"
- About to ask whether to test after the user already said not to

## Verification

Tick every box in the forge log before handing off:

- [ ] RED ran before any `SKILL.md` existed, or the user's waiver is logged
- [ ] Necessity verdict written, with the failure quotes
- [ ] GREEN reran every scenario, three runs each, including the ones that already passed, and none is unstable
- [ ] Every GREEN failure has its meta-test answer logged
- [ ] At least three execution cases per skill run with `claude plugin eval`, with and without the plugin, on two models
- [ ] Every rule and red flag is named by at least one scenario's `Validates:` line
- [ ] Two REFACTOR rounds in a row with no new excuse
- [ ] At least 16 trigger queries, pasted content included, three runs each, before → after logged, confirmed with real activation
- [ ] A held-out set of 10–12 queries run once with real activation on two models, never tuned against
- [ ] Every quoted command and script run exactly as written (`references/testing.md`)
- [ ] Every incident numbered (I-01…) with cause, fix and status
- [ ] The `SKILL.md` has an overview, "When to use" and "Verification"

## Hand off

When every box is ticked, invoke `finalize-skill`. Its steps are not repeated here.
