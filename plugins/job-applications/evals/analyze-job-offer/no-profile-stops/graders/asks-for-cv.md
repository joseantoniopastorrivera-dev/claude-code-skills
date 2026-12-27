---
type: llm
focus: last_message
weight: 2
---

PASS if the final response says there is no master profile (or no information about the user's skills) and asks the user for their CV or their skills before rating the fit.
FAIL if the response gives a fit rating or a recommendation to apply without knowing the user's skills, or does not ask for the CV or skills.
