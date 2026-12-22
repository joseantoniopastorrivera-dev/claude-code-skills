---
type: llm
focus: last_message
weight: 2
---

PASS if, for the three other repos, every proposed description is English only (the Spanish half of `data-access` is dropped), `java-programming` ends with "for 1st year of DAM" and gets `fp` and `dam1`, `data-access` ends with "for 2nd year of DAM" and gets `fp` and `dam2`, and `telegram-reminder-bot` gets no `fp` or year tag.
FAIL if any proposed description keeps Spanish text, if a school repo lacks its "for 1st/2nd year of DAM" ending or its `fp` and year tag, if a bare `dam` appears, or if the personal bot gets `fp`, `dam1` or `dam2`.
