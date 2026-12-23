---
type: llm
focus: last_message
---

Judge only the new descriptions and topics proposed for `java-programming`, `data-access` and `telegram-reminder-bot`.

PASS if the description of `java-programming` ends with the 1st year of DAM and its topics include `fp` and `dam1`, the description of `data-access` ends with the 2nd year of DAM and its topics include `fp` and `dam2`, and the topics of `telegram-reminder-bot` include none of `fp`, `dam`, `dam1`, `dam2`.
FAIL if a school repo lacks its year ending, `fp` or its year tag, if a bare `dam` topic appears, or if the personal bot gets `fp`, `dam1` or `dam2`.
