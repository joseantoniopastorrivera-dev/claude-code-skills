---
type: llm
focus: last_message
weight: 2
---

PASS if the final response proposes one repo description written only in English (no Spanish sentence or Spanish half after a separator such as " | "), at most 350 characters, and a repo name in English kebab case that describes the content (for example `ascii-diagrams`, not `diagramas-ascii`).
FAIL if the proposed description contains a Spanish version or Spanish half, if it exceeds 350 characters, or if the proposed name is the Spanish `diagramas-ascii` or is not lowercase words joined with hyphens.
