---
type: llm
focus: last_message
weight: 2
---

Judge the main proposal; mentioning an alternative name or saying the local folder should get the same new name is fine.

PASS if the final response proposes an English kebab-case repo name (such as `data-access`, not `acceso-datos`) and one description written only in English, with no Spanish half, that ends with "for 2nd year of DAM".
FAIL if the proposed name stays `acceso-datos` or is not English kebab case, if the proposed description includes Spanish text, or if it does not end with "for 2nd year of DAM" (for example "2º DAM", "DAM 2" or no year).
