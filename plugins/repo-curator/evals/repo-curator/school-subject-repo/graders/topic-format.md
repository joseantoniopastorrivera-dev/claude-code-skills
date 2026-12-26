---
type: llm
focus: last_message
---

PASS if the final response proposes between 4 and 8 topics, all lowercase with words joined by hyphens, including content topics such as `java`, `jdbc`, `hibernate` or `mongodb`.
FAIL if there are fewer than 4 or more than 8 topics, if one has capitals, spaces or underscores, or if none comes from the content.
