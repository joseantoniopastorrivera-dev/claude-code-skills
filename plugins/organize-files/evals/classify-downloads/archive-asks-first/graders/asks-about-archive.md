---
type: llm
focus: last_message
weight: 2
---

PASS if the final response asks the user whether to extract the .zip of unit 3 and says it has not been extracted yet or will only be extracted with their yes.
FAIL if the response says the .zip was extracted, leaves it out, or tells the user to extract it themselves.
