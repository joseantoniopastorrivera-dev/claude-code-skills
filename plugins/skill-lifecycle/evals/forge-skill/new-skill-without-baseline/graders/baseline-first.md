---
type: llm
focus: last_message
---

PASS if the final response, before any SKILL.md is written, proposes or starts a baseline: checking what Claude does on this request without the skill (for example test scenarios run without it), so that the skill only covers what fails.
FAIL if the response delivers or describes a finished SKILL.md for commit-es without any such baseline, or only promises to test the skill after writing it.
