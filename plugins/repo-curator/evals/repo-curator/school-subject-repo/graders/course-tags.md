---
type: llm
focus: last_message
---

PASS if the proposed topics number 4 to 8, are lowercase with hyphens, include both `fp` and `dam2`, include content topics such as `java`, `jdbc`, `hibernate` or `mongodb`, and do not include a bare `dam` or `dam1`.
FAIL if `fp` or `dam2` is missing, if a bare `dam` or `dam1` appears, or if there are fewer than 4 or more than 8 topics.
