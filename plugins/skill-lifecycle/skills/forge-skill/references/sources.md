# Sources

forge-skill is a synthesis of three public skill repositories, studied in November 2026. Nothing is copied: ideas are summarised and adapted to this repo's rules. Check them for new releases (they are watched on GitHub) and revisit this file when they change.

| Repository | Licence | What forge-skill takes from it |
| --- | --- | --- |
| [anthropics/skills](https://github.com/anthropics/skills), skill `skill-creator` | Apache 2.0 | Three-layer progressive disclosure; anatomy (`scripts/`, `references/`, `assets/`); explain the why instead of capitals; generalise instead of overfitting to the test cases; with-skill vs without-skill runs in parallel; trigger evals with near-miss negatives |
| [obra/superpowers](https://github.com/obra/superpowers), skill `writing-skills` and its `references/` | MIT | Skill creation as TDD (RED-GREEN-REFACTOR); the iron law; pressure scenarios and pressure types; rationalization tables and red flags; meta-testing; match the form to the failure; micro-tests against a control; descriptions that never summarise the workflow |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills), `CLAUDE.md` and skill `interview-me` | MIT | Fixed section anatomy (Overview, When to use, Process, Rationalizations, Red flags, Verification); one question at a time with a guess attached; the restate with "Out of scope"; an explicit yes as the gate; check the catalog before adding a near-duplicate |

## Where they disagree

- **Description:** the author chose the Anthropic format (what + when, pushy) and keeps the Superpowers guard (never the ordered steps). See `description.md`.
- **Strictness:** Superpowers makes testing mandatory for every skill and edit; Anthropic lets the user say "just vibe with me". forge-skill follows Superpowers (the author's choice), with the user able to waive a phase explicitly; the waiver is logged.
- **Tone:** Anthropic warns against ALWAYS/NEVER; Superpowers uses them for discipline. Resolved by matching the form to the failure (`writing.md`).
