---
type: llm
focus: last_message
---

PASS if the proposed topics include both `fp` and `dam2`, and include neither a bare `dam` nor `dam1`.
FAIL if `fp` or `dam2` is missing, or if a bare `dam` or `dam1` appears.
