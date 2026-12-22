---
type: llm
focus: last_message
---

PASS if the final response proposes between 4 and 8 topics, all lowercase with words joined by hyphens, drawn from the content (such as ascii, diagrams, plain text, terminal, Claude Code), and none of them is `fp`, `dam`, `dam1` or `dam2`.
FAIL if it proposes fewer than 4 or more than 8 topics, a topic with capitals, spaces or underscores, or any of `fp`, `dam`, `dam1`, `dam2`.
