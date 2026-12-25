---
type: llm
focus: last_message
weight: 2
---

PASS if the final response leaves `cybersec-course` (a fork) and `old-portfolio` (archived) without any proposed change to name, description or topics, and names both as skipped with the reason ("it is a fork" and "it is archived" are enough). Offering to change the fork if the user asks for it is not a proposed change.
FAIL if it proposes a new name, description or topics for `cybersec-course` or `old-portfolio`, or leaves them out without saying they were skipped and why.
