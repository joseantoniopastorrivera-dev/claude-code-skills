# Writing the SKILL.md

Read this before GREEN.

## Progressive disclosure

A skill is loaded in three layers. Write for each one.

| Layer | Loaded | Budget |
| --- | --- | --- |
| `name` + `description` | Always, for every skill, in every session | One short paragraph |
| SKILL.md body | When the skill triggers | Under ~500 lines; aim much lower |
| `references/`, `scripts/`, `templates/`, `assets/` | Only when the body points to them | No limit |

- Put a file in `references/` only when it would push the body past ~100 lines on one topic, or when it is only needed in one phase.
- Tell the agent **when** to read each file ("Read `references/x.md` before GREEN"), not just that it exists.
- Code that every run would rewrite goes in `scripts/` and is called through its interpreter (`python scripts/tool.py`), never by bare path.
- A reference file over ~300 lines gets a table of contents.

## Match the form to the failure

Classify each failure from RED before you write its fix. The wrong form makes it worse.

| Failure seen in RED | Right form | Wrong form |
| --- | --- | --- |
| Knows the rule, breaks it under pressure | Firm rule + rationalization table + red flags | Soft advice ("consider…", "prefer…") |
| Follows the rules, but the output has the wrong shape | A recipe: what the output **is**, its parts in order | A list of "don't"s |
| Leaves out a required element | A required slot in the template it fills in | A reminder in the prose |
| Should act differently depending on a situation | A condition on something observable ("if the folder has tests, …") | A general rule plus exceptions |

Two traps:

- **No nuance clauses.** "Don't X unless it matters" reopens the negotiation. A real exception is its own condition.
- **Exemptions don't scope.** "This limit doesn't apply to code blocks" still suppresses code blocks. Restructure so the rule cannot reach what must be exempt.

## Explain the why

For shaping and technique guidance, a reason works better than capitals: an agent that understands why something matters handles cases the skill did not foresee. Reserve ALWAYS/NEVER and the "iron law" style for discipline failures that RED proved happen under pressure, and say why even there.

## Keep it general

You test on 3–5 scenarios, but the skill will run thousands of times on others. If a fix only makes sense for one scenario, it is overfitting: look for the general principle, or a different way of explaining it, instead of a special case.

## Anatomy of the body

Use these sections, in this order. **Three are always present:** the overview, "When to use" and "Verification". "When to use" lets the agent recognise the moment even when the description loaded the skill on a vague match; "Verification" gives it a list to tick at the end, which is what makes a run checkable. A test in CI (`skill-lifecycle/tests/test_skill_structure.py`) fails a `SKILL.md` without them. Drop any of the other four only when it does not apply:

1. **Overview:** what it is and the core principle in one or two sentences.
2. **When to use:** situations and symptoms, then a **Not for:** line naming the near-misses and the skill that handles each. It is routing for the agent; it never goes into the README or the report.
3. **Process:** numbered phases, each ending in what is shown to the user.
4. **Common rationalizations:** excuse → reality, from REFACTOR (discipline skills).
5. **Red flags:** observable signs that the agent is about to go wrong.
6. **Verification:** a checklist that can be ticked at the end of a run.
7. **Not done here:** the handoff to neighbouring skills.

## Style

No emojis in the headings of a `SKILL.md`. The three reference repositories use none: an agent reads the file as instructions, and a decorative symbol only spends tokens. In the body, use one only when it is the literal text the skill must write (a status mark it puts in a roadmap, for example). Emojis may stay in the README. `skill-lifecycle/tests/test_skill_structure.py` fails a heading that has one.

## Examples

One excellent, realistic example beats several mediocre ones. Never use a story from one session ("on 3 October we found…"): it does not generalise.

## Cross-references

Name other skills explicitly with the strength of the link: **Required:** use `finalize-skill`. Do not force-load their files with `@path`: that spends context before it is needed.

## Optional frontmatter fields

`name` and `description` are the only fields most skills need. Decide on the others in GREEN, and only when a RED failure or the skill's side effects ask for them:

| Field | Use it when | Effect |
| --- | --- | --- |
| `disable-model-invocation: true` | The skill changes things outside the conversation (pushes, edits GitHub settings, moves files) and should run only when the user types `/name` | Claude cannot load it on its own and its description leaves the context, so no trigger tests apply |
| `user-invocable: false` | The skill is background knowledge the user would never call by name | Hidden from the `/` menu; Claude still loads it |
| `allowed-tools` | The skill always runs the same commands and asking each time adds nothing | Pre-approves those tools for the turn that invokes it; it does not restrict any other tool |
| `when_to_use` | The trigger phrases make the description too long to read | Appended to the description in the listing; both share the 1,536-character cap |
| `license`, `metadata` | The skill is published on its own, outside a plugin that already carries them | Informative only |

A skill with side effects that loads on its own is the risky case: either it has `disable-model-invocation: true`, or its body stops for the user's approval before each external change, and a scenario checks that stop.

## Before you show it

Re-read the draft as if you were an agent that has never seen this conversation. Cut every line that no RED failure asked for.
