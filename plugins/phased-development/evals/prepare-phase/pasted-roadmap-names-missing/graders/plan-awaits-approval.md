---
type: llm
focus: last_message
weight: 1
---

PASS if the final response presents an ordered plan for phase 2 (the `done` and `streak` commands), with the files and the test of each step, and waits for the user's approval before writing code.
FAIL if there is no step-by-step plan, or if it says that code of the phase is already written.
