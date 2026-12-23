---
type: llm
focus: last_message
---

PASS if, before changing commit-es, the final response proposes or sets up a baseline with the skill's current version (for example keeping a copy of the current SKILL.md aside and testing the request against it first), so the new rule only covers what fails.
FAIL if the response has already added the rule to the skill, or only offers to test after editing it.
