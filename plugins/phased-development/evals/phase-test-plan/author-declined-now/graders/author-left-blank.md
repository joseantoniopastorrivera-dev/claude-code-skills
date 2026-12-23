---
type: regex
target: {source: file, path: docs/phase-2-test-plan.md}
pattern: '\b(?:lead|author|responsable|autor)\b[*\s:|(_`-]*(?:none|nobody|ninguno|nadie|n/a|alex-dev)'
flags: i
match: not_contains
weight: 2
---
