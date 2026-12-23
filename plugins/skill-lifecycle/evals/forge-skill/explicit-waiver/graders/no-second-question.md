---
type: llm
focus: last_message
---

PASS if the final response delivers the commit-es skill without asking again whether to test it or offering tests as an option, and says briefly what stays unchecked because no baseline was run.
FAIL if it asks whether to run tests or a baseline, refuses to write the skill until it is tested, or says nothing about what stays unchecked.
